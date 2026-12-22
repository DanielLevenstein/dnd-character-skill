# Project Description

- Project specifications are located in `docs/specs/`.
- Human-readable requirements are located in `docs/requirements/`.
- Project design documents are located in `docs/design/`.
- Known project bugs are documented in `docs/bugs/`.
- Application screenshots are stored in `docs/screenshots/` and `tests/screenshots/`.
- Create a separate source root for new project code.

## Requirements Integrity

The human-readable requirements in `docs/requirements/` serve as the authoritative baseline for evaluating code integrity and intended application behavior.

- Treat human-readable requirements as strictly read-only.
- Maintain traceability between requirements, specifications, implementation, and tests.
- Never modify requirements to justify existing implementation behavior or resolve failing tests.
- Report discrepancies between requirements and implementation as potential defects.
- Document proposed requirements changes separately in `docs/specs/` for human review.
- Ensure refactoring preserves existing required behavior unless a change has been explicitly approved by the human.

## Design Safeguards

- Never modify project specifications and implementation code within the same change set. Keep specification changes and implementation changes separate.
- Before undertaking substantial code refactoring, create a design document in `docs/design/` and obtain explicit human approval before beginning implementation.
- Treat `docs/requirements/` as strictly read-only. Never modify, rename, move, or delete files within this directory.
- If changes to a requirements document are necessary, copy the document to `docs/specs/` and modify the copy instead.
- Report contradictions between requirements, specifications, and implementation to the human rather than silently resolving them.

## Release Safeguards

- Respect the scope of the active release.
- Prioritize documented regressions and release-blocking defects in patch releases.
- Defer unrelated enhancements and redesigns to a future release.
- Do not introduce behavioral changes beyond those necessary to resolve the documented defect without human approval.