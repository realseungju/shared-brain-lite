---
id: T2026-10-27-lite-reliability
title: Keep memory current and verify local gates
phase: implementation
assignee_role: maintainer / agent
spec: specs/lite-reliability.md
agent: Codex
started: 2026-10-27
finished: 2026-10-27
closed_reason: completed
result: specs/lite-reliability.md
---

# Keep memory current and verify local gates

## To do

- [x] Specify compatible context warnings and on-demand diagnostics.
- [x] Implement warnings, diagnostics, and real hook verification tests.
- [x] Document current canon, constraints, adapters, and selective upgrades.
- [x] Verify existing records and examples, update bilingual rules and CI configuration.

## Done when

- Existing 21 tests and new regression checks pass; lint remains compatible.
- Actual temporary-repository commits prove both hook rejection and acceptance.
- The template live tree stays empty and user records are preserved.

## Notes

- Spec: specs/lite-reliability.md. Candidate for 0.2.0; no remote publication.
- Windows / Python 3.11.15: 39 tests discovered, 38 passed, one POSIX execute-bit test
  skipped. All four real Git commit/hook tests ran and passed. Lint clean.
- Ubuntu and Python 3.10/current are configured in CI, not claimed as locally executed.
- This generated task was completed, then packaged in examples/ so adopters do not
  inherit the maintainer's live records. Its result is the checkable spec path above.
