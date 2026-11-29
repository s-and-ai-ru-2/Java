#!/usr/bin/env python3
"""Focused verification runner for R45-T028 (RedBlackBST.printTree)."""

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
SOURCE_FILE = REPO_ROOT / "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java"
SUREFIRE_XML = REPO_ROOT / "target/surefire-reports/TEST-com.thealgorithms.datastructures.trees.RedBlackBSTTest.xml"
RESULTS_FILE = WORK_DIR / "results.json"

TESTED_BRANCHES = [
    {
        "name": "sentinel_nil_definition",
        "source_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "line": 26,
        "expected_substring": "private final Node nil = new Node(-1);",
        "description": "Defines sentinel nil node used for absent/empty subtrees.",
    },
    {
        "name": "empty_tree_root",
        "source_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "line": 27,
        "expected_substring": "private Node root = nil;",
        "description": "Initializes empty tree root to nil sentinel.",
    },
    {
        "name": "print_tree_entry",
        "source_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "line": 29,
        "expected_substring": "public void printTree(Node node)",
        "description": "Public printTree entry point.",
    },
    {
        "name": "absent_result_branch_condition",
        "source_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "line": 30,
        "expected_substring": "if (node == nil)",
        "description": "Total absent-result branch when node is the nil sentinel.",
    },
    {
        "name": "absent_result_return",
        "source_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "line": 31,
        "expected_substring": "return;",
        "description": "Returns immediately without printing when node == nil.",
    },
]

EXPECTED_FULL_TREE = (
    " R Key: 1 Parent: 2\n"
    " B Key: 2 Parent: 4\n"
    " R Key: 3 Parent: 2\n"
    " B Key: 4 Parent: -1\n"
    " R Key: 5 Parent: 6\n"
    " B Key: 6 Parent: 4\n"
    " R Key: 7 Parent: 6\n"
)

