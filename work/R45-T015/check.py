#!/usr/bin/env python3
"""Run the focused HowManyTimesRotated regression and Checkstyle checks."""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parent
ROOT = TASK_DIR.parents[1]


def fail(message):
    raise SystemExit("CHECK FAILED: " + message)


def run(command, env, output_path, cwd=ROOT):
    result = subprocess.run(command, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output_path.write_text(result.stdout, encoding="utf-8")
    return result


def main():
    mvn = shutil.which("mvn")
    if mvn is None:
        fail("Maven not found on PATH")

    run_id = time.strftime("run_%Y%m%dT%H%M%S") + f"_{os.getpid()}"
    run_dir = TASK_DIR / run_id
    run_dir.mkdir()  # Preserve all prior runs; a collision fails instead of overwriting evidence.
    env = dict(os.environ)
    env["R45_EVIDENCE_DIR"] = str(run_dir)

    version_lines = ["python: " + platform.python_version(), "platform: " + platform.platform()]
    for name, command in (("java", ["java", "-version"]), ("maven", [mvn, "-version"])):
        result = subprocess.run(command, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        version_lines.append(name + ":\n" + result.stdout.strip())
        if result.returncode:
            fail(name + " version command failed")
    (run_dir / "tool_versions.txt").write_text("\n\n".join(version_lines) + "\n", encoding="utf-8")

    test_command = [mvn, "-B", "test", "-Dtest=HowManyTimesRotatedTest", "-Dsurefire.failIfNoSpecifiedTests=false"]
    (run_dir / "test_command.txt").write_text(" ".join(test_command) + "\n", encoding="utf-8")
    test_result = run(test_command, env, run_dir / "maven_test_output.txt")
    test_counts = re.findall(
        r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+),.*-- in "
        r"com\.thealgorithms\.searches\.HowManyTimesRotatedTest",
        test_result.stdout,
    )
    tests = sum(int(row[0]) for row in test_counts)
    failures = sum(int(row[1]) + int(row[2]) for row in test_counts)
    skipped = sum(int(row[3]) for row in test_counts)
    if test_result.returncode or tests <= 0 or failures:
        fail(f"focused Maven test failed: exit={test_result.returncode}, tests={tests}, failures={failures}")

    checkstyle_command = [
        mvn,
        "-B",
        "-Dcheckstyle.includes=src/test/java/com/thealgorithms/searches/HowManyTimesRotatedTest.java",
        "checkstyle:check",
    ]
    (run_dir / "checkstyle_command.txt").write_text(" ".join(checkstyle_command) + "\n", encoding="utf-8")
    style_result = run(checkstyle_command, env, run_dir / "checkstyle_output.txt")
    if style_result.returncode:
        fail("focused Checkstyle validation failed; see checkstyle_output.txt")

    evidence_path = run_dir / "repeatability.tsv"
    if not evidence_path.exists():
        fail("JUnit did not write repeatability.tsv")
    evidence = evidence_path.read_text(encoding="utf-8").splitlines()
    expected_header = (
        "input\texpected\tactual_first\tactual_fresh\tintervening_input\tintervening_expected"
        "\tintervening_actual\tactual_after_intervening\tstatus"
    )
    expected_row = "[]\t0\t0\t0\t[15,17,2,3,5]\t2\t2\t0\tPASS"
    if evidence != [expected_header, expected_row]:
        fail("repeatability evidence does not match literal fixture expectations")

    summary = {
        "task": "R45-T015",
        "run_id": run_id,
        "test_command": " ".join(test_command),
        "test_count": tests,
        "failures_and_errors": failures,
        "skipped": skipped,
        "checkstyle_command": " ".join(checkstyle_command),
        "checkstyle": "PASS",
        "fixture": {"smallest_input": [], "expected": 0, "ordinary_input": [15, 17, 2, 3, 5], "expected_ordinary": 2},
        "repeatability_evidence": "PASS",
        "result": "PASS",
    }
    (run_dir / "results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
