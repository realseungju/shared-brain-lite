---
feature: lite-reliability
status: implemented
date: 2026-10-27
related_tasks: [T2026-10-27-lite-reliability]
---

# Keep memory current and verify local gates

## Purpose

Keep the small, dependency-free starter useful as records grow. Detect an oversized
context, make local check failures visible, and explain how to adopt improvements without
overwriting a user's memory. This is the scope authorized on 2026-10-27, not a port of the
parent repository's model routing, personal planner, or automatic Git integration.

## Compatibility

- Python 3.10+ and the standard library remain sufficient.
- Existing task/session fields, required headings, generator output, and the positional
  `python infra/brain-lint.py [root]` command stay unchanged.
- New context advice is a warning: it does not invalidate existing records or block commits.
- `research/` conventions stay advisory (ADR-001). There is no mandatory status file,
  guard field, research linter, or new startup reading step.
- The distribution keeps its live session and completed-task trees empty. This is a
  template packaging property, never an instruction to erase an adopter's records.

## Requirements

1. Warn when `system/context.md` exceeds **4,000 Unicode characters**, including Markdown
   and whitespace as read with normalized newlines. This is an editorial budget for a
   one-page starter, not a measured token limit or a claim about retrieval quality.
   Exactly 4,000 characters is allowed. Print the count, budget, and a concrete action:
   keep state, next step, important constraints, and links; move history to linked docs.
2. Lint exits 1 for structural errors, 0 for warnings or clean results, and 2 when it cannot
   read/check its input. A warning-only result must not be called clean.
3. Add an on-demand, read-only `infra/brain-check.py [--root PATH] [--json]`. Check the
   running Python, Python command candidates on the current PATH, exact Git root, hook
   connection, and lint execution. Report `OK`, `WARN`, `SKIP`, or `ERROR` per check.
   Missing tools, a non-repository, unreadable output, and a failed subprocess cannot
   become an OK result. Exit 1 for any ERROR, otherwise 0. JSON carries `schema_version: 1`,
   `checks`, and `counts`; it contains no incidental prose.
4. Resolve hook paths through Git, compare actual files, and accept equivalent absolute
   paths and copies. Report a missing or different hook as WARN without installing or
   replacing it. A file comparison is explicitly not proof that a hook executed.
5. Diagnostics run no hooks, commits, network calls, or writes. They inspect only the
   requested repository and the runtime used to check it, not user-home agent settings.
   Subprocesses have timeouts; failures include an actionable diagnostic.
6. Prove hook behavior with **real commits in temporary Git repositories**: reject an
   invalid record, accept a valid one, and allow an oversized-context warning. Also test
   runtime candidate fallback and no-runtime failure without touching a user's Git state.
   The hook accepts only a runnable Python 3.10+ candidate.
7. Run regression tests and lint in CI on Ubuntu and Windows, both Python 3.10 and a current
   Python. Reuse the existing pinned Actions; do not replace them from the parent repo.
8. Explain current canon versus history, preserving important constraints, scope between
   repositories, one active writer per shared area, and reusable cores with optional
   tool adapters. Use short rules plus optional worked examples, not another required
   record schema.
9. Add a selective-upgrade guide: back up/commit, inspect diffs, preserve live records and
   custom rules, apply selected compatible changes, verify generators/lint/hook, and
   recover by reverting only the upgrade. Do not suggest resetting a user's repository
   to the template or blanking its live tree.
10. Update English rules, Korean translations, examples, README, ADR, and changelog together.
    Keep translation provenance explicit. No release tag or remote publication is part
    of this implementation.

## Validation

- Preserve all 21 existing tests and add boundary, error, compatibility, and real-hook
  coverage for the new behavior.
- A temporary populated adopter repository retains its records during read-only checks.
- Invalid UTF-8, missing lint, nonzero lint, and a silent-success lint are visible errors.
- Hook tests must actually run where Git and its shell are available. A skipped test is
  reported as a limitation, not as successful gate verification.
- Documentation distinguishes a fixture/schema check from actual agent retrieval.
  A fresh-session walkthrough records which canonical paths should be opened; it is
  not an automated model score or an improvement claim.

## Deferred

Empty-task enforcement, freshness-based task moves, automatic pull/rebase/merge, external
Issue/calendar sync, LLM calls, model routing, home-directory scans, and new mandatory
research fields are outside this update.
