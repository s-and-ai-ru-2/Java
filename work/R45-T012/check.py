#!/usr/bin/env python3
"""Focused boundary checker for R45-T012 (Issue #57).

Run from the repository root:
    python3 work/R45-T012/check.py

Verifies source preconditions and boundary Javadoc with exact line numbers,
runs TortoiseHareAlgoBoundaryTest via Maven (JDK 21), requires a nonzero
passing test count, saves real execution evidence in work/R45-T012/, and
exits non-zero on any failure.
"""
import csv
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = "R45-T012"
TEST_CLASS = "TortoiseHareAlgoBoundaryTest"
TEST_FQCN = "com.thealgorithms.datastructures.lists." + TEST_CLASS
SRC_REL = "src/main/java/com/thealgorithms/datastructures/lists/TortoiseHareAlgo.java"
TEST_REL = "src/test/java/com/thealgorithms/datastructures/lists/" + TEST_CLASS + ".java"
MIN_EVIDENCE_ROWS = 9

PRECONDITIONS = {
    "P1_node_class_declaration": (
        r"static\s+final\s+class\s+Node<E>",
        "package-private static final inner Node<E> class",
    ),
    "P2_node_private_constructor": (
        r"private\s+Node\s*\(\s*E\s+value\s*,\s*Node<E>\s+next\s*\)",
        "private Node constructor prevents arbitrary external chain construction",
    ),
    "P3_append_unconstrained_node": (
        r"Node<E>\s+newNode\s*=\s*new\s+Node<>\(\s*value\s*,\s*null\s*\)\s*;",
        "append constructs Node directly without rejecting null values",
    ),
    "P4_empty_list_guard": (
        r"if\s*\(\s*head\s*==\s*null\s*\)\s*\{",
        "empty-list boundary guard in getMiddle (returns null when head == null)",
    ),
    "P5_middle_loop_condition": (
        r"while\s*\(\s*fast\s*!=\s*null\s*&&\s*fast\.next\s*!=\s*null\s*\)",
        "tortoise-and-hare loop selects floor(n / 2), second middle for even n",
    ),
    "P6_tostring_separator": (
        r'sb\.append\(", "\)\s*;',
        "toString joins elements with ', ' (e.g. [1, 2, 3])",
    ),
    "P7_node_boundary_javadoc": (
        r"Boundary contract:",
        "Javadoc beside Node documents valid boundaries, valid interior, and unsupported cases",
    ),
}

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def build_env():
    env = dict(os.environ)
    hb_jdk = Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")
    hb_bin = Path("/opt/homebrew/opt/openjdk@21/bin")
    if hb_jdk.exists() and not env.get("JAVA_HOME"):
        env["JAVA_HOME"] = str(hb_jdk)
    if hb_bin.exists():
        env["PATH"] = str(hb_bin) + os.pathsep + env.get("PATH", "")
    return env


def fail(msg):
    print("CHECK FAILED: " + msg, file=sys.stderr)
    sys.exit(1)


def capture_tool_versions(mvn, env):
    lines = ["python: " + platform.python_version(), "os: " + platform.platform()]
    for name, cmd in (("java", ["java", "-version"]), ("maven", [mvn, "-version"])):
        p = subprocess.run(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines.append(name + ":\n" + p.stdout.strip())
    (OUT / "tool_versions.txt").write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def find_preconditions():
    src_path = ROOT / SRC_REL
    if not src_path.exists():
        fail("source file missing: " + SRC_REL)
    lines = src_path.read_text(encoding="utf-8").splitlines()
    found = {}
    for pid, (pattern, description) in PRECONDITIONS.items():
        hits = [
            {"line": i + 1, "source": line.strip()}
            for i, line in enumerate(lines)
            if re.search(pattern, line)
        ]
        if not hits:
            fail(f"precondition {pid} not found in {SRC_REL}: {pattern}")
        found[pid] = {"description": description, "matches": hits}
        for hit in hits:
            print(f"  {pid}: {SRC_REL}:{hit['line']}  {hit['source']}")
    return found


def parse_surefire():
    report = ROOT / "target" / "surefire-reports" / f"TEST-{TEST_FQCN}.xml"
    if not report.exists():
        return None
    root = ET.parse(report).getroot()
    return {k: int(root.get(k, "0")) for k in ("tests", "failures", "errors", "skipped")}


def main():
    env = build_env()
    mvn = shutil.which("mvn", path=env.get("PATH"))
    if mvn is None:
        fail("Maven (mvn) not found on PATH")
    if not (ROOT / TEST_REL).exists():
        fail("test file missing: " + TEST_REL)

    OUT.mkdir(parents=True, exist_ok=True)
    tsv_path = OUT / "evidence_cases.tsv"
    report_path = ROOT / "target" / "surefire-reports" / f"TEST-{TEST_FQCN}.xml"
    for old in (tsv_path, OUT / "inputs_expected_actual.json", OUT / "results.json", report_path):
        if old.exists():
            old.unlink()

    capture_tool_versions(mvn, env)
    print("Source preconditions:")
    preconditions = find_preconditions()

    cmd = ["mvn", "-B", "test", f"-Dtest={TEST_CLASS}", "-Dsurefire.failIfNoSpecifiedTests=false"]
    run_env = dict(env, R45_EVIDENCE_DIR=str(OUT))
    print("Running:", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=str(ROOT), env=run_env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    cleaned_log = "\n".join(line.rstrip() for line in proc.stdout.splitlines()) + "\n"
    (OUT / "mvn_output.txt").write_text(cleaned_log, encoding="utf-8")

    counts = parse_surefire()
    failures = []
    if proc.returncode != 0:
        failures.append(f"mvn test exited with {proc.returncode}")
    if counts is None:
        failures.append("surefire report missing (compile or execution error)")
    else:
        if counts["tests"] <= 0:
            failures.append("zero tests executed")
        if counts["failures"] + counts["errors"] > 0:
            failures.append(f"{counts['failures']} failure(s), {counts['errors']} error(s)")

    cases = []
    if tsv_path.exists():
        with tsv_path.open(encoding="utf-8") as fh:
            cases = list(csv.DictReader(fh, delimiter="\t"))
        tsv_path.unlink()
    else:
        failures.append("test did not write evidence_cases.tsv")

    if len(cases) < MIN_EVIDENCE_ROWS:
        failures.append(f"expected at least {MIN_EVIDENCE_ROWS} evidence rows, got {len(cases)}")
    bad_rows = [row for row in cases if row.get("status") != "PASS"]
    if bad_rows:
        failures.append(f"{len(bad_rows)} case(s) had expected != actual")

    evidence_payload = {
        "task": TASK,
        "source_file": SRC_REL,
        "test_file": TEST_REL,
        "preconditions": preconditions,
        "cases": cases,
    }
    (OUT / "inputs_expected_actual.json").write_text(
        json.dumps(evidence_payload, indent=2) + "\n", encoding="utf-8"
    )

    results_payload = {
        "task": TASK,
        "command": " ".join(cmd),
        "tests_run": counts["tests"] if counts else 0,
        "failures": counts["failures"] if counts else 0,
        "errors": counts["errors"] if counts else 0,
        "skipped": counts["skipped"] if counts else 0,
        "evidence_rows": len(cases),
        "precondition_lines": {
            k: [m["line"] for m in v["matches"]] for k, v in preconditions.items()
        },
        "result": "FAIL" if failures else "PASS",
        "failure_reasons": failures,
    }
    (OUT / "results.json").write_text(
        json.dumps(results_payload, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(results_payload, indent=2))
    if failures:
        fail("; ".join(failures))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