FIXTURE_CASES = [
    {
        "case": "empty_tree_nil_root",
        "tree_keys": [],
        "target_node": "nil",
        "branch_lines": [26, 27, 30, 31],
        "expected": "",
    },
    {
        "case": "populated_tree_nil_sentinel",
        "tree_keys": [4, 2, 6, 1, 3, 5, 7],
        "target_node": "nil",
        "branch_lines": [26, 30, 31],
        "expected": "",
    },
    {
        "case": "populated_tree_leaf_key_1",
        "tree_keys": [4, 2, 6, 1, 3, 5, 7],
        "target_node": "leaf(1)",
        "branch_lines": [29, 30, 31, 34],
        "expected": " R Key: 1 Parent: 2\n",
    },
    {
        "case": "populated_tree_root_key_4_after_absent_call",
        "tree_keys": [4, 2, 6, 1, 3, 5, 7],
        "target_node": "root(4)",
        "branch_lines": [29, 33, 34, 35],
        "expected": EXPECTED_FULL_TREE,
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


def verify_source_branches() -> list[dict[str, object]]:
    lines = SOURCE_FILE.read_text(encoding="utf-8").splitlines()
    verified = []
    for item in TESTED_BRANCHES:
        line_no = int(item["line"])
        if line_no < 1 or line_no > len(lines):
            raise AssertionError(
                f"Branch {item['name']} references invalid line {line_no} in {SOURCE_FILE}"
            )
        actual_line = lines[line_no - 1].strip()
        if item["expected_substring"] not in actual_line:
            raise AssertionError(
                f"Branch {item['name']} mismatch at {item['source_file']}:{line_no}: "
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
    base_cmd = ["mvn", "test", "-Dtest=RedBlackBSTTest"]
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
    if "testPrintTreeAbsentResultAndValidCalls" not in test_names:
        raise AssertionError(
            f"Expected testPrintTreeAbsentResultAndValidCalls in Surefire report, found {test_names}"
        )

    return cmd_used, counts


def verify_fixture_outputs(env: dict[str, str]) -> list[dict[str, object]]:
    java_src = """
package com.thealgorithms.datastructures.trees;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.Base64;

public class VerifyR45T028 {
    private static String capture(RedBlackBST tree, Method printTree, Object node) throws Exception {
        PrintStream orig = System.out;
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        try {
            System.setOut(new PrintStream(baos, true, StandardCharsets.UTF_8));
            printTree.invoke(tree, node);
        } finally {
            System.setOut(orig);
        }
        return Base64.getEncoder().encodeToString(baos.toByteArray());
    }

    public static void main(String[] args) throws Exception {
        Class<?> nodeClass = Class.forName("com.thealgorithms.datastructures.trees.RedBlackBST$Node");
        Constructor<?> ctor = nodeClass.getDeclaredConstructor(RedBlackBST.class, int.class);
        ctor.setAccessible(true);
        Method insert = RedBlackBST.class.getDeclaredMethod("insert", nodeClass);
        insert.setAccessible(true);
        Method printTree = RedBlackBST.class.getDeclaredMethod("printTree", nodeClass);
        Field nilField = RedBlackBST.class.getDeclaredField("nil");
        nilField.setAccessible(true);
        Field rootField = RedBlackBST.class.getDeclaredField("root");
        rootField.setAccessible(true);
        Field leftField = nodeClass.getDeclaredField("left");
        leftField.setAccessible(true);

        RedBlackBST empty = new RedBlackBST();
        System.out.println("empty_tree_nil_root\\t" + capture(empty, printTree, rootField.get(empty)));

        RedBlackBST tree = new RedBlackBST();
        for (int k : new int[]{4, 2, 6, 1, 3, 5, 7}) {
            insert.invoke(tree, ctor.newInstance(tree, k));
        }
        Object nil = nilField.get(tree);
        Object root = rootField.get(tree);
        Object leaf1 = leftField.get(leftField.get(root));

        System.out.println("populated_tree_nil_sentinel\\t" + capture(tree, printTree, nil));
        System.out.println("populated_tree_leaf_key_1\\t" + capture(tree, printTree, leaf1));
        System.out.println("populated_tree_root_key_4_after_absent_call\\t" + capture(tree, printTree, root));
    }
}
"""
    import base64

    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = Path(tmpdir) / "VerifyR45T028.java"
        java_file.write_text(java_src, encoding="utf-8")
        proc = run_cmd(
            ["java", "-cp", str(REPO_ROOT / "target/classes"), str(java_file)],
            env,
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stdout)
            sys.stderr.write(proc.stderr)
            raise AssertionError(f"Fixture runner failed with exit code {proc.returncode}")

    actual_by_case: dict[str, str] = {}
    for line in proc.stdout.strip().splitlines():
        case_name, b64_val = line.split("\t", 1)
        actual_by_case[case_name] = base64.b64decode(b64_val).decode("utf-8")

    results = []
    for case in FIXTURE_CASES:
        name = str(case["case"])
        expected = str(case["expected"])
        actual = actual_by_case.get(name)
        passed = actual == expected
        results.append(
            {
                "case": name,
                "tree_keys": case["tree_keys"],
                "target_node": case["target_node"],
                "branch_lines": case["branch_lines"],
                "expected": expected,
                "actual": actual,
                "passed": passed,
            }
        )
        if not passed:
            raise AssertionError(f"Fixture mismatch for {name}: expected {expected!r}, got {actual!r}")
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
    branches = verify_source_branches()
    maven_cmd, surefire_counts = run_maven_tests(env)
    fixture_results = verify_fixture_outputs(env)
    tool_versions = collect_tool_versions(env)

    payload = {
        "task": "R45-T028",
        "target_file": "src/main/java/com/thealgorithms/datastructures/trees/RedBlackBST.java",
        "test_file": "src/test/java/com/thealgorithms/datastructures/trees/RedBlackBSTTest.java",
        "maven_command": " ".join(maven_cmd),
        "surefire_counts": surefire_counts,
        "tested_branches": branches,
        "fixture_results": fixture_results,
        "tool_versions": tool_versions,
    }
    RESULTS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"R45-T028 check passed: {surefire_counts['tests']} JUnit tests, "
        f"{len(fixture_results)} fixture cases verified."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        sys.stderr.write(f"CHECK FAILED: {exc}\n")
        sys.exit(1)
