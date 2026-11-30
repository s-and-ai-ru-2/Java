#!/usr/bin/env python3
"""R45-T014 runner: executes the BipartiteGraphDFS invariant tests via Maven (JUnit 5),
saves evidence in work/R45-T014/, then proves the tests fail when the invariant is broken
in a temporary copy of the repository. Exits non-zero on any failure.

Usage (from the repository root):  python3 work/R45-T014/check.py [--full]
  --full  additionally run the whole `mvn test` suite.
"""
import csv
import json
import platform
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = "R45-T014"
TEST_CLASS = "BipartiteGraphDFSInvariantTest"
TEST_FQCN = "com.thealgorithms.datastructures.graphs." + TEST_CLASS
SRC_REL = "src/main/java/com/thealgorithms/datastructures/graphs/BipartiteGraphDFS.java"
# Deliberate defect for the "checks fail when the invariant is broken" requirement:
# the same-colour conflict test is disabled, so odd cycles are no longer detected.
MUTATION_NEEDLE = "color[it] == color[node]"
MUTATION_REPLACEMENT = "false"
MIN_PROPERTY_CASES = 100

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def fail(msg):
    print("CHECK FAILED: " + msg, file=sys.stderr)
    sys.exit(1)


def sh(cmd, cwd, env=None, log=None):
    print("$ " + " ".join(cmd) + "   (cwd=" + str(cwd) + ")")
    p = subprocess.run(cmd, cwd=str(cwd), env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if log is not None:
        Path(log).write_text(p.stdout, encoding="utf-8")
    return p


def tool_versions(mvn):
    lines = ["python: " + platform.python_version(), "os: " + platform.platform()]
    for name, cmd in (("java", ["java", "-version"]), ("maven", [mvn, "-v"])):
        try:
            p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            lines.append(name + ":\n" + p.stdout.strip())
        except OSError as exc:
            lines.append(name + ": unavailable (" + str(exc) + ")")
    (OUT / "tool_versions.txt").write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def surefire_counts(repo):
    report = repo / "target" / "surefire-reports" / ("TEST-" + TEST_FQCN + ".xml")
    if not report.exists():
        return None
    root = ET.parse(report).getroot()
    return {k: int(root.get(k, "0")) for k in ("tests", "failures", "errors", "skipped")}


def main():
    full = "--full" in sys.argv[1:]
    mvn = shutil.which("mvn")
    if mvn is None:
        fail("Maven (mvn) not found on PATH. Install JDK 21 + Maven.")
    if not (ROOT / SRC_REL).exists():
        fail("source not found: " + SRC_REL + " (run from a checkout of the repository)")
    if not (ROOT / "src/test/java/com/thealgorithms/datastructures/graphs" / (TEST_CLASS + ".java")).exists():
        fail("test class missing from src/test/java; unzip the package at the repository root")

    for old in list(OUT.glob("evidence_*.csv")) + [OUT / "results.json"]:
        if old.exists():
            old.unlink()
    tool_versions(mvn)

    # 1. Focused native check: mvn test with the new JUnit class.
    cmd = [mvn, "-B", "test", "-Dtest=" + TEST_CLASS, "-Dsurefire.failIfNoSpecifiedTests=false"]
    env = dict(**__import__("os").environ, R45_EVIDENCE_DIR=str(OUT))
    (OUT / "actual_command.txt").write_text(" ".join(cmd) + "\n", encoding="utf-8")
    p = sh(cmd, ROOT, env, OUT / "mvn_test_output.txt")
    counts = surefire_counts(ROOT)
    if counts is None:
        fail("no surefire report found; see mvn_test_output.txt (compile error?)")
    if counts["tests"] <= 0:
        fail("zero tests were executed")
    if p.returncode != 0 or counts["failures"] or counts["errors"]:
        fail("mvn test failed: %s; see mvn_test_output.txt and evidence_*.csv" % counts)

    # 2. Evidence sanity: >=100 property cases, every row PASS, fixture rows present.
    cases_file = OUT / "evidence_cases.csv"
    fixture_file = OUT / "evidence_fixture.csv"
    if not cases_file.exists() or not fixture_file.exists():
        fail("evidence CSV files were not written")
    with cases_file.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    with fixture_file.open(encoding="utf-8") as fh:
        fixture_rows = list(csv.DictReader(fh))
    if len(rows) < MIN_PROPERTY_CASES:
        fail("only %d property cases recorded, need >= %d" % (len(rows), MIN_PROPERTY_CASES))
    bad = [r for r in rows + fixture_rows if r["status"] != "PASS"]
    if bad:
        fail("evidence rows with expected != actual: " + json.dumps(bad[:3]))

    # 3. Optional: the whole suite.
    full_rc = None
    if full:
        fp = sh([mvn, "-B", "test"], ROOT, None, OUT / "mvn_test_full_output.txt")
        full_rc = fp.returncode
        if full_rc != 0:
            fail("full `mvn test` failed; see mvn_test_full_output.txt")

    # 4. Mutation check in a temporary copy: the same tests must FAIL.
    tmp = Path(tempfile.mkdtemp(prefix=TASK + "-mutation-"))
    try:
        copy = tmp / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "target", "work", "node_modules"))
        src = copy / SRC_REL
        text = src.read_text(encoding="utf-8")
        if text.count(MUTATION_NEEDLE) != 1:
            fail("cannot apply mutation: %r occurs %d times in %s (edit MUTATION_NEEDLE)"
                 % (MUTATION_NEEDLE, text.count(MUTATION_NEEDLE), SRC_REL))
        src.write_text(text.replace(MUTATION_NEEDLE, MUTATION_REPLACEMENT), encoding="utf-8")
        mp = sh(cmd, copy, None, OUT / "mutation_mvn_output.txt")
        mcounts = surefire_counts(copy)
        if mcounts is None:
            fail("mutated copy did not compile/run; mutation proves nothing (see mutation_mvn_output.txt)")
        if mp.returncode == 0 or (mcounts["failures"] + mcounts["errors"]) == 0:
            fail("tests still PASS with the invariant deliberately broken")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    result = {
        "task": TASK,
        "command": " ".join(cmd),
        "tests_run": counts["tests"],
        "failures": counts["failures"],
        "errors": counts["errors"],
        "property_cases": len(rows),
        "fixture_checks": len(fixture_rows),
        "full_mvn_test_exit_code": full_rc,
        "mutation": {"needle": MUTATION_NEEDLE, "replacement": MUTATION_REPLACEMENT,
                     "tests_failed_as_expected": mcounts["failures"] + mcounts["errors"]},
    }
    (OUT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
