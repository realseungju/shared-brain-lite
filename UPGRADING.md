# Adopt improvements without replacing your memory

This template is a starting point, not a repository to reset yours to. Your tasks,
sessions, context, decisions, knowledge, research, personal notes, and custom rules belong
to you. The empty-live-tree test applies to the distributed template only.

## From 0.1.0 to the 0.2.0 candidate

The task/session schema and generator output are unchanged. Existing records do not need
renaming or migration. An oversized context now emits WARN without blocking a commit.
The new diagnostic command is optional and read-only.

1. Commit or otherwise back up your current work. Record the template version or commit
   you originally adopted, and make the upgrade on a separate branch if possible.
2. Read the [changelog](CHANGELOG.md) and inspect the upstream diff against that version.
   Upstream changes do not automatically take precedence over your rules.
3. Apply selected changes to `infra/brain-lint.py`, `infra/brain-check.py`,
   `infra/hooks/pre-commit`, and their tests. Preserve local customizations; review each
   diff instead of copying the whole repository. The CI matrix change is optional for
   a repository that uses another CI service.
4. Merge the relevant prose into your rules and conventions. Keep your actual
   `system/context.md`, `system/decisions.md`, session index, and all live records.
   The new context placeholder and example records are reference material, not replacement
   files. Keep your tool entry points and custom hooks unless you choose to change them.
5. Run lint and diagnostics in your repository. Use a runnable Python 3.10+ command or
   interpreter path if `python` is not available. A missing command is not a clean result.

   ```sh
   python infra/brain-lint.py
   python infra/brain-check.py
   python infra/brain-check.py --json
   ```

6. Verify the hook's real rejection and acceptance behavior in temporary repositories:

   ```sh
   python -m unittest discover -s infra/tests -p test_pre_commit_hook.py -v
   ```

   The tests make temporary commits and do not commit, install hooks, or alter records in
   your working repository. They prove the distributed hook works in the test environment.
   They do not prove a custom hook, another machine's PATH, or an agent's approvals work.
   Check the actual connection with `brain-check` on each machine.
7. Test the merged generators and structural checks, and review your Git diff to confirm
   no existing records were replaced. Record the upstream version and selected changes
   in your own history. Revert only the upgrade changes if it fails; preserve unrelated
   work and records.

The template's full test suite includes `test_live_tree_ships_empty`. It intentionally
fails in a populated adopter repository. Run it on a clean template checkout when checking
packaging. In a populated adopter, run the behavior suites individually instead:

```sh
python -m unittest discover -s infra/tests -p test_brain_lint.py -v
python -m unittest discover -s infra/tests -p test_brain_check.py -v
python -m unittest discover -s infra/tests -p test_generators.py -v
```

## Read diagnostic states literally

| State | Meaning | What to do |
|---|---|---|
| OK | This specific check succeeded | Do not infer that an untested effect also succeeded |
| WARN | A limit or optional setup needs attention | Read the action; decide whether to change it |
| SKIP | The check could not run | Resolve the prerequisite before relying on it |
| ERROR | A required check failed | Fix it; do not treat exit 0 from a different command as proof |

`brain-check` exits 1 for any ERROR, otherwise 0. WARN and SKIP remain visible in text and
JSON. It checks the running interpreter and candidate Python commands on the current PATH;
Git's shell may have a different PATH. Hook connection is a file comparison, not a test
commit. Lint checks structure, not the truth or current validity of every conclusion.

The checker fetches nothing, changes no Git configuration, runs no hooks, and scans no
user-home agent settings. A custom hook is reported, never overwritten.

## Extend only when there is a real use case

Keep reusable logic in scripts and results in ordinary files. Add a thin optional adapter
for a tool's own capabilities; verify the same core operation still works from a shell
without that adapter. Each repository owns its rules and records. Coordinate one active
writer for a project area or shared rules file before overlapping edits.

Automatic task moves, worktree integration, model routing, external sync, and personal
planning are separate opt-ins. Do not import the parent brain's private records, machine
paths, model assignments, or operating history as defaults.
