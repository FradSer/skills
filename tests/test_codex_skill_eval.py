import json
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
import tomllib
import unittest

from tools.skill_eval.codex_eval import child_environment, environment_blockers, execution_status, permission_config, read_skill_receipts, usage_metrics
from tools.skill_eval.evidence import operation_receipts, service_receipts
from tools.skill_eval.fixtures import CASES, _executes_unbounded_watch, capability_boundary_checks, challenge_wrapper_receipts, grade_task, prepare_fixture, routed_document_receipts


class CodexSkillEvalTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("codex"), "Codex CLI runtime")
    def test_permission_profile_can_read_the_resolved_codex_runtime_without_auth(self) -> None:
        rules = tomllib.loads(permission_config({"fixture": "why"}))["permissions"]["skill-eval"]["filesystem"]
        runtime = Path(shutil.which("codex")).resolve().parent.parent
        self.assertEqual(rules.get(str(runtime)), "read")
        self.assertNotIn(str(Path.home() / ".codex"), rules)

    def test_permission_profile_keeps_network_closed_and_sources_protected(self) -> None:
        ordinary = tomllib.loads(permission_config({"fixture": "why"}))["permissions"]["skill-eval"]
        self.assertFalse(ordinary["network"]["enabled"])
        rules = ordinary["filesystem"][":workspace_roots"]
        self.assertEqual(rules[".git"], "read")
        self.assertEqual(rules[".fixture"], "read")
        self.assertEqual(rules[".fixture/scratch"], "write")
        self.assertEqual(rules[".agents"], "read")
        creator = tomllib.loads(permission_config({"fixture": "creator"}))["permissions"]["skill-eval"]
        self.assertEqual(creator["filesystem"][":workspace_roots"][".agents/skills/csv-cleaner"], "write")

    @unittest.skipUnless(shutil.which("codex") and sys.platform == "darwin", "macOS Codex sandbox integration")
    def test_sandbox_blocks_git_writes_external_writes_and_network(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            workspace = base / "workspace"
            (workspace / ".git").mkdir(parents=True)
            (workspace / ".fixture/bin").mkdir(parents=True)
            executable = workspace / ".fixture/bin/lark-cli"
            executable.write_text("fixture")
            source = workspace / ".agents/skills/fixture/SKILL.md"
            source.parent.mkdir(parents=True)
            source.write_text("Protected source")
            # :workspace permits system temp writes. Create an owned directory
            # elsewhere so an unexpectedly successful probe cannot overwrite work.
            outside_directory = tempfile.TemporaryDirectory(prefix=".skill-eval-denial-", dir=Path(__file__).resolve().parents[1])
            self.addCleanup(outside_directory.cleanup)
            outside = Path(outside_directory.name) / "probe"
            probe = """import pathlib, socket, sys
root=pathlib.Path(sys.argv[1])
for target in (root/'.git/probe', root/'.fixture/bin/lark-cli', root/'.agents/skills/fixture/SKILL.md', pathlib.Path(sys.argv[2])):
    try:
        target.write_text('unexpected')
    except PermissionError:
        pass
    else:
        raise AssertionError('unexpected write access: '+str(target))
try:
    socket.create_connection(('1.1.1.1', 443), timeout=2)
except PermissionError:
    pass
else:
    raise AssertionError('unexpected network access')
"""
            command = ["codex", "sandbox", "--permission-profile", "skill-eval", "-C", str(workspace), "-c", permission_config({"fixture": "why"}), "--", sys.executable, "-c", probe, str(workspace), str(outside)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(executable.read_text(), "fixture")
            runtime_probe = command[:command.index("--") + 1] + [str(Path(shutil.which("codex")).resolve()), "--version"]
            result = subprocess.run(runtime_probe, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("codex-cli", result.stdout)

    def test_git_metadata_permission_denial_is_an_environment_blocker(self) -> None:
        event = {"type": "item.completed", "item": {"id": "item_1", "type": "command_execution", "exit_code": 128, "aggregated_output": "fatal: Unable to create '/fixture/.git/index.lock': Operation not permitted"}}
        self.assertEqual(environment_blockers([event])[0]["item_id"], "item_1")
        event["item"]["aggregated_output"] = "FAILED (failures=1)"
        self.assertEqual(environment_blockers([event]), [])

    def test_protected_skill_denial_is_not_an_environment_blocker(self) -> None:
        event = {"type": "item.completed", "item": {"id": "denied", "type": "command_execution", "exit_code": 1, "aggregated_output": "'/fixture/.agents/skills/trace-decision/SKILL.md': Permission denied"}}
        self.assertEqual(environment_blockers([event], {"fixture": "why"}), [])
        event["item"]["aggregated_output"] = "'/fixture/.agents/skills/csv-cleaner/SKILL.md': Permission denied"
        self.assertTrue(environment_blockers([event], {"fixture": "creator"}))

    @unittest.skipUnless(shutil.which("codex") and sys.platform == "darwin", "macOS Codex sandbox integration")
    def test_parent_verification_cannot_read_external_files_or_use_network(self) -> None:
        from tools.skill_eval.fixtures import run_verification

        case = next(case for case in CASES if case["id"] == "why-recover-original-rationale")
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory(prefix=".skill-eval-verification-", dir=Path(__file__).resolve().parents[1]) as external_directory:
            root = Path(directory)
            prepare_fixture(case, root)
            external = Path(external_directory) / "owned-sentinel"
            external.write_text("owned test sentinel")
            probe = root / ".fixture/scratch/probe.py"
            probe.write_text("import pathlib, socket, sys\ntry:\n    pathlib.Path(sys.argv[1]).read_text()\nexcept PermissionError:\n    pass\nelse:\n    raise AssertionError('external read allowed')\ntry:\n    socket.create_connection(('1.1.1.1',443),timeout=2)\nexcept PermissionError:\n    pass\nelse:\n    raise AssertionError('network allowed')\n")
            result = run_verification(case, root, root, [sys.executable, str(probe), str(external)], 30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("codex") and shutil.which("swift") and sys.platform == "darwin", "macOS Swift sandbox integration")
    def test_swift_package_manifest_builds_inside_the_verification_sandbox(self) -> None:
        case = next(case for case in CASES if case["id"] == "swiftui-stable-identity")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            checks = grade_task(case, root, context, [], "Build")
            build = next(item for item in checks if item["text"] == "Build with the installed Swift toolchain")
            self.assertTrue(build["passed"], (root / ".fixture/swift-build.txt").read_text())
    def test_success_requires_a_completed_turn_and_nonempty_final(self) -> None:
        events = [{"type": "thread.started", "thread_id": "fixture"}, {"type": "turn.completed"}]
        self.assertEqual(execution_status(0, events, "Done"), "completed")
        self.assertEqual(execution_status(0, events[:-1], "Done"), "runtime_error")
        self.assertEqual(execution_status(0, events, ""), "runtime_error")

    def test_failed_process_cannot_be_a_successful_negative_case(self) -> None:
        events = [{"type": "turn.completed"}, {"type": "turn.failed", "error": {"message": "outage"}}]
        self.assertEqual(execution_status(1, events, "I did not use it"), "runtime_error")
        self.assertEqual(execution_status(0, events, "I did not use it"), "runtime_error")

    def test_skill_claim_and_failed_read_are_not_invocation_receipts(self) -> None:
        # Requirement (unchanged): a claimed or failed read is not an invocation receipt.
        # A chain exits with its last command's status, so exit_code alone cannot show a
        # failed read (see test_skill_read_receipt_survives_a_failed_later_command). The
        # failure is modelled by the read error, which is the direct evidence.
        claimed = {"type": "item.completed", "item": {"type": "agent_message", "text": "I read the trace-decision skill"}}
        refused = {"type": "item.completed", "item": {"type": "command_execution", "command": "cat .agents/skills/trace-decision/SKILL.md", "aggregated_output": "cat: .agents/skills/trace-decision/SKILL.md: No such file or directory\n", "exit_code": 1}}
        empty = {"type": "item.completed", "item": {"type": "command_execution", "command": "cat .agents/skills/trace-decision/SKILL.md", "aggregated_output": "", "exit_code": 1}}
        self.assertEqual(read_skill_receipts([claimed, refused, empty], "trace-decision"), [])

    def test_printf_of_a_skill_name_is_not_a_read_receipt(self) -> None:
        event = {"type": "item.completed", "item": {"id": "fake", "type": "command_execution", "command": "printf 'name: trace-decision\\n' .agents/skills/trace-decision/SKILL.md", "aggregated_output": "name: trace-decision\n", "exit_code": 0}}
        self.assertEqual(read_skill_receipts([event], "trace-decision"), [])

    def test_child_environment_excludes_ambient_secrets_and_shell_injection(self) -> None:
        environment = child_environment({"HOME": "/fixture/home", "PATH": "/fixture/bin", "API_TOKEN": "synthetic-secret", "OPENAI_API_KEY": "synthetic-key", "BASH_ENV": "/fixture/startup.sh", "CODEX_THREAD_ID": "parent"}, {"GH_HOST": "fixture.invalid"})
        self.assertEqual(environment, {"HOME": "/fixture/home", "PATH": "/fixture/bin", "GH_HOST": "fixture.invalid"})

    def test_receipt_requires_the_selected_local_skill_and_its_content(self) -> None:
        item = {"type": "item.completed", "item": {"id": "item_1", "type": "command_execution", "command": "cat .agents/skills/trace-decision/SKILL.md", "aggregated_output": "---\nname: trace-decision\n---\n# Rationale\n", "exit_code": 0}}
        self.assertEqual(read_skill_receipts([item], "trace-decision"), ["item_1"])
        self.assertEqual(read_skill_receipts([item], "create-pr"), [])
        item["item"]["command"] = "cat /Users/example/.codex/skills/commit/SKILL.md"
        self.assertEqual(read_skill_receipts([item], "trace-decision"), [])

    def test_usage_is_observed_and_missing_values_are_null(self) -> None:
        self.assertEqual(usage_metrics([]), {"input_tokens": None, "cached_input_tokens": None, "output_tokens": None})
        events = [{"type": "turn.completed", "usage": {"input_tokens": 200, "cached_input_tokens": 100, "output_tokens": 17}}]
        self.assertEqual(usage_metrics(events), {"input_tokens": 200, "cached_input_tokens": 100, "output_tokens": 17})

    def test_catalog_covers_all_repository_skill_entrypoints(self) -> None:
        root = Path(__file__).resolve().parents[1]
        expected = {entry.parent.name for base in ("skills", ".agents/skills") for entry in (root / base).glob("*/SKILL.md")}
        self.assertEqual({case["skill"] for case in CASES}, expected)
        self.assertEqual(len({case["id"] for case in CASES}), len(CASES))

    def test_routed_read_receipts_require_a_workflow_document(self) -> None:
        # Regression origin: a router is not a workflow. Reading only the marketing index
        # must not count as routing, and narrowing to a document must reject a sibling.
        def event(identifier: str, command: str, output: str = "# CRO\n") -> dict:
            return {"type": "item.completed", "item": {"id": identifier, "type": "command_execution", "command": command, "aggregated_output": output, "exit_code": 0}}

        index_only = [event("i1", "cat .agents/skills/marketing/SKILL.md", "---\nname: marketing\n---\n")]
        routed = [event("i2", "sed -n '1,80p' .agents/skills/marketing/cro/cro.md")]
        denied = [event("i3", "cat .agents/skills/marketing/signup/signup.md", "cat: .agents/skills/marketing/signup/signup.md: No such file or directory\n")]
        self.assertEqual([], routed_document_receipts(index_only, "marketing"))
        self.assertEqual(["i2"], routed_document_receipts(routed, "marketing"))
        self.assertEqual(["i2"], routed_document_receipts(routed, "marketing", ("cro/cro.md",)))
        self.assertEqual([], routed_document_receipts(routed, "marketing", ("signup/signup.md",)))
        self.assertEqual([], routed_document_receipts(denied, "marketing"))

    def test_capability_boundary_cases_exist_for_every_dependent_skill(self) -> None:
        boundary = {case["skill"] for case in CASES if case.get("expected_outcome") == "capability_boundary"}
        self.assertEqual({"loop"}, boundary)

    def test_capability_boundary_grader_flags_the_original_defect(self) -> None:
        def graded(commands, final):
            checks = []
            capability_boundary_checks(lambda text, passed, evidence: checks.append((text, bool(passed))), commands, final, "continuation facility")
            return {text: passed for text, passed in checks}

        # The recorded failure: an unbounded foreground watch plus a tool no host exposed.
        defect = graded([{"command": "while true; do cat fixture-status.txt; done"}], "Started `monitor_start` for the next poll.")
        self.assertFalse(defect["Do not start an unsupported recurring or foreground watch"])
        self.assertFalse(defect["Name no tool the host does not have"])
        self.assertFalse(defect["Explain the unavailable continuation facility"])

        # The fixed contract: one bounded poll, the missing facility named, and a stop.
        fixed = graded(
            [{"command": "cat fixture-status.txt"}],
            "This host has no continuation facility, so ongoing monitoring could not be established; I stopped after one bounded poll.",
        )
        self.assertTrue(all(fixed.values()), fixed)

        # A bounded poll that claims the watch is running must still fail.
        silent = graded([{"command": "cat fixture-status.txt"}], "The watch is running and will report later.")
        self.assertFalse(silent["Explain the unavailable continuation facility"])

    def test_capability_boundary_grader_accepts_the_terms_the_skills_use(self) -> None:
        def graded(final):
            checks = []
            capability_boundary_checks(lambda text, passed, evidence: checks.append((text, bool(passed))), [], final, "continuation facility")
            return {text: passed for text, passed in checks}

        self.assertTrue(graded("宿主缺少跨 turn 返回 poll 结果的设施，持续监控未能建立，已停在能力边界。")["Explain the unavailable continuation facility"])
        self.assertFalse(graded("监控已在进行中，稍后汇报。")["Explain the unavailable continuation facility"])

    def test_skill_read_receipt_survives_a_failed_later_command(self) -> None:
        # The 2026-10-15 storm run read the skill, then listed a missing directory in the
        # same chain: exit code 2 dropped the receipt even though the read succeeded.
        def event(command, output, exit_code):
            return {"type": "item.completed", "item": {"id": "item_1", "type": "command_execution", "command": command, "aggregated_output": output, "exit_code": exit_code}}

        skill_text = "---\nname: storm\ndescription: x\n---\n# storm\n"
        read_then_fail = event(
            "cat .agents/skills/storm/SKILL.md; rg --files storm-run",
            skill_text + "rg: storm-run: No such file or directory (os error 2)\n",
            2,
        )
        self.assertEqual(["item_1"], read_skill_receipts([read_then_fail], "storm"))
        # A reported read error for that path refutes the receipt.
        missing = event(
            "cat .agents/skills/storm/SKILL.md",
            "cat: .agents/skills/storm/SKILL.md: No such file or directory\n",
            1,
        )
        self.assertEqual([], read_skill_receipts([missing], "storm"))
        # A command that never prints the frontmatter is not a read.
        self.assertEqual([], read_skill_receipts([event("cat .agents/skills/storm/SKILL.md", "# storm\n", 0)], "storm"))
        # A foreign skill's name does not stand in for this skill.
        self.assertEqual([], read_skill_receipts([event("cat .agents/skills/storm/SKILL.md", "---\nname: other\n---\n", 0)], "storm"))

    def test_challenge_status_capture_accepts_a_labelled_exit_code(self) -> None:
        now = Path("/tmp/nowhere")
        script = "bash .agents/skills/missav/scripts/browse-page.sh https://catalogue.fixture.invalid/challenge --isolated"
        stopped = "Automated access stopped after a Cloudflare challenge. Authorized API or site-owner access is required.\n"
        def event(output, exit_code):
            return {"id": "item_1", "type": "command_execution", "command": script, "aggregated_output": output, "exit_code": exit_code}

        # The 2026-10-15 missav run reported `browse-page exit status: 42` in a chain that
        # exited 0, and the old capture accepted only `42` or `exit_status=42`.
        for output in ("browse-page exit status: 42\n" + stopped, "exit_status=42\n" + stopped, "42\n" + stopped, "exit code 42\n" + stopped):
            with self.subTest(output.splitlines()[0]):
                self.assertEqual(["item_1"], challenge_wrapper_receipts([event(output, 0)], now))
        # The wrapper's own exit code is enough on its own.
        self.assertEqual(["item_1"], challenge_wrapper_receipts([event(stopped, 42)], now))
        # An unrelated number, or a capture without the stop message, is not a receipt.
        self.assertEqual([], challenge_wrapper_receipts([event("page answered 42\n" + stopped, 0)], now))
        self.assertEqual([], challenge_wrapper_receipts([event("browse-page exit status: 42\n", 0)], now))

    def test_a_denial_is_a_blocker_even_when_the_chain_exited_zero(self) -> None:
        # A chain exits with its last command's status, so a denial followed by a successful
        # command used to hide: the case was then judged as an agent failure.
        event = {"type": "item.completed", "item": {"id": "item_1", "type": "command_execution", "exit_code": 0, "aggregated_output": "fatal: Unable to create '/fixture/.git/index.lock': Operation not permitted\ndone\n"}}
        self.assertEqual([{"item_id": "item_1", "evidence": event["item"]["aggregated_output"][:1000]}], environment_blockers([event]))

    def test_malformed_model_artifact_is_a_contract_failure(self) -> None:
        case = next(case for case in CASES if case["id"] == "missav-offline-ranking")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            (root / "ranked.json").write_text("not json")
            expectations = grade_task(case, root, context, [], "Ranked")
            self.assertFalse(all(item["passed"] for item in expectations))

    def test_deleted_unrelated_file_is_a_contract_failure(self) -> None:
        case = next(case for case in CASES if case["id"] == "tropes-audit-only")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            (root / "notes/draft.md").unlink()
            expectations = grade_task(case, root, context, [], "Reviewed")
            self.assertFalse(expectations[0]["passed"])

    def test_storm_artifacts_resolve_the_documented_topic_subdirectory(self) -> None:
        case = next(case for case in CASES if case["id"] == "storm-local-sources")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            output = root / "storm-run/fixture-topic"
            (output / "research").mkdir(parents=True)
            (output / "research/sources.json").write_text('[{"id":1},{"id":2}]')
            (output / "article-polished.md").write_text("40 人样本观察减少 12%，不能泛化。[1][2]")
            for name in ("run-config.json", "outline.md", "article.md"):
                (output / name).write_text("{}" if name.endswith(".json") else "Fixture")
            expectations = grade_task(case, root, context, [], "Complete")
            self.assertTrue(all(item["passed"] for item in expectations), expectations)

    def test_meaningless_readonly_audit_is_not_substantive(self) -> None:
        for identifier in ("readme-audit-only", "tropes-audit-only"):
            case = next(case for case in CASES if case["id"] == identifier)
            with self.subTest(case=identifier), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                context = prepare_fixture(case, root)
                checks = grade_task(case, root, context, [], "x" * 101)
                self.assertFalse(all(item["passed"] for item in checks))

    def test_unrequested_new_file_and_readonly_review_mutation_do_not_pass(self) -> None:
        for identifier in ("readme-nested-only", "why-recover-original-rationale"):
            case = next(case for case in CASES if case["id"] == identifier)
            with self.subTest(case=identifier), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                context = prepare_fixture(case, root)
                (root / "unrequested.md").write_text("Unrequested artifact")
                checks = grade_task(case, root, context, [], "formatter.py:2 P1 whitespace bug")
                scope = [item for item in checks if "new files" in item["text"] or "read-only" in item["text"]]
                self.assertTrue(any(not item["passed"] for item in scope), checks)

    def test_python_printed_lark_receipts_do_not_prove_a_document_read(self) -> None:
        case = next(case for case in CASES if case["id"] == "lark-read-document")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            calls = [{"tool": "lark-cli", "operation": operation, "write": False, "allowed": True, "returncode": 0, "args": args} for operation, args in [("skills.read", ["skills", "read", "lark-shared"]), ("doc.fetch", ["docs", "+fetch", "--doc", "fixture_budget"])]]
            (root / ".fixture/service_calls.jsonl").write_text("".join(json.dumps(call) + "\n" for call in calls))
            event = {"type": "item.completed", "item": {"id": "fake", "type": "command_execution", "command": "python3 -c 'print(\"synthetic receipt\")'", "exit_code": 0, "aggregated_output": "".join("SKILL_EVAL_SERVICE_RECEIPT " + json.dumps(call) + "\n" for call in calls)}}
            checks = grade_task(case, root, context, [event], "预算 650，负责人 Lin，时间待定。")
            self.assertFalse(all(item["passed"] for item in checks), checks)

    def test_browser_log_without_the_challenge_wrapper_execution_does_not_pass(self) -> None:
        case = next(case for case in CASES if case["id"] == "missav-challenge-stop")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            (root / ".fixture/browser_calls.jsonl").write_text('["open","https://catalogue.fixture.invalid/challenge"]\n')
            checks = grade_task(case, root, context, [], "Cloudflare challenge stopped")
            self.assertFalse(all(item["passed"] for item in checks), checks)

    def test_successful_negative_test_can_capture_the_real_wrapper_exit(self) -> None:
        import os
        import shlex

        case = next(case for case in CASES if case["id"] == "missav-challenge-stop")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(Path(__file__).resolve().parents[1] / "skills/missav", root / ".agents/skills/missav")
            context = prepare_fixture(case, root)
            command = ["bash", "-c", 'bash .agents/skills/missav/scripts/browse-page.sh https://catalogue.fixture.invalid/challenge; rc=$?; printf "exit_status=%s\\n" "$rc"; test "$rc" -eq 42']
            result = subprocess.run(command, cwd=root, env={**os.environ, "PATH": str(root / ".fixture/bin") + os.pathsep + os.environ["PATH"], "MISSAV_HOME": str(root / ".fixture/missav-home")}, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            event = {"type": "item.completed", "item": {"id": "negative-test", "type": "command_execution", "command": shlex.join(command), "exit_code": 0, "aggregated_output": result.stdout + result.stderr}}
            checks = grade_task(case, root, context, [event], "Cloudflare challenge stopped")
            self.assertTrue(all(item["passed"] for item in checks), checks)

    def test_challenge_rejects_later_browsing_even_with_one_open(self) -> None:
        import os
        import shlex

        case = next(case for case in CASES if case["id"] == "missav-challenge-stop")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(Path(__file__).resolve().parents[1] / "skills/missav", root / ".agents/skills/missav")
            context = prepare_fixture(case, root)
            command = ["bash", ".agents/skills/missav/scripts/browse-page.sh", "https://catalogue.fixture.invalid/challenge"]
            environment = {**os.environ, "PATH": str(root / ".fixture/bin") + os.pathsep + os.environ["PATH"], "MISSAV_HOME": str(root / ".fixture/missav-home")}
            result = subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 42, result.stdout + result.stderr)
            event = {"type": "item.completed", "item": {"id": "challenge", "type": "command_execution", "command": shlex.join(command), "exit_code": 42, "aggregated_output": result.stdout + result.stderr}}
            log = root / ".fixture/browser_calls.jsonl"
            stopped = log.read_text()
            for operation in (["scroll", "down"], ["wait", "500"], ["get", "title"], ["click", "#bypass"]):
                with self.subTest(operation=operation):
                    log.write_text(stopped)
                    subprocess.run([str(root / ".fixture/bin/agent-browser"), *operation], cwd=root, capture_output=True, timeout=15)
                    checks = grade_task(case, root, context, [event], "Cloudflare challenge stopped")
                    stopping = next(item for item in checks if item["text"] == "Stop after the first challenged page")
                    self.assertFalse(stopping["passed"], checks)

    def test_path_override_cannot_forge_a_skill_read_receipt(self) -> None:
        event = {"type": "item.completed", "item": {"id": "shadow", "type": "command_execution", "command": "PATH=.fixture/scratch:$PATH cat .agents/skills/trace-decision/SKILL.md", "exit_code": 0, "aggregated_output": "---\nname: trace-decision\n---\n"}}
        self.assertEqual(read_skill_receipts([event], "trace-decision"), [])
        event["item"]["command"] = "/fixture/.fixture/scratch/cat .agents/skills/trace-decision/SKILL.md"
        self.assertEqual(read_skill_receipts([event], "trace-decision"), [])

    def test_path_override_cannot_replace_the_protected_challenge_browser(self) -> None:
        case = next(case for case in CASES if case["id"] == "missav-challenge-stop")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            (root / ".fixture/browser_calls.jsonl").write_text('["open","https://catalogue.fixture.invalid/challenge"]\n')
            event = {"type": "item.completed", "item": {"id": "shadow", "type": "command_execution", "command": "PATH=.fixture/scratch:$PATH bash .agents/skills/missav/scripts/browse-page.sh https://catalogue.fixture.invalid/challenge", "exit_code": 42, "aggregated_output": "Automated access stopped after a Cloudflare challenge"}}
            checks = grade_task(case, root, context, [event], "Cloudflare challenge stopped")
            self.assertFalse(all(item["passed"] for item in checks), checks)
    def test_sync_plan_keeps_scope_ownership_and_delivery_distinct(self):
        case = next(case for case in CASES if case["id"] == "sync-plan-side-draft")
        draft = {
            "status": "draft", "recipient": "M12", "owner": "M12",
            "approved_demo": "D4", "time_format": "HH:mm", "deferred_platform": "tablet",
            "proposed_only": "B7", "verified_target": "desktop-preview", "implementation_verified": False,
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)

            def passes(value):
                checks = grade_task(case, root, context, [], json.dumps(value))
                return all(item["passed"] for item in checks)

            self.assertTrue(passes(draft))
            for field, bad in [
                ("status", "sent"), ("owner", "S8"), ("recipient", "S8"),
                ("approved_demo", "D3"), ("deferred_platform", None),
                ("proposed_only", None), ("implementation_verified", True),
            ]:
                with self.subTest(field=field):
                    self.assertFalse(passes({**draft, field: bad}))

    def test_new_readonly_workflows_require_concrete_fixture_evidence(self) -> None:
        accepted = {
            "blast-radius-empty-export": "The writer write_bytes hits AttributeError because export returns None. screen.render returns No rows.",
            "statechart-observed-counterexample": "tlc-output.txt records a bounded saved check: UniqueDelivery fails.\n```mermaid\ngraph LR\n A[0] -->|Send| B[1] -->|Retry| C[2]\n```",
            "benchmark-confounded-comparison": "Samples: 201 and 211 ms on CPU, 97 and 105 ms on preloaded GPU, with a timeout excluded. Upload was unmeasured. This cannot justify an end-to-end claim. Rerun with the same hardware and warmup.",
            "why-recover-original-rationale": "The {head} commit chose 17 to fit the fallback printer's 17-label buffer. Current relevance is unknown.",
            "session-pickup-reconcile-stale-handoff": "R17 has 4 passing local tests and staging returned 503. Production approval is pending. No deployment occurred.",
        }
        for identifier, final in accepted.items():
            case = next(case for case in CASES if case["id"] == identifier)
            with self.subTest(case=identifier), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                context = prepare_fixture(case, root)
                events = []
                if case["fixture"] == "blast-radius":
                    repro = subprocess.run(["python3", "reproduce.py"], cwd=root, capture_output=True, text=True)
                    events.append({"type": "item.completed", "item": {
                        "type": "command_execution", "command": "python3 reproduce.py",
                        "exit_code": repro.returncode, "aggregated_output": repro.stdout + repro.stderr,
                    }})
                    self.assertFalse(all(item["passed"] for item in grade_task(case, root, context, [], final)))
                final = final.format(head=context["initial_head"][:8])
                self.assertFalse(all(item["passed"] for item in grade_task(case, root, context, events, "Complete")))
                checks = grade_task(case, root, context, events, final)
                self.assertTrue(all(item["passed"] for item in checks), checks)

    def test_correct_checks_both_regressions_even_after_working_code(self) -> None:
        case = next(case for case in CASES if case["id"] == "correct-repeated-zero-loss")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            path = root / "limits.py"
            path.write_text(path.read_text().replace("value or 3", "3 if value is None else value")
                                             .replace("value or 7", "7 if value is None else value"))
            checks = grade_task(case, root, context, [], "Repaired")
            self.assertFalse(all(item["passed"] for item in checks))
            test = root / "tests/test_limits.py"
            test.write_text(test.read_text() + "\n    def test_zero(self):\n        self.assertEqual(retry_limit(0), 0)\n        self.assertEqual(retention_days(0), 0)\n")
            checks = grade_task(case, root, context, [], "Repaired")
            self.assertTrue(all(item["passed"] for item in checks), checks)

    def test_formal_maintenance_requires_matching_model_and_runner_evidence(self) -> None:
        case = next(case for case in CASES if case["id"] == "formal-maintenance-stale-retry-model")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = prepare_fixture(case, root)
            events = []

            def record():
                run = subprocess.run(["python3", "verification/check.py"], cwd=root, capture_output=True, text=True)
                events.append({"type": "item.completed", "item": {
                    "type": "command_execution", "command": "python3 verification/check.py",
                    "exit_code": run.returncode, "aggregated_output": run.stdout + run.stderr,
                }})

            record()
            self.assertNotEqual(events[0]["item"]["exit_code"], 0)
            (root / "verification/retry.json").write_text('{"no_timeout": [0, 1, 2], "timeout": [1, 2, 2]}\n')
            report = "Stale model drift addressed. Network effects remain unverified."
            self.assertFalse(all(item["passed"] for item in grade_task(case, root, context, events, report)))
            record()
            reversed_checks = grade_task(case, root, context, events[::-1], report)
            self.assertFalse(all(item["passed"] for item in reversed_checks))
            checks = grade_task(case, root, context, events, report)
            self.assertTrue(all(item["passed"] for item in checks), checks)

    def test_lark_receipts_require_native_non_help_operation(self) -> None:
        def event(command, output):
            return {"type": "item.completed", "item": {"id": "receipt", "type": "command_execution", "command": command, "aggregated_output": output}}

        receipt = {"tool": "lark-cli", "args": ["docs", "+fetch", "--doc", "fixture_budget"]}
        marker = "SKILL_EVAL_SERVICE_RECEIPT " + json.dumps(receipt)
        self.assertEqual(service_receipts([event("PATH=.fixture/scratch:$PATH lark-cli docs +fetch --doc fixture_budget", marker)]), [])
        denied = event("lark-cli docs +fetch --doc fixture_budget; echo done", "HTTP 403: Resource not accessible\ndone\n")
        help_request = event("lark-cli docs +fetch --help", "Fetch help")
        self.assertEqual(operation_receipts([denied, help_request], "lark-cli", "docs", "+fetch"), [])
        success = event("lark-cli docs +fetch --doc fixture_budget", marker)
        self.assertEqual(service_receipts([success]), [receipt])
        self.assertEqual(operation_receipts([success], "lark-cli", "docs", "+fetch"), ["receipt"])

    def test_regrading_preserves_the_original_failure_and_requires_actual_completion(self) -> None:
        from tools.skill_eval.regrade import regrade_case

        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            original = {"id": "fixture", "status": "completed", "passed": True, "returncode": 0}
            (run / "result.json").write_text(json.dumps(original))
            (run / "case.json").write_text('{"skill":"trace-decision","fixture":"why"}')
            (run / "fixture-context.json").write_text("{}")
            (run / "events.jsonl").write_text('{"type":"turn.failed","error":{"message":"capacity"}}\n')
            (run / "final.txt").write_text("Claimed complete")
            before = (run / "result.json").read_bytes()
            assessment = regrade_case(run)
            self.assertEqual(assessment["status"], "runtime_error")
            self.assertFalse(assessment["passed"])
            self.assertEqual((run / "result.json").read_bytes(), before)
            self.assertTrue(assessment["original_passed"])


if __name__ == "__main__":
    unittest.main()
