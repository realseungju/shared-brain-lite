from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from support import REPO, make_brain, run_script, write

SPEC = importlib.util.spec_from_file_location("brain_check", REPO / "infra/brain-check.py")
assert SPEC and SPEC.loader
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)
GIT = shutil.which("git")


@unittest.skipUnless(GIT, "Git is required for repository diagnostics")
class BrainCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="brain check 한글 ")
        self.root = Path(self.temp.name).resolve()
        make_brain(self.root)
        for name in ("brain-lint.py", "hooks/pre-commit"):
            target = self.root / "infra" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / "infra" / name, target)
        (self.root / "infra/hooks/pre-commit").chmod(0o755)
        self.git("init", "-q")
        self.git("config", "core.hooksPath", "infra/hooks")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        result = subprocess.run([GIT, *args], cwd=self.root, capture_output=True, text=True, check=True)
        return result.stdout.strip()

    def test_connected_hook_accepts_relative_absolute_and_copied_paths(self) -> None:
        for value in ("infra/hooks", str(self.root / "infra/hooks"), "custom hooks"):
            with self.subTest(value=value):
                if value == "custom hooks":
                    folder = self.root / value
                    folder.mkdir()
                    shutil.copy2(self.root / "infra/hooks/pre-commit", folder / "pre-commit")
                self.git("config", "core.hooksPath", value)
                result = check.check_hook(self.root, GIT)
                self.assertEqual(result["status"], "OK", result)
                self.assertIn("execution not verified", result["message"])

    def test_missing_or_custom_hook_warns_without_replacing_it(self) -> None:
        self.git("config", "core.hooksPath", "custom hooks")
        self.assertEqual(check.check_hook(self.root, GIT)["status"], "WARN")
        active = self.root / "custom hooks/pre-commit"
        write(active, "#!/bin/sh\nexit 0\n")
        before = active.read_bytes()
        result = check.check_hook(self.root, GIT)
        self.assertEqual(result["status"], "WARN")
        self.assertIn("differs", result["message"])
        self.assertEqual(active.read_bytes(), before)
        self.assertEqual(self.git("config", "core.hooksPath"), "custom hooks")

    @unittest.skipIf(os.name == "nt", "Windows Git does not use POSIX execute bits")
    def test_non_executable_hook_warns(self) -> None:
        (self.root / "infra/hooks/pre-commit").chmod(0o644)
        self.assertEqual(check.check_hook(self.root, GIT)["status"], "WARN")

    def test_nested_or_nonexistent_directory_is_not_a_git_root(self) -> None:
        for path in (self.root / "system", self.root / "absent"):
            with self.subTest(path=path):
                self.assertEqual(check.check_repository(path, GIT)["status"], "ERROR")

    def test_non_repository_is_not_ok(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(check.check_repository(Path(folder), GIT)["status"], "ERROR")

    def test_missing_git_is_error_and_hook_is_skipped(self) -> None:
        with patch.object(check.shutil, "which", return_value=None):
            results = {result["name"]: result for result in check.inspect(self.root)}
        self.assertEqual(results["repository"]["status"], "ERROR")
        self.assertEqual(results["hook"]["status"], "SKIP")
        self.assertEqual(results["python-commands"]["status"], "WARN")

    def test_python_command_fallback_and_timeout(self) -> None:
        results = [RuntimeError("timed out"), subprocess.CompletedProcess([], 0, "3.10.0\n", "")]
        with patch.object(check.shutil, "which", side_effect=lambda name: name), patch.object(
            check, "run", side_effect=results,
        ):
            result = check.check_python_commands(self.root)
        self.assertEqual(result["status"], "OK")
        self.assertIn("python runs Python 3.10.0", result["message"])

    def test_lint_warns_and_preserves_populated_adopter_records(self) -> None:
        run_script("new-task.py", "adopter", "--title", "Keep this", "--root", str(self.root))
        run_script(
            "new-session.py", "adopter", "--agent", "fixture", "--tags", "demo",
            "--hook", "Keep this record", "--did", "Existing work", "--next", "Continue",
            "--root", str(self.root),
        )
        write(self.root / "system/context.md", "가" * 4_001)
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*")
                  if p.is_file() and ".git" not in p.relative_to(self.root).parts}
        result = run_script("brain-check.py", "--root", str(self.root), "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["schema_version"], 1)
        lint = next(item for item in data["checks"] if item["name"] == "lint")
        self.assertEqual(lint["status"], "WARN")
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(self.root).parts}
        self.assertEqual(before, after)

    def test_lint_absent_failed_silent_or_unknown_summary_is_error(self) -> None:
        script = self.root / "infra/brain-lint.py"
        script.unlink()
        self.assertEqual(check.check_lint(self.root)["status"], "ERROR")
        programs = (
            "raise SystemExit(2)",
            "pass",
            "print('brain-lint: something went wrong')",
            "print('brain-lint: ERROR 1')",
            "print('[ERROR] bad'); print('brain-lint: clean ✓')",
        )
        for program in programs:
            with self.subTest(program=program):
                write(script, program)
                self.assertEqual(check.check_lint(self.root)["status"], "ERROR")

    def test_diagnostic_timeout_is_error(self) -> None:
        with patch.object(check.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 10)):
            self.assertEqual(check.check_repository(self.root, GIT)["status"], "ERROR")
            self.assertEqual(check.check_lint(self.root)["status"], "ERROR")

    def test_missing_root_has_nonzero_exit_and_explicit_skip(self) -> None:
        result = run_script("brain-check.py", "--root", str(self.root / "absent"), "--json")
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertGreater(data["counts"]["ERROR"], 0)
        self.assertGreater(data["counts"]["SKIP"], 0)


if __name__ == "__main__":
    unittest.main()
