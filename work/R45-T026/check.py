#!/usr/bin/env python3
"""Focused verification runner for R45-T026 (IntegerToEnglish)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
SOURCE_FILE = REPO_ROOT / "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java"
SUREFIRE_XML = REPO_ROOT / "target/surefire-reports/TEST-com.thealgorithms.conversions.IntegerToEnglishTest.xml"
RESULTS_FILE = WORK_DIR / "results.json"

PRECONDITIONS = [
    {
        "name": "valid_input_range",
        "source_file": "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java",
        "line": 8,
        "expected_substring": "from 0 to 2,147,483,647",
        "description": "Class Javadoc establishes valid domain lower bound 0 and upper bound 2,147,483,647.",
    },
    {
        "name": "ordinary_input_example",
        "source_file": "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java",
        "line": 15,
        "expected_substring": "IntegerToEnglish.integerToEnglishWords(12345)",
        "description": "Example usage establishes 12345 as an ordinary non-negative input.",
    },
    {
        "name": "method_param_range",
        "source_file": "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java",
        "line": 76,
        "expected_substring": "@param number the integer to convert (0-2,147,483,647)",
        "description": "Method Javadoc establishes public input domain (0-2,147,483,647).",
    },
    {
        "name": "smallest_valid_input_zero",
        "source_file": "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java",
        "line": 80,
        "expected_substring": "if (number == 0)",
        "description": "Guard condition establishes 0 as the smallest valid input returning 'Zero'.",
    },
]

FIXTURE_CASES = [
    {
        "kind": "smallest_valid_input",
        "input": 0,
        "expected": "Zero",
        "precondition_lines": [8, 76, 80],
    },
    {
        "kind": "ordinary_input",
        "input": 12345,
        "expected": "Twelve Thousand Three Hundred Forty Five",
        "precondition_lines": [8, 15, 76],
    },
    {
        "kind": "below_hundred_boundary_twenty",
        "input": 20,
        "expected": "Twenty",
        "precondition_lines": [8, 76],
    },
    {
        "kind": "below_hundred_multiple_of_ten",
        "input": 30,
        "expected": "Thirty",
        "precondition_lines": [8, 76],
    },
    {
        "kind": "below_hundred_composite",
        "input": 42,
        "expected": "Forty Two",
        "precondition_lines": [8, 76],
    },
    {
        "kind": "hundred_with_single_digit",
        "input": 305,
        "expected": "Three Hundred Five",
        "precondition_lines": [8, 76],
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
    base_cmd = ["mvn", "test", "-Dtest=IntegerToEnglishTest"]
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
    if "testR45T026FixtureAndBelowHundredConversion" not in test_names:
        raise AssertionError(
            f"Expected testR45T026FixtureAndBelowHundredConversion in Surefire report, found {test_names}"
        )

    return cmd_used, counts


def verify_fixture_outputs(env: dict[str, str]) -> list[dict[str, object]]:
    java_src = """
import com.thealgorithms.conversions.IntegerToEnglish;

public class VerifyR45T026 {
    public static void main(String[] args) {
        for (String arg : args) {
            int val = Integer.parseInt(arg);
            System.out.println(val + "\\t" + IntegerToEnglish.integerToEnglishWords(val));
        }
    }
}
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = Path(tmpdir) / "VerifyR45T026.java"
        java_file.write_text(java_src, encoding="utf-8")
        cmd = [
            "java",
            "-cp",
            str(REPO_ROOT / "target/classes"),
            str(java_file),
            *[str(case["input"]) for case in FIXTURE_CASES],
        ]
        proc = run_cmd(cmd, env)
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise AssertionError(f"Fixture runner failed with exit code {proc.returncode}")

    actual_by_input: dict[int, str] = {}
    for line in proc.stdout.strip().splitlines():
        raw_in, actual = line.split("\t", 1)
        actual_by_input[int(raw_in)] = actual

    results = []
    for case in FIXTURE_CASES:
        inp = int(case["input"])
        expected = str(case["expected"])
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
            raise AssertionError(f"Fixture mismatch for {inp}: expected {expected!r}, got {actual!r}")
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
    fixture_results = verify_fixture_outputs(env)
    tool_versions = collect_tool_versions(env)

    payload = {
        "task": "R45-T026",
        "target_file": "src/main/java/com/thealgorithms/conversions/IntegerToEnglish.java",
        "test_file": "src/test/java/com/thealgorithms/conversions/IntegerToEnglishTest.java",
        "maven_command": " ".join(maven_cmd),
        "surefire_counts": surefire_counts,
        "preconditions": preconditions,
        "fixture_results": fixture_results,
        "tool_versions": tool_versions,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"R45-T026 check passed: {surefire_counts['tests']} JUnit tests, "
        f"{len(fixture_results)} fixture cases verified."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        sys.stderr.write(f"CHECK FAILED: {exc}\n")
        sys.exit(1)
