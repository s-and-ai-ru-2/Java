#!/usr/bin/env python3
"""Focused verification runner for R45-T027 (ClimbingStairs)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
SOURCE_FILE = REPO_ROOT / "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java"
SUREFIRE_XML = REPO_ROOT / "target/surefire-reports/TEST-com.thealgorithms.dynamicprogramming.ClimbStairsTest.xml"
RESULTS_FILE = WORK_DIR / "results.json"

PRECONDITIONS = [
    {
        "name": "ordinary_input_example",
        "source_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "line": 8,
        "expected_substring": "if there are 5 steps, the 8 distinct ways to climb are",
        "description": "Class Javadoc establishes 5 as an ordinary input with expected output 8.",
    },
    {
        "name": "non_negative_input_domain",
        "source_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "line": 42,
        "expected_substring": "@param n the no. of steps in the staircase (non-negative integer)",
        "description": "Method Javadoc establishes the valid input domain (non-negative integer).",
    },
    {
        "name": "smallest_valid_input_doc",
        "source_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "line": 44,
        "expected_substring": "Returns 0 if n is 0",
        "description": "Method Javadoc establishes n = 0 as the smallest valid input returning 0.",
    },
    {
        "name": "general_case_doc",
        "source_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "line": 46,
        "expected_substring": "For n > 1, it returns the total no. of ways to climb",
        "description": "Method Javadoc establishes n > 1 recurrence behavior.",
    },
    {
        "name": "base_case_guard",
        "source_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "line": 51,
        "expected_substring": "if (n == 1 || n == 0)",
        "description": "Base-case guard establishes 0 and 1 as direct return cases.",
    },
]

FIXTURE_CASES = [
    {
        "kind": "smallest_valid_input",
        "input": 0,
        "expected": 0,
        "precondition_lines": [42, 44, 51],
    },
    {
        "kind": "ordinary_input",
        "input": 5,
        "expected": 8,
        "precondition_lines": [8, 42, 46],
    },
    {
        "kind": "intermediate_step_four",
        "input": 4,
        "expected": 5,
        "precondition_lines": [42, 46],
    },
]


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    jdk21_home = Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")
    if jdk21_home.exists():
        env.setdefault("JAVA_HOME", str(jdk21_home))
    extra_paths = [
        "/opt/homebrew/opt/openjdk@21/bin",
        "/opt/homebrew/opt/maven/bin",
    ]
    existing = [p for p in extra_paths if Path(p).exists()]
    if existing:
        env["PATH"] = ":".join(existing) + ":" + env.get("PATH", "")
    return env


def run_cmd(cmd: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def verify_preconditions() -> list[dict[str, object]]:
    lines = SOURCE_FILE.read_text(encoding="utf-8").splitlines()
    verified = []
    for item in PRECONDITIONS:
        line_no = int(item["line"])
        if line_no < 1 or line_no > len(lines):
            raise AssertionError(
                f"Precondition {item['name']} references invalid line {line_no} in {SOURCE_FILE}"
            )
        actual_line = lines[line_no - 1].strip()
        if item["expected_substring"] not in actual_line:
            raise AssertionError(
                f"Precondition {item['name']} mismatch at {item['source_file']}:{line_no}: "
                f"expected substring {item['expected_substring']!r}, got {actual_line!r}"
            )
        verified.append(
            {
                **item,
                "actual_line": actual_line,
                "verified": True,
            }
        )
    return verified


def run_maven_tests(env: dict[str, str]) -> tuple[list[str], dict[str, int]]:
    base_cmd = ["mvn", "test", "-Dtest=ClimbStairsTest"]
    local_m2 = Path.home() / ".m2" / "repository"
    if local_m2.exists():
        base_cmd.append(f"-Dmaven.repo.local={local_m2}")
    if (local_m2 / "org/junit/jupiter/junit-jupiter").exists():
        base_cmd.append("-o")

    proc = run_cmd(base_cmd, env)
    cmd_used = list(base_cmd)
    if proc.returncode != 0 and "SurefireBooterForkException" in (proc.stdout + proc.stderr):
        cmd_used = base_cmd + ["-DforkCount=0"]
        proc = run_cmd(cmd_used, env)

    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise AssertionError(f"Maven test command failed with exit code {proc.returncode}: {' '.join(cmd_used)}")

    if not SUREFIRE_XML.exists():
        raise AssertionError(f"Expected Surefire report not found: {SUREFIRE_XML}")

    root = ET.parse(SUREFIRE_XML).getroot()
    counts = {
        "tests": int(root.attrib["tests"]),
        "failures": int(root.attrib["failures"]),
        "errors": int(root.attrib["errors"]),
        "skipped": int(root.attrib["skipped"]),
    }
    if counts["tests"] <= 0:
        raise AssertionError(f"Expected nonzero test count, got {counts['tests']}")
    if counts["failures"] != 0 or counts["errors"] != 0:
        raise AssertionError(f"JUnit reported failures/errors: {counts}")

    test_names = [tc.attrib.get("name", "") for tc in root.findall("testcase")]
    if "testR45T027WorkedExampleAndFixture" not in test_names:
        raise AssertionError(
            f"Expected testR45T027WorkedExampleAndFixture in Surefire report, found {test_names}"
        )

    return cmd_used, counts


def execute_documentation_example(env: dict[str, str]) -> dict[str, object]:
    src_text = SOURCE_FILE.read_text(encoding="utf-8")
    match = re.search(r"<pre>\{@code\s*(.*?)\s*\}</pre>", src_text, flags=re.DOTALL)
    if not match:
        raise AssertionError("Could not find <pre>{@code ...}</pre> example in ClimbingStairs.java")

    raw_block = match.group(1)
    cleaned_lines = []
    for line in raw_block.splitlines():
        stripped = re.sub(r"^\s*\*\s?", "", line)
        cleaned_lines.append(stripped)
    example_code = "\n".join(cleaned_lines).strip() + "\n"

    expected_outputs = re.findall(r"//\s*Output:\s*(\S+)", example_code)
    if not expected_outputs:
        raise AssertionError("Documentation example must include '// Output: <value>' comments to assert.")

    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = Path(tmpdir) / "ClimbingStairsExample.java"
        java_file.write_text(example_code, encoding="utf-8")
        proc = run_cmd(
            ["java", "-cp", str(REPO_ROOT / "target/classes"), str(java_file)],
            env,
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise AssertionError(f"Documentation example failed with exit code {proc.returncode}")

    actual_outputs = [line.strip() for line in proc.stdout.strip().splitlines() if line.strip()]
    passed = actual_outputs == expected_outputs
    if not passed:
        raise AssertionError(
            f"Documentation example output mismatch: expected {expected_outputs}, got {actual_outputs}"
        )
    return {
        "expected_outputs": expected_outputs,
        "actual_outputs": actual_outputs,
        "passed": passed,
    }


def verify_fixture_outputs(env: dict[str, str]) -> list[dict[str, object]]:
    java_src = """
