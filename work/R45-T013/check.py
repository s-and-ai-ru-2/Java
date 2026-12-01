#!/usr/bin/env python3
"""Focused reference-comparison and boundary checker for R45-T013 (Issue #58).

Run from the repository root:
    python3 work/R45-T013/check.py

Verifies source preconditions and addWeight Javadoc with exact line numbers,
executes FairShareSchedulingAddWeightReferenceTest via Maven (JDK 21),
cross-checks all emitted actual results against an independent Python summation
oracle (at least 20 reference-table cases plus boundary-side cases), saves real
execution evidence in work/R45-T013/, and exits non-zero on any failure.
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

TASK = "R45-T013"
TEST_CLASS = "FairShareSchedulingAddWeightReferenceTest"
TEST_FQCN = "com.thealgorithms.scheduling." + TEST_CLASS
SRC_REL = "src/main/java/com/thealgorithms/scheduling/FairShareScheduling.java"
TEST_REL = "src/test/java/com/thealgorithms/scheduling/" + TEST_CLASS + ".java"
MIN_REFERENCE_CASES = 20
MIN_TOTAL_CASES = 34

PRECONDITIONS = {
    "P1_user_class": (
        r"static\s+class\s+User\b",
        "package-private static User class holding name, allocatedResources, totalWeight",
    ),
    "P2_allocated_resources_init": (
        r"this\.allocatedResources\s*=\s*0\s*;",
        "allocatedResources starts at 0 in User(String)",
    ),
    "P3_total_weight_init": (
        r"this\.totalWeight\s*=\s*0\s*;",
        "totalWeight starts at 0 in User(String)",
    ),
    "P4_add_weight_signature": (
        r"void\s+addWeight\s*\(\s*int\s+weight\s*\)",
        "package-private void addWeight(int weight) entry point",
    ),
    "P5_add_weight_accumulation": (
        r"this\.totalWeight\s*\+=\s*weight\s*;",
        "unchecked 32-bit signed int accumulation on totalWeight only",
    ),
    "P6_contract_javadoc": (
        r"Contract and boundaries:",
        "Javadoc documents valid boundaries, interior, and unguarded/unsupported cases",
    ),
    "P7_representative_javadoc": (
        r"Representative result:",
        "Javadoc explains one representative addWeight sequence",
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


def sanitize_log(text):
    m2_repo = str(Path.home() / ".m2" / "repository")
    cleaned = text.replace(m2_repo, "<M2_REPO>").replace(str(ROOT), "<REPO_ROOT>")
    return "\n".join(line.rstrip() for line in cleaned.splitlines()) + "\n"


def to_int32(value):
    wrapped = value & 0xFFFFFFFF
    return wrapped - 0x100000000 if wrapped >= 0x80000000 else wrapped


def oracle_sum(weights):
    return to_int32(sum(weights))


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
    (OUT / "mvn_output.txt").write_text(sanitize_log(proc.stdout), encoding="utf-8")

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
            for row in csv.DictReader(fh, delimiter="\t"):
                weights = json.loads(row["weights"])
                python_expected = oracle_sum(weights)
                expected_java = int(row["expected"])
                actual_first = int(row["actual_first"])
                actual_fresh = int(row["actual_fresh_copy"])
                oracle_ok = (python_expected == expected_java == actual_first == actual_fresh)
                cases.append(
                    {
                        "category": row["category"],
                        "case": row["case"],
                        "weights": weights,
                        "expected_oracle": python_expected,
                        "expected_test": expected_java,
                        "actual_first": actual_first,
                        "actual_fresh_copy": actual_fresh,
                        "status": "PASS" if (row["status"] == "PASS" and oracle_ok) else "FAIL",
                    }
                )
        tsv_path.unlink()
    else:
        failures.append("test did not write evidence_cases.tsv")

    ref_count = sum(1 for c in cases if c["category"] == "reference_table")
    if ref_count < MIN_REFERENCE_CASES:
        failures.append(f"expected at least {MIN_REFERENCE_CASES} reference_table cases, got {ref_count}")
    if len(cases) < MIN_TOTAL_CASES:
        failures.append(f"expected at least {MIN_TOTAL_CASES} total cases, got {len(cases)}")
    bad_rows = [c for c in cases if c["status"] != "PASS"]
    if bad_rows:
        failures.append(f"{len(bad_rows)} case(s) failed oracle comparison")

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
        "reference_table_cases": ref_count,
        "total_evidence_rows": len(cases),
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
