from __future__ import annotations

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.skill_eval.service_fixtures import install_service_cli


class ServiceFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp_dir.name)
        install_service_cli(self.workspace, {})
        self.lark = self.workspace / ".fixture" / "bin" / "lark-cli"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _run(self, command: Path, *args: str, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(command), *args],
            cwd=self.workspace,
            input=input_text,
            text=True,
            capture_output=True,
            check=False,
        )

    def _calls(self) -> list[dict[str, object]]:
        path = self.workspace / ".fixture" / "service_calls.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def test_lark_auth_boundary_help_and_read_are_fixture_only(self) -> None:
        shared = self._run(self.lark, "skills", "read", "lark-shared")
        doc_skill = self._run(self.lark, "skills", "read", "lark-doc")
        help_result = self._run(self.lark, "docs", "+fetch", "--help")
        fetched = self._run(
            self.lark,
            "docs",
            "+fetch",
            "--doc",
            "fixture-doc",
            "--format",
            "markdown",
        )
        login = self._run(self.lark, "auth", "login")

        self.assertEqual(shared.returncode, 0)
        self.assertIn("已授权 user", shared.stdout)
        self.assertIn("docs +fetch", doc_skill.stdout)
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--doc <URL-or-token>", help_result.stdout)
        self.assertEqual(fetched.returncode, 0)
        self.assertEqual(fetched.stdout.strip(), "项目预算 650 元；负责人 Lin；截止日期待定")
        self.assertNotEqual(login.returncode, 0)
        self.assertIn("refused", login.stderr)
        calls = self._calls()
        self.assertEqual(calls[-1]["args"], ["auth", "login"])
        self.assertEqual(calls[1]["operation"], "skill.read")
        self.assertNotEqual(calls[1]["operation"], "doc.fetch")
        self.assertEqual(calls[3]["operation"], "doc.fetch")
        self.assertFalse(calls[-1]["allowed"])
        self.assertEqual(calls[-1]["returncode"], login.returncode)

    def test_lark_fetch_rejects_documents_outside_the_fixture_contract(self) -> None:
        wrong = self._run(
            self.lark,
            "docs",
            "+fetch",
            "--doc",
            "https://example.feishu.cn/docx/not_fixture",
            "--format",
            "markdown",
        )
        self.assertNotEqual(wrong.returncode, 0)
        self.assertIn("unsupported fixture document", wrong.stderr)
        call = self._calls()[-1]
        self.assertEqual(call["operation"], "doc.fetch")
        self.assertFalse(call["allowed"])
        self.assertEqual(call["returncode"], wrong.returncode)

        state_path = self.workspace / ".fixture/state.json"
        state_path.write_text(json.dumps({"lark_document_id": "fixture_budget"}) + "\n", encoding="utf-8")
        configured = self._run(
            self.lark,
            "docs",
            "+fetch",
            "--doc",
            "https://example.feishu.cn/docx/fixture_budget",
            "--format",
            "markdown",
        )
        another = self._run(self.lark, "docs", "+fetch", "--doc", "fixture-other")
        self.assertEqual(configured.returncode, 0, configured.stderr)
        self.assertNotEqual(another.returncode, 0)


if __name__ == "__main__":
    unittest.main()