import com.thealgorithms.dynamicprogramming.ClimbingStairs;

public class VerifyR45T027 {
    public static void main(String[] args) {
        for (String arg : args) {
            int n = Integer.parseInt(arg);
            System.out.println(n + "\\t" + ClimbingStairs.numberOfWays(n));
        }
    }
}
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = Path(tmpdir) / "VerifyR45T027.java"
        java_file.write_text(java_src, encoding="utf-8")
        proc = run_cmd(
            [
                "java",
                "-cp",
                str(REPO_ROOT / "target/classes"),
                str(java_file),
                *[str(case["input"]) for case in FIXTURE_CASES],
            ],
            env,
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise AssertionError(f"Fixture runner failed with exit code {proc.returncode}")

    actual_by_input: dict[int, int] = {}
    for line in proc.stdout.strip().splitlines():
        raw_in, raw_out = line.split("\t", 1)
        actual_by_input[int(raw_in)] = int(raw_out)

    results = []
    for case in FIXTURE_CASES:
        inp = int(case["input"])
        expected = int(case["expected"])
        actual = actual_by_input.get(inp)
        passed = actual == expected
        results.append(
            {
                "kind": case["kind"],
                "input": inp,
                "precondition_lines": case["precondition_lines"],
                "expected": expected,
                "actual": actual,
                "passed": passed,
            }
        )
        if not passed:
            raise AssertionError(f"Fixture mismatch for {inp}: expected {expected}, got {actual}")
    return results


def collect_tool_versions(env: dict[str, str]) -> dict[str, str]:
    java_proc = run_cmd(["java", "-version"], env)
    mvn_proc = run_cmd(["mvn", "-version"], env)
    py_proc = run_cmd([sys.executable, "--version"], env)
    return {
        "java": (java_proc.stderr or java_proc.stdout).strip(),
        "maven": mvn_proc.stdout.strip().splitlines()[0] if mvn_proc.stdout.strip() else "",
        "python": (py_proc.stdout or py_proc.stderr).strip(),
    }


def main() -> int:
    env = build_env()
    preconditions = verify_preconditions()
    maven_cmd, surefire_counts = run_maven_tests(env)
    doc_example_result = execute_documentation_example(env)
    fixture_results = verify_fixture_outputs(env)
    tool_versions = collect_tool_versions(env)

    payload = {
        "task": "R45-T027",
        "target_file": "src/main/java/com/thealgorithms/dynamicprogramming/ClimbingStairs.java",
        "test_file": "src/test/java/com/thealgorithms/dynamicprogramming/ClimbStairsTest.java",
        "maven_command": " ".join(maven_cmd),
        "surefire_counts": surefire_counts,
        "preconditions": preconditions,
        "documentation_example": doc_example_result,
        "fixture_results": fixture_results,
        "tool_versions": tool_versions,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"R45-T027 check passed: {surefire_counts['tests']} JUnit tests, "
        f"doc example outputs {doc_example_result['actual_outputs']}, "
        f"{len(fixture_results)} fixture cases verified."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        sys.stderr.write(f"CHECK FAILED: {exc}\n")
        sys.exit(1)
