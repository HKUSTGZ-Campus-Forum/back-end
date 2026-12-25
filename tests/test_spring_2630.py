"""Regression tests for the reviewed Spring release delta."""
from pathlib import Path
import runpy

import pytest
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles

from app.extensions import db
from app.models.course import Course
from app.models.course_domain import CourseCatalogVersion, CourseOffering, CourseMeeting
from app.routes.scheduler import bp
from app.scripts.import_scheduler_offerings import create_import_app
from app.services.course_domain import current_catalog_version
from app.services.scheduler_plans import _resolve_plan_courses, PlanValidationError


@compiles(JSONB, "sqlite")
def compile_jsonb(_type, _compiler, **_kw):
    return "JSON"


def test_spring_seed_preserves_catalog_and_enforces_paired_alternatives():
    seed = runpy.run_path(str(
        Path(__file__).resolve().parents[1] / "migrations/versions/20261225_spring_2630.py"
    ))["_seed"]
    app = create_import_app("sqlite:///:memory:")
    app.register_blueprint(bp)
    with app.app_context():
        db.create_all()
        prior = Course(code="AMAT 2150", name="Historical title", credits=2)
        db.session.add(prior)
        db.session.flush()
        catalog = CourseCatalogVersion(course_id=prior.id, title=prior.name, credits=2,
                                       source="sis_course_catalog", effective_from_semester_id="2610")
        db.session.add(catalog)
        db.session.commit()
        with db.engine.begin() as conn:
            seed(conn)
            seed(conn)
        assert Course.query.count() == 416
        assert CourseOffering.query.count() == 416
        assert CourseMeeting.query.count() == 851
        assert current_catalog_version(prior).id == catalog.id
        assert prior.credits == 2 and prior.name == "Historical title"
        client = app.test_client()
        assert client.get("/scheduler/semesters").json == [
            {"id": "2630", "name": "2026-27 Spring", "name_zh": "26-27春", "section_count": 783}
        ]
        assert client.get("/scheduler/courses/AMAT2150?semester=2630").json["credit"] == 3
        assert client.get("/scheduler/courses/search?semester=2630&query=AMAT2150").json["items"][0]["credit"] == 3
        detail = client.get("/scheduler/courses/UFUG2602?semester=2630").json
        assert detail["selection_policy"]["required_main_bundles"]["1"] == {
            str(i): (i + 1) // 2 for i in range(1, 13)
        }

        def resolve(lab):
            return _resolve_plan_courses("2630", [{
                "course_code": "UFUG2602",
                "selections": [{"layer": 0, "bundle_id": 1}, {"layer": 1, "bundle_id": lab}],
            }])

        assert resolve(1) and resolve(2)
        with pytest.raises(PlanValidationError, match="matching lecture"):
            resolve(3)
        CourseOffering.query.first().import_hash = "newer"
        db.session.commit()
        with pytest.raises(RuntimeError, match="Refusing to overwrite"):
            seed(db.session.connection())
