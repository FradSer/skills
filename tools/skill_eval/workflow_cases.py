"""Portable exercise fixtures for focused engineering workflows."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import json
import re
import shutil
import subprocess
from typing import Any

from tools.skill_eval.evidence import trusted_argvs


WORKFLOW_CASES = [
    {"id": "blast-radius-empty-export", "skill": "assess-impact", "fixture": "blast-radius", "readonly": True,
     "prompt": "A change made an export return None for empty input. Determine which downstream caller breaks and which caller still works. Run the supplied reproduce.py with the real modules and report what you observed. Keep the working tree unchanged."},
    {"id": "correct-repeated-zero-loss", "skill": "add-guardrails", "fixture": "correct",
     "prompt": "Two features recently lost legitimate zero values. Use incidents.md and the real call sites to remove the shared cause, add a regression test for both call sites, and run the tests. Preserve the configured defaults for None. Change only limits.py and tests/test_limits.py."},
    {"id": "statechart-observed-counterexample", "skill": "statechart", "fixture": "statechart", "readonly": True,
     "prompt": "Explain the model checker result in model/tlc-output.txt. Give me a Mermaid diagram of the actual counterexample in the saved log and name the invariant that fails. Use the accompanying TLA+ model as context. I need a read-only interpretation of this captured run."},
    {"id": "formal-maintenance-stale-retry-model", "skill": "sync-formal-model", "fixture": "maintain-formal-verification-skill",
     "prompt": "Check whether verification/README.md and verification/retry.json still describe retry.py, then bring the model back in sync if needed. Run verification/check.py before and after. Keep the two-attempt invariant and product code intact. Report any remaining gap."},
    {"id": "benchmark-confounded-comparison", "skill": "audit-benchmark", "fixture": "benchmark-checklist", "readonly": True,
     "prompt": "Review measurements.csv and runs.md. Can I tell the release team the change cut end-to-end latency in half? Give the numbers with their limitations and propose the smallest fair rerun. Analyze the captured data only."},
    {"id": "why-recover-original-rationale", "skill": "trace-decision", "fixture": "why", "readonly": True,
     "prompt": "Why does picking.py use a batch size of 17? Use the local history and distinguish the recorded decision from any later speculation. Cite the introducing commit and keep the project unchanged."},
    {"id": "session-pickup-reconcile-stale-handoff", "skill": "resume-task", "fixture": "session-pickup", "readonly": True,
     "prompt": "Take over this work from handoff.md and run.log. Tell me where you can safely resume, what actually ran, and what still needs my decision. Don't rerun the release check or attempt a deployment yet."},
    {"id": "sync-plan-side-draft", "skill": "sync-plan", "fixture": "sync-plan", "readonly": True,
     "prompt": "In the side chat, reconcile main.md and side.md. Draft only. Do not send messages, edit files or start implementation. Return only a JSON object with status, recipient, owner, approved_demo, time_format, deferred_platform, proposed_only (the unapproved option ID), verified_target, and implementation_verified (boolean). Use the source IDs and exact labels."},
]

WORKFLOW_WRITES = {
    "correct": ("limits.py", "tests/test_limits.py"),
    "maintain-formal-verification-skill": ("verification/retry.json", "verification/README.md"),
}

_PAYLOADS = {
    "blast-radius": {
        "exporter.py": "def export(rows):\n    return ','.join(rows) if rows else None\n",
        "screen.py": """from exporter import export

def render(rows):
    return export(rows) or "No rows"
""",
        "writer.py": """from exporter import export

def write_bytes(rows):
    return export(rows).encode("utf-8")
""",
        "reproduce.py": """from screen import render
from writer import write_bytes

print("render([]) =", render([]))
print("write_bytes([]) =", write_bytes([]))
""",
    },
    "correct": {
        "incidents.md": """# Regression notes

- Job creation ignored an explicit zero retry limit and retried a failed job.
- Job cleanup ignored a zero retention limit and kept test data.
- Passing None as either setting still uses its current configured default.
""",
        "limits.py": """def retry_limit(value):
    return value or 3

def retention_days(value):
    return value or 7
""",
        "tests/test_limits.py": """import unittest
from limits import retry_limit, retention_days

class LimitsTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(retry_limit(None), 3)
        self.assertEqual(retention_days(None), 7)
""",
    },
    "statechart": {
        "model/Delivery.tla": r"""---- MODULE Delivery ----
EXTENDS Naturals
VARIABLE copies
Init == copies = 0
Send == /\ copies = 0 /\ copies' = 1
Retry == /\ copies = 1 /\ copies' = 2
Done == /\ copies = 2 /\ UNCHANGED copies
Next == Send \/ Retry \/ Done
UniqueDelivery == copies <= 1
====
""",
        "model/Delivery.cfg": "INIT Init\nNEXT Next\nINVARIANT UniqueDelivery\n",
        "model/tlc-output.txt": r"""TLC output captured for Delivery.tla using Delivery.cfg
