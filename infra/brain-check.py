#!/usr/bin/env python3
"""On-demand, read-only runtime, Git, hook-connection, and lint diagnostics."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

STATUSES = ("OK", "WARN", "SKIP", "ERROR")
PYTHON_CANDIDATES = ("python3", "python", "py")
PYTHON_PROBE = (
    "import sys; print(sys.version.split()[0]); sys.exit(sys.version_info < (3, 10))"
)


def finding(name: str, status: str, message: str) -> dict[str, str]:
    return {"name": name, "status": status, "message": message}


def run(argv: list[str], root: Path, timeout: int = 10) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            argv, cwd=root, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"could not run {Path(argv[0]).name}: {exc}") from exc


def diagnostic(result: subprocess.CompletedProcess[str]) -> str:
    return (result.stderr.strip() or result.stdout.strip() or "no diagnostic output")[-500:]


def check_python_commands(root: Path) -> dict[str, str]:
    """Probe the names the hook uses; the Git shell can still have a different PATH."""
    failures = []
    for candidate in PYTHON_CANDIDATES:
        executable = shutil.which(candidate)
        if not executable:
            failures.append(f"{candidate}: missing")
            continue
        try:
            result = run([executable, "-c", PYTHON_PROBE], root, timeout=5)
        except RuntimeError as exc:
            failures.append(f"{candidate}: {exc}")
            continue
        if result.returncode == 0:
            return finding("python-commands", "OK", f"{candidate} runs Python {result.stdout.strip()}")
        failures.append(f"{candidate}: not a runnable Python 3.10+")
    return finding(
        "python-commands", "WARN",
        "; ".join(failures) + "; install Python 3.10+ on PATH for the Git hook; "
        "the interpreter running this check does not prove the Git shell can find it",
    )


def check_repository(root: Path, git: str | None) -> dict[str, str]:
    if not root.is_dir():
        return finding("repository", "ERROR", f"directory does not exist: {root}")
    if not git:
        return finding("repository", "ERROR", "Git not found on PATH; install Git")
    try:
        result = run([git, "rev-parse", "--show-toplevel"], root)
        if result.returncode:
            return finding("repository", "ERROR", f"cannot read Git root: {diagnostic(result)}")
        if not result.stdout.strip():
            return finding("repository", "ERROR", "Git returned no root; check the working directory")
        actual = Path(result.stdout.strip()).resolve()
        if actual != root:
            return finding("repository", "ERROR", f"requested directory is not the Git root; use --root {actual}")
        return finding("repository", "OK", str(actual))
    except (RuntimeError, OSError) as exc:
        return finding("repository", "ERROR", str(exc))


def check_hook(root: Path, git: str) -> dict[str, str]:
    try:
        result = run([git, "rev-parse", "--git-path", "hooks/pre-commit"], root)
        if result.returncode or not result.stdout.strip():
            return finding("hook", "ERROR", f"cannot resolve active hook: {diagnostic(result)}")
        path = Path(result.stdout.strip())
        active = (path if path.is_absolute() else root / path).resolve()
        source = root / "infra/hooks/pre-commit"
        if not source.is_file():
            return finding("hook", "ERROR", "infra/hooks/pre-commit is missing; restore the distributed hook")
        if not active.is_file():
            return finding(
                "hook", "WARN", "no active pre-commit hook; opt in with "
                "git config core.hooksPath infra/hooks",
            )
        if active.read_bytes() != source.read_bytes():
            return finding("hook", "WARN", f"active hook differs: {active}; inspect before replacing a custom hook")
        if os.name != "nt" and not os.access(active, os.X_OK):
            return finding("hook", "WARN", f"active hook is not executable: {active}; enable its execute bit")
        return finding("hook", "OK", "connected to distributed hook; file comparison only, execution not verified")
    except (RuntimeError, OSError) as exc:
        return finding("hook", "ERROR", str(exc))


def check_lint(root: Path) -> dict[str, str]:
    script = root / "infra/brain-lint.py"
    if not script.is_file():
        return finding("lint", "ERROR", "infra/brain-lint.py is missing; restore it before checking records")
    try:
        result = run([sys.executable, "-B", str(script), str(root)], root, timeout=30)
    except RuntimeError as exc:
        return finding("lint", "ERROR", str(exc))
    lines = result.stdout.splitlines()
    if result.returncode or any(line.startswith(("[ERROR]", "[FATAL]")) for line in lines):
        return finding("lint", "ERROR", f"lint failed (exit {result.returncode}): {diagnostic(result)}")
    summaries = [line for line in lines if line.startswith("brain-lint: ")]
    if not summaries:
        return finding("lint", "ERROR", "lint returned no summary; inspect the script instead of assuming clean")
    summary = summaries[-1]
    counts = re.fullmatch(r"brain-lint: ERROR (\d+)(?: · WARN (\d+))?", summary)
    if counts and int(counts[1]):
        return finding("lint", "ERROR", f"lint reports errors despite exit 0: {summary}")
    if not counts and summary != "brain-lint: clean ✓":
        return finding("lint", "ERROR", f"unrecognized lint summary: {summary}; inspect the script")
    if (counts and int(counts[2] or 0)) or any(line.startswith("[WARN]") for line in lines):
        return finding("lint", "WARN", summary + "; run python infra/brain-lint.py for actions")
    return finding("lint", "OK", summary)


def inspect(root: Path) -> list[dict[str, str]]:
    checks = [finding(
        "python", "OK" if sys.version_info >= (3, 10) else "ERROR",
        f"running Python {sys.version.split()[0]}: {sys.executable}",
    )]
    if root.is_dir():
        checks.append(check_python_commands(root))
    else:
        checks.append(finding("python-commands", "SKIP", "requested directory is missing"))
    git = shutil.which("git")
    repository = check_repository(root, git)
    checks.append(repository)
    checks.append(
        check_hook(root, git) if repository["status"] == "OK" and git else
        finding("hook", "SKIP", "Git root could not be verified; hook connection was not checked")
    )
    checks.append(check_lint(root))
    return checks


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--json", action="store_true", help="one structured result, without prose")
    args = parser.parse_args()
    checks = inspect(args.root.resolve())
    counts = {status: sum(check["status"] == status for check in checks) for status in STATUSES}
    if args.json:
        print(json.dumps({"schema_version": 1, "checks": checks, "counts": counts}, ensure_ascii=False))
    else:
        for check in checks:
            print(f"[{check['status']}] {check['name']}: {check['message']}")
        print(f"brain-check: ERROR {counts['ERROR']} · WARN {counts['WARN']} · SKIP {counts['SKIP']}")
        print("Read-only. Hook connection is not execution proof; see the temporary-repository hook tests.")
    return 1 if counts["ERROR"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
