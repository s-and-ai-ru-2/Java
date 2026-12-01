#!/usr/bin/env python3
"""Focused contract regression checker for R45-T011 (Issue #56).

Run from the repository root:
    python3 work/R45-T011/check.py

Verifies source preconditions and contract documentation with exact line numbers,
executes only ComplexNumberMultiplyContractTest via Maven (JDK 21), checks for a
nonzero passing test count, saves real execution evidence in work/R45-T011/, and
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

TASK = "R45-T011"
TEST_CLASS = "ComplexNumberMultiplyContractTest"
TEST_FQCN = "com.thealgorithms.maths." + TEST_CLASS
SRC_REL = "src/main/java/com/thealgorithms/maths/ComplexNumberMultiply.java"
TEST_REL = "src/test/java/com/thealgorithms/maths/" + TEST_CLASS + ".java"
MIN_EVIDENCE_ROWS = 10

# Precondition id -> (regex pattern in ComplexNumberMultiply.java, description)
PRECONDITIONS = {
    "P1_class_declaration": (
        r"public\s+final\s+class\s+ComplexNumberMultiply\b",
        "utility class declaration (no instance state)",
    ),
    "P2_private_constructor": (
        r"private\s+ComplexNumberMultiply\s*\(\s*\)",
        "private constructor prevents instantiation",
    ),
    "P3_input_format_guard": (
        r'num\s*==\s*null\s*\|\|\s*!num\.matches\("-(\?)\\\\d\+\\\\\+-(\?)\\\\d\+i"\)',
        "accepts only non-null strings matching -?\\d+\\+-?\\d+i",
    ),
    "P4_invalid_input_exception": (
        r"throw\s+new\s+IllegalArgumentException\(",
        "throws IllegalArgumentException on null or malformed input",
    ),
    "P5_multiply_signature": (
        r"public\s+static\s+String\s+multiply\s*\(\s*String\s+num1\s*,\s*String\s+num2\s*\)",
        "pure static entry point taking two immutable Strings and returning String",
    ),
    "P6_real_part_formula": (
        r"int\s+real\s*=\s*a\[0\]\s*\*\s*b\[0\]\s*-\s*a\[1\]\s*\*\s*b\[1\]\s*;",
        "real part computed as a0*b0 - a1*b1",
    ),
    "P7_imag_part_formula": (
        r"int\s+imaginary\s*=\s*a\[0\]\s*\*\s*b\[1\]\s*\+\s*a\[1\]\s*\*\s*b\[0\]\s*;",
        "imaginary part computed as a0*b1 + a1*b0",
    ),
    "P8_output_format": (
        r'return\s+real\s*\+\s*"\+"\s*\+\s*imaginary\s*\+\s*"i"\s*;',
        "output formatted strictly as real+imaginaryi",
    ),
    "P9_contract_javadoc": (
        r"Accepted input format:.*" + re.escape(r"-?\d+\+-?\d+i"),
        "Javadoc documents accepted input format, output format, exceptions, and purity",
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
    for old in (tsv_path, OUT / "inputs_expected_actual.json", OUT / "results.json"):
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
