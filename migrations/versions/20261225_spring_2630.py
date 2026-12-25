"""Install the reviewed Spring timetable in the Alembic transaction.

The immutable snapshot contains only scheduler-facing fields. No HTTP requests,
runtime ORM sessions, schema changes, or updates of earlier offerings.
"""
import hashlib
import json
from pathlib import Path

from alembic import op
import sqlalchemy as sa

revision = "20261225_spring_2630"
down_revision = "20260908_profile_sync"
branch_labels = None
depends_on = None

TERM = "2630"
DIGEST = "6efd61283ba093d734d3785da5461d6ed021ffd0ae8549d8f338397b96429b92"
SOURCE = "sisn_offering"


def _snapshot():
    path = Path(__file__).resolve().parents[2] / "app/data/scheduler_offerings/26-27spring.json"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise RuntimeError("Unreviewed Spring 2630 timetable")
    data = json.loads(raw)
    courses = data["courses"]
    sections = [s for c in courses for s in c["sections"]]
    if (data["semester_id"] != TERM or len(courses) != 416
            or len({c["course_code"] for c in courses if c["sections"]}) != 416
            or len(sections) != 783 or len({s["section_id"] for s in sections}) != 783
            or sum(len(s["lectures"]) for s in sections) != 851
            or sum(not s["lectures"] for s in sections) != 117):
        raise RuntimeError("Unexpected Spring timetable totals")
    return courses


def _compact(code):
    return "".join((code or "").upper().split())


def _seed(conn):
    courses = _snapshot()
    meta = sa.MetaData()

    def table(name):
        return sa.Table(name, meta, autoload_with=conn, resolve_fks=False)

    course = table("courses")
    version = table("course_catalog_versions")
    offering = table("course_offerings")
    section = table("course_sections")
    meeting = table("course_meetings")
    legacy = table("scheduler_sections")
    lecture = table("scheduler_lectures")
    if conn.dialect.name == "postgresql":
        conn.execute(sa.text("SET LOCAL lock_timeout = '5s'"))
        conn.execute(sa.text(
            "LOCK TABLE courses, course_catalog_versions, course_offerings, "
            "course_sections, course_meetings, scheduler_sections, scheduler_lectures "
            "IN SHARE ROW EXCLUSIVE MODE"
        ))

    def count(t, condition):
        return conn.scalar(sa.select(sa.func.count()).select_from(t).where(condition))

    def totals():
        offered = sa.select(offering.c.id).where(offering.c.semester_id == TERM)
        sections = sa.select(section.c.id).where(section.c.offering_id.in_(offered))
        return (
            count(version, (version.c.source == SOURCE) & (version.c.source_version == TERM)),
            count(offering, offering.c.semester_id == TERM),
            count(section, section.c.offering_id.in_(offered)),
            count(meeting, meeting.c.section_id.in_(sections)),
            count(legacy, legacy.c.semester_id == TERM),
            count(lecture, lecture.c.semester_id == TERM),
        )

    expected = (416, 416, 783, 851, 783, 851)
    prior = totals()
    if any(prior):
        if prior == expected and count(
            offering, (offering.c.semester_id == TERM) & (offering.c.import_hash == DIGEST)
        ) == 416:
            return
        raise RuntimeError(f"Refusing to overwrite existing 2630 rows: {prior}")

    codes = {c["course_code"] for c in courses}
    matched = {}
    for row in conn.execute(sa.select(course)).mappings():
        code = _compact(row["code"])
        stored = _compact(row["normalized_code"])
        if not {code, stored}.intersection(codes):
            continue
        if code in matched or (stored and stored != code) or row["is_deleted"] or not row["is_active"]:
            raise RuntimeError(f"Unresolved Spring course identity: {code}")
        matched[code] = row
    if conn.dialect.name == "postgresql":
        database = conn.scalar(sa.text("select current_database()"))
        expected_matches = {"prod_unikorn": 316, "dev_unikorn": 314}.get(database)
        if expected_matches is not None and len(matched) != expected_matches:
            raise RuntimeError(f"Spring catalog changed: {len(matched)} existing courses")

    # This is a release delta for initialized catalogs. Schema-only databases
    # have no reference data and are provisioned separately from live releases.
    if not matched and not count(course, sa.true()):
        return
    now = conn.scalar(sa.select(sa.func.now()))
    stamps = dict(created_at=now, updated_at=now)
    imported = dict(**stamps, imported_at=now, source=SOURCE)
    meetings, old_sections, old_lectures = [], [], []

    def add(t, **values):
        return conn.scalar(t.insert().values(**values).returning(t.c.id))

    for c in courses:
        code, title, credit = c["course_code"], c["course_title"], c["credit"]
        labels = dict(
            normalized_code=code, display_code=f"{c['subject']} {c['catalog_number']}",
            canonical_title=title, subject=c["subject"], catalog_number=c["catalog_number"],
            course_title_abbr=c["course_title_abbr"],
        )
        old = matched.get(code)
        if old is None:
            cid = add(
                course, **labels, **stamps, code=code, name=title, credits=credit,
                description=c["course_desc"], pg_course=c["pg_course"], klms_course=False,
                pre_requirement=c["pre_requirement"], co_requirement=c["co_requirement"],
                exclusion=c["exclusion"], is_active=True, is_deleted=False,
            )
        else:
            cid = old["id"]
            missing = {k: v for k, v in labels.items() if not old[k] and v}
            if missing:
                conn.execute(course.update().where(course.c.id == cid).values(**missing))

        vid = add(
            version, **imported, course_id=cid, source_version=TERM, catalog_year="26",
            effective_from_semester_id=TERM, title=title, credits=credit,
            title_abbr=c["course_title_abbr"], description=c["course_desc"],
            pre_requirement_raw=c["pre_requirement"], co_requirement_raw=c["co_requirement"],
            exclusion_raw=c["exclusion"], pg_course=c["pg_course"], klms_course=False,
            source_metadata={"attributes": c["attributes"], "previous_course_code": c["prev_course_code"]},
        )
        oid = add(
            offering, **imported, course_id=cid, semester_id=TERM, catalog_version_id=vid,
            offering_code=code, title_snapshot=title, credits_snapshot=credit,
            status="offered", import_hash=DIGEST,
        )
        for s in c["sections"]:
            fields = {k: s[k] for k in ("name", "bundle", "layer", "quota", "section_type", "is_main")}
            identity = dict(semester_id=TERM, section_id=s["section_id"])
            old_sections.append(dict(**identity, **fields, course_id=cid))
            sid = add(
                section, **stamps, **fields, offering_id=oid, source_section_id=s["section_id"],
                **{k: s[k] for k in ("enrol", "avail", "wait", "status", "source_class_type",
                                    "source_section_label", "associated_class", "consent_required",
                                    "remarks", "reserve_cap")},
            )
            for m in s["lectures"]:
                slot = {k: m[k] for k in ("day", "start_time", "end_time", "room")}
                old_lectures.append(dict(**identity, **slot, instructor=m["instructor"]))
                meetings.append(dict(
                    **slot, section_id=sid, **stamps, instructor_text=m["instructor"],
                    date_ranges=m["date_ranges"], facility_id=m["facility_id"],
                ))

    conn.execute(meeting.insert(), meetings)
    conn.execute(legacy.insert(), old_sections)
    conn.execute(lecture.insert(), old_lectures)
    if totals() != expected:
        raise RuntimeError("Spring 2630 row verification failed")


def upgrade():
    _seed(op.get_bind())


def downgrade():
    raise RuntimeError("Stop writes and restore the verified pre-import backup with its release")
