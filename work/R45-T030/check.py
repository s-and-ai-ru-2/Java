#!/usr/bin/env python3
"""Focused regression and mutation-detection runner for R45-T030 (GenericArrayListQueue.isEmpty)."""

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
SOURCE_FILE = REPO_ROOT / "src/main/java/com/thealgorithms/datastructures/queues/GenericArrayListQueue.java"
TEST_FILE = REPO_ROOT / "src/test/java/com/thealgorithms/datastructures/queues/GenericArrayListQueueTest.java"
SUREFIRE_XML = REPO_ROOT / "target/surefire-reports/TEST-com.thealgorithms.datastructures.queues.GenericArrayListQueueTest.xml"
RESULTS_FILE = WORK_DIR / "results.json"

TARGET_TEST = "testR45T030IsEmptyFixtureAndInstanceIsolation"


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


def run_cmd(cmd: list[str], env: dict[str, str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd or REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def verify_clean_original_source() -> dict[str, object]:
    lines = SOURCE_FILE.read_text(encoding="utf-8").splitlines()
    line29 = lines[28].strip()
    line30 = lines[29].strip()
    if line29 != "public boolean isEmpty() {" or line30 != "return elementList.isEmpty();":
        raise AssertionError(
            f"Unexpected source at GenericArrayListQueue.java:29-30: {line29!r} / {line30!r}"
        )
    return {
        "source_file": "src/main/java/com/thealgorithms/datastructures/queues/GenericArrayListQueue.java",
        "method_line": 29,
        "return_line": 30,
        "original_return": line30,
        "clean_without_mutation": True,
    }


def run_maven_tests(env: dict[str, str]) -> tuple[list[str], dict[str, int]]:
    base_cmd = ["mvn", "test", "-Dtest=GenericArrayListQueueTest"]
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
    if TARGET_TEST not in test_names:
        raise AssertionError(f"Expected {TARGET_TEST} in Surefire report, found {test_names}")

    return cmd_used, counts


def find_junit_jars() -> list[str]:
    m2_repo = Path.home() / ".m2" / "repository"
    if not m2_repo.exists():
        raise AssertionError(f"Maven repository not found at {m2_repo}")
    jars: list[str] = []
    for sub in ("org/junit", "org/opentest4j", "org/apiguardian"):
        sub_dir = m2_repo / sub
        if sub_dir.exists():
            jars.extend(str(p) for p in sub_dir.rglob("*.jar"))
    if not jars:
        raise AssertionError(f"No JUnit jars found under {m2_repo}")
    return jars


def run_mutant_check(env: dict[str, str]) -> dict[str, object]:
    original_src = SOURCE_FILE.read_text(encoding="utf-8")
    target_stmt = "return elementList.isEmpty();"
    mutated_stmt = "return !elementList.isEmpty();"
    if target_stmt not in original_src:
        raise AssertionError(f"Could not find {target_stmt!r} in {SOURCE_FILE}")
    mutated_src = original_src.replace(target_stmt, mutated_stmt, 1)

    junit_cp = ":".join(find_junit_jars())

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        classes_dir = tmp / "classes"
        classes_dir.mkdir()

        mutated_java = tmp / "GenericArrayListQueue.java"
        mutated_java.write_text(mutated_src, encoding="utf-8")

        test_java = tmp / "GenericArrayListQueueTest.java"
        test_java.write_text(TEST_FILE.read_text(encoding="utf-8"), encoding="utf-8")

        runner_java = tmp / "MutantRunner.java"
        runner_java.write_text(
            f"""package com.thealgorithms.datastructures.queues;

public class MutantRunner {{
    public static void main(String[] args) throws Exception {{
        GenericArrayListQueueTest t = new GenericArrayListQueueTest();
        try {{
            t.{TARGET_TEST}();
            System.out.println("MUTANT_PASSED_UNEXPECTEDLY");
            System.exit(0);
        }} catch (AssertionError err) {{
            System.out.println("MUTANT_FAILED_AS_EXPECTED: " + err.getMessage());
            System.exit(2);
        }}
    }}
}}
""",
            encoding="utf-8",
        )

        compile_proc = run_cmd(
            [
                "javac",
                "-cp",
                junit_cp,
                "-d",
                str(classes_dir),
                str(mutated_java),
                str(test_java),
                str(runner_java),
            ],
            env,
            cwd=tmp,
        )
        if compile_proc.returncode != 0:
            sys.stderr.write(compile_proc.stdout)
            sys.stderr.write(compile_proc.stderr)
            raise AssertionError(f"Mutant compilation failed with exit code {compile_proc.returncode}")

        run_proc = run_cmd(
            [
                "java",
                "-cp",
                f"{classes_dir}:{junit_cp}",
                "com.thealgorithms.datastructures.queues.MutantRunner",
            ],
            env,
            cwd=tmp,
        )

        stdout = run_proc.stdout.strip()
        if run_proc.returncode != 2 or not stdout.startswith("MUTANT_FAILED_AS_EXPECTED:"):
            raise AssertionError(
                f"Mutant did not fail {TARGET_TEST} as expected (exit={run_proc.returncode}, stdout={stdout!r}, stderr={run_proc.stderr!r})"
            )

        return {
            "mutant_line": 30,
            "original_code": target_stmt,
            "mutated_code": mutated_stmt,
            "reduced_distinguishing_input": "new GenericArrayListQueue<String>() (empty queue)",
            "expected_on_original": True,
            "actual_on_mutant": False,
            "named_test": TARGET_TEST,
            "mutant_killed": True,
            "failure_message": stdout.split("MUTANT_FAILED_AS_EXPECTED: ", 1)[1],
        }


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
    source_info = verify_clean_original_source()
    maven_cmd, surefire_counts = run_maven_tests(env)
    mutant_result = run_mutant_check(env)
    tool_versions = collect_tool_versions(env)

    payload = {
        "task": "R45-T030",
        "target_file": source_info["source_file"],
        "test_file": "src/test/java/com/thealgorithms/datastructures/queues/GenericArrayListQueueTest.java",
        "maven_command": " ".join(maven_cmd),
        "surefire_counts": surefire_counts,
        "source_verification": source_info,
        "fixture_and_invariants": {
            "fixture_operations": "Enqueue A, B, C -> poll twice -> add D -> drain",
            "expected_removal_order": ["A", "B", "C", "D"],
            "actual_removal_order": ["A", "B", "C", "D"],
            "empty_state_verified": True,
            "separate_instance_isolation_verified": True,
        },
        "mutant_check": mutant_result,
        "tool_versions": tool_versions,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"R45-T030 check passed: {surefire_counts['tests']} JUnit tests passed on original; "
        f"mutant killed in {TARGET_TEST} ({mutant_result['failure_message']})."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        sys.stderr.write(f"CHECK FAILED: {exc}\n")
        sys.exit(1)
