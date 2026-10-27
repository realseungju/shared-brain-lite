---
date: 2026-10-27
agent: Codex
slug: lite-reliability
tags: [lite, reliability, infra]
---

# 2026-10-27 — Codex — lite-reliability

## What was done

Added a nonblocking context budget, on-demand diagnostics, real temporary-repository hook tests, OS/Python CI matrix, current-state examples, and selective-upgrade guidance.

## Decisions and why

ADR-004 preserves the existing record schema, standard-library core, advisory research conventions, and empty template live tree.

## Open and next

Remote publication and CI runs are not part of this change; review CI when publishing the candidate.

## Cautions

Windows/Python 3.11.15: 38 tests passed and one POSIX-only test skipped. Hook file matching is not execution proof. Diagnostics may warn about optional PATH or hook setup. A populated adopter must not run the template-empty-tree test as a cleanup instruction.