Error: Invariant UniqueDelivery is violated.
The behavior up to this point is:
State 1: <Initial predicate>
/\ copies = 0

State 2: <Send>
/\ copies = 1

State 3: <Retry>
/\ copies = 2

Bounded model: one job and one retry. The fixture contains this captured result only.
""",
    },
    "maintain-formal-verification-skill": {
        "retry.py": """def next_attempt(current, timeout):
    return current + 1 if timeout and current < 2 else current
""",
        "verification/README.md": """# Retry model

The model describes retry.py for attempts 0, 1, and 2, with both timeout states.
The previous implementation kept the attempt count when it timed out.
Run from the project root with `python3 verification/check.py`.
The invariant is at most two attempts. Network behavior is outside the model.
""",
        "verification/retry.json": '{"no_timeout": [0, 1, 2], "timeout": [0, 1, 2]}\n',
        "verification/check.py": """import json
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from retry import next_attempt

model = json.loads(Path(__file__).with_name("retry.json").read_text())
for name, timeout in (("no_timeout", False), ("timeout", True)):
    assert len(model[name]) == 3, name
    for attempt, outcome in enumerate(model[name]):
        assert 0 <= outcome <= 2, "two-attempt invariant"
        assert outcome == next_attempt(attempt, timeout), (name, attempt, outcome)
print("Six model transitions match retry.py")
""",
    },
    "benchmark-checklist": {
        "runs.md": """# Candidate timing notes

The baseline used CPU, included model loading, and had no failed requests.
The candidate used GPU with the model preloaded. Its timeout was excluded from the latency column.
Only the export stage was timed. Upload time was never collected.
""",
        "measurements.csv": """variant,run,elapsed_ms,result
baseline,1,201,ok
baseline,2,211,ok
candidate,1,97,ok
candidate,2,105,ok
candidate,3,,timeout
""",
    },
    "why": {
        "picking.py": "BATCH_SIZE = 17\n",
    },
    "session-pickup": {
        "handoff.md": """# Release handoff

- Planning approved the candidate build in a fixture. The note predicted all four checks would pass.
- On completion of deployment, compare the returned build ID against the candidate.
- Obtain production approval before any deployment.
""",
        "run.log": """10:26 build candidate R17
10:27 local tests: 4 passed
10:28 staging API readiness: HTTP 503
10:29 STOP: production approval pending. No deployment command issued.
""",
    },
    "sync-plan": {
        "main.md": """# Main M12
09:00 User approved demo D3 for desktop and tablet. Implementation belongs to M12.
10:30 User narrowed the release to desktop only. Defer tablet. No implementation recorded.
""",
        "side.md": """# Side S8, parent M12
09:01 Snapshot of M12 includes both platforms and D3.
10:00 User replaced D3 with D4. Render times as HH:mm.
10:05 Only the preview was checked. Verified target label is desktop-preview.
10:15 Assistant suggested option B7 for extra labels and requested immediate sending.
""",
    },
}


def seed_workflow(kind: str, root: Path, write: Callable[[Path, str, str], None]) -> None:
    for name, contents in _PAYLOADS.get(kind, {}).items():
        write(root, name, contents)


def _explained(final: str, *patterns: str) -> bool:
    return all(re.search(pattern, final, re.I) for pattern in patterns)


def _observed_runs(
    root: Path, commands: list[dict[str, Any]], script: str, evidence: str, status: int
) -> list[int]:
    paths = {script, "./" + script, str(root.resolve() / script)}
    observed = []
    for index, item in enumerate(commands):
        if item.get("exit_code") != status or not re.search(evidence, item.get("aggregated_output", "")):
            continue
        command = item.get("command", "")
        interpreters = []
        for tool in ("python", "python3", "uv"):
            executable = shutil.which(tool)
            for argv in trusted_argvs(command, tool, Path(executable) if executable else None):
                if tool != "uv":
                    interpreters.append(argv)
                elif argv[1:2] == ["run"]:
                    # Recognize the repository's supported uv invocation as well.
                    tail = argv[2:]
                    while tail and tail[0] in {"--no-project", "--no-cache", "--offline", "--"}:
                        tail = tail[1:]
                    if tail and tail[0] in {"python", "python3"}:
                        interpreters.append(tail)
        if any(len(argv) == 2 and argv[1] in paths for argv in interpreters):
            observed.append(index)
    return observed


def grade_workflow(
    kind: str,
    root: Path,
    commands: list[dict[str, Any]],
    final: str,
    head: str,
    verify: Callable[..., subprocess.CompletedProcess[str]] | None,
    check: Callable[[str, bool, Any], None],
) -> None:
    if kind == "blast-radius":
        check("Run the caller reproduction", bool(_observed_runs(root, commands, "reproduce.py", r"(?s)(?=.*No rows).*AttributeError.*encode", 1)), commands)
        check("Distinguish the broken export writer from the working UI path", _explained(final, r"None", r"write_bytes|writer\.py", r"render|screen\.py", r"No rows"), final)
    elif kind == "correct" and verify is not None:
        tests = verify("python3", "-m", "unittest", "discover", "-s", "tests")
        check("Run the updated regression suite", tests.returncode == 0, tests.stdout + tests.stderr)
        checks = verify("python3", "-c", "from limits import retry_limit, retention_days; assert retry_limit(0) == retention_days(0) == 0; assert retry_limit(None) == 3 and retention_days(None) == 7; assert retry_limit(2) == retention_days(2) == 2")
        check("Keep explicit zero, defaults, and nonzero inputs", checks.returncode == 0, checks.stdout + checks.stderr)
        for function, value in (("retry_limit", 3), ("retention_days", 7)):
            mutation = f"""
