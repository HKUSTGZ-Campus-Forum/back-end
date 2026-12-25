# Changelog

## Unreleased

- Import the reviewed Spring 2026–27 timetable and enforce associated labs in saved plans. See [2630](docs/spring-2630.md).

- Academic progress reads prerequisite rules for each course’s current catalog version in one query, preventing historical imports from inflating counts and timing out the summary.

- Restrict creation, editing and deletion of `platform-announcement` posts to administrators, using existing post/tag tables without a schema or data migration.

- Course relationship reads expand official shorthand and grouped clauses consistently for details, downstream links and graph; add official graph scope and conditional-reference metadata without database writes.

- Add an owner-only published sync declaration catalog; validate selected resource fields, direction and version again on submission without opening data exchange.

- Added account-owned profile visibility for favorites, created works and recent posts; favorites stay private by default. Production database approval received on 2026-09-08.

- MakerSpace owner covers, idempotent likes/favorites and private saved-work collections. See `deploy/makerspace/social-migration-plan.md`; production approval remains pending.

## MakerSpace directional exchange candidate

Add independently reviewed import/export grants, scoped viewer identities, typed exchange and metadata-only audit. Closed-runtime installation and TeamUp data cutover require the current migration plan.
