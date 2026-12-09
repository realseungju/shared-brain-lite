"""Exercise the shipped hook through real commits, never a user's repository."""
from __future__ import annotations

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from support import REPO, make_brain, write

GIT = shutil.which("git")


@unittest.skipUnless(GIT, "Git is required for real pre-commit verification")
class PreCommitHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="brain hook 한글 ")
        self.root = Path(self.temp.name).resolve()
        make_brain(self.root)
        for name in ("brain-lint.py", "hooks/pre-commit"):
            target = self.root / "infra" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / "infra" / name, target)
        (self.root / "infra/hooks/pre-commit").chmod(0o755)
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_TERMINAL_PROMPT": "0", "PYTHONDONTWRITEBYTECODE": "1"}
        self.git("init", "-q")
        self.git("config", "user.name", "Hook fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.hooksPath", "infra/hooks")
        candidates = self.root / "runtime candidates"
        candidates.mkdir()
        for name in ("python3", "python", "py"):
            write(candidates / name, "#!/bin/sh\nexit 49\n")
            (candidates / name).chmod(0o755)
        # The first candidate behaves like a Windows Store stub. The second is real.
        write(candidates / "python", f"#!/bin/sh\nexec {shlex.quote(Path(sys.executable).as_posix())} \"$@\"\n")
        self.env["PATH"] = str(candidates) + os.pathsep + self.env.get("PATH", "")
        self.candidates = candidates

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str, must_succeed: bool = True) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [GIT, *args], cwd=self.root, env=self.env, capture_output=True,
            text=True, encoding="utf-8", errors="replace", check=must_succeed, timeout=30,
        )

    def commit(self) -> subprocess.CompletedProcess[str]:
        self.git("add", ".")
        return self.git("-c", "commit.gpgsign=false", "commit", "-m", "hook fixture", must_succeed=False)

    def test_real_commit_runs_hook_after_failed_python_candidate(self) -> None:
        result = self.commit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("brain-lint: clean", result.stdout + result.stderr)
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD").returncode, 0)

    def test_invalid_record_blocks_commit_and_creates_no_head(self) -> None:
        write(self.root / "tasks/backlog/T2026-10-27-example.md",
              "---\nid: wrong\ntitle: Example\nphase: planning\n---\n")
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("task id does not match filename", result.stdout + result.stderr)
        self.assertNotEqual(self.git("rev-parse", "--verify", "HEAD", must_succeed=False).returncode, 0)

    def test_context_warning_does_not_block_commit(self) -> None:
        write(self.root / "system/context.md", "가" * 4_001)
        result = self.commit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[WARN]", result.stdout + result.stderr)
        self.assertNotIn("brain-lint: clean", result.stdout + result.stderr)

    def test_no_runnable_python_blocks_commit(self) -> None:
        write(self.candidates / "python", "#!/bin/sh\nexit 49\n")
        result = self.commit()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("found no runnable Python 3.10+", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