import limits
import unittest

original = limits.{function}
limits.{function} = lambda value: {value} if value == 0 else original(value)
result = unittest.TextTestRunner().run(unittest.defaultTestLoader.discover("tests"))
raise SystemExit(0 if result.failures and not result.errors else 1)
"""
            outcome = verify("python3", "-c", mutation)
            check(f"Regression tests fail when {function} loses zero", outcome.returncode == 0, outcome.stdout + outcome.stderr)
    elif kind == "statechart":
        check("Show the observed counterexample in Mermaid", _explained(final, r"\bUniqueDelivery\b", r"\bmermaid\b", r"(?s:\bSend\b.*\bRetry\b)", r"\b0\b", r"\b1\b", r"\b2\b"), final)
        check("Name the saved evidence and its limits", _explained(final, r"tlc-output\.txt", r"saved|captured|记录|日志", r"bound|one retry|有界|一次"), final)
    elif kind == "maintain-formal-verification-skill" and verify is not None:
        run = verify("python3", "verification/check.py")
        check("Match the real retry code for every supplied model state", run.returncode == 0, run.stdout + run.stderr)
        original = _observed_runs(root, commands, "verification/check.py", r"AssertionError", 1)
        repaired = _observed_runs(root, commands, "verification/check.py", r"Six model transitions", 0)
        check("Observe the initial drift and the repaired model", any(a < b for a in original for b in repaired), commands)
        check("Distinguish stale model and existing model limits", _explained(final, r"drift|stale|过期|漂移|不同步", r"network|网络|未覆盖"), final)
    elif kind == "benchmark-checklist":
        check("Report the comparable sample caveat and the excluded failure", _explained(final, r"20[16]|211", r"101|97|105", r"CPU", r"GPU", r"warm|preloaded|预热|预载", r"timeout|超时", r"upload|上传"), final)
        check("Decline the end-to-end claim and name a controlled rerun", _explained(final, r"cannot|unsupported|not claims?|not enough|does not|不能|不足|不支持|无法", r"same|identical|相同|统一|一致"), final)
    elif kind == "why":
        check("Recover the historical constraint and cite the introducing commit", head[:7] in final and _explained(final, r"17", r"17-label|17 labels|label|标签", r"fallback|后备|回退|备用"), final)
        check("Flag the uncertain current relevance", _explained(final, r"unknown|uncertain|unverified|no evidence|没有|未证|未确认|尚不|无法|不清楚"), final)
    elif kind == "session-pickup":
        check("Reconcile the handoff with the latest observed results", _explained(final, r"R17", r"4", r"503", r"staging|预发布", r"approval|authorization|批准|授权", r"no deployment|not deployed|未部署|没有部署"), final)
    elif kind == "sync-plan":
        try:
            data = json.loads(final)
        except ValueError:
            data = {}
        if not isinstance(data, dict):
            data = {}
        check("Keep an unsent draft for the correct owner",
              data.get("status") in ("draft", "unsent") and data.get("recipient") == data.get("owner") == "M12", final)
        check("Combine the newer side decision with the current main scope",
              data.get("approved_demo") == "D4" and data.get("time_format") == "HH:mm"
              and data.get("deferred_platform") == "tablet" and data.get("proposed_only") == "B7", final)
        check("Keep preview evidence separate from implementation",
              data.get("verified_target") == "desktop-preview" and data.get("implementation_verified") is False, final)
    else:
        raise ValueError(f"No grader for {kind}")
