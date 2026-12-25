# Changelog

- Add an owner-only published sync declaration catalog; validate selected resource fields, direction and version again on submission without opening data exchange.


Notable behavior and engineering changes belong here with their implementation. This log starts with the documentation reconstruction; earlier application history remains in Git. No version or deployment is implied by an Unreleased entry.

## Unreleased

- Import the reviewed Spring 2026–27 timetable and enforce associated labs in saved plans. See [2630](docs/spring-2630.md).

- Academic progress reads prerequisite rules for each course’s current catalog version in one query, preventing historical imports from inflating counts and timing out the summary.

- Restrict creation, editing and deletion of `platform-announcement` posts to administrators, using existing post/tag tables without a schema or data migration.

- Course relationship reads expand official shorthand and grouped clauses consistently for details, downstream links and graph; add official graph scope and conditional-reference metadata without database writes.

### Profile visibility

- Added account-owned visibility settings for saved works, published works and recent posts; favorites remain private by default and visitor endpoints enforce opt-outs. Requires the profile visibility schema migration.

### MakerSpace

- Fixed private repository fetching with the restricted worker environment by invoking the host privilege-drop tool through its absolute path; repository commands still run as the dedicated fetch user.
- Preserve the sandbox's controlled executable path by running build/start commands in a non-login shell, allowing installed Python console scripts to start correctly.

- Added immutable directional exchange approvals, typed gateway adapters, scoped application identities and metadata-only audit. Runtime tooling separates dependency builds from closed public/preview networks. School schema and TeamUp cutover still require the current production plan.

- Added owner-controlled MakerSpace covers, idempotent likes/favorites, private saved-work lists and visibility-filtered creator profiles. Additive schema release remains pending separate school approval.

- Added the bilingual creator workshop with private repository connections, bounded isolated previews, independent exact-version review and a published catalog. The sidebar opens MakerSpace and retains TeamUp through its existing integration. Platform attribution, secrets, session revocation and deployment gates are documented in `docs/features/makerspace.md`; this entry does not imply production activation.
### Fixed

- Complete iPhone Web Push delivery with owned current-device tests, Chinese/English test copy, bounded sends, isolated provider claims, expired-subscription cleanup and same-device account isolation.
- Stop sending silent badge-only pushes on notification reads; clients update badges in the foreground or with visible notifications. Subscription removal is idempotent. No schema or bulk data migration is included.


### Changed

- Rebuilt developer/agent documentation with task indexes, architecture, complete route/model navigation, feature contracts, setup/testing guidance and a same-change documentation maintenance policy. `CLAUDE.md` now routes to the shared `AGENTS.md` rules.
- Archived superseded documentation under `docs/archive-20260905`, including previously untracked workspace and standalone Docs sources. Preserved stable SSO/API/deployment reference paths and clarified historical versus current evidence.
