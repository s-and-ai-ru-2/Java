#!/usr/bin/env python3
"""R45-T015 runner. Executes the HowManyTimesRotated controlled-state tests with Maven (JUnit 5), locates the
source line establishing each precondition, saves evidence in work/R45-T015/, proves the tests fail when the
implementation is broken (temporary copy), and records a demonstration of known defects. Non-zero exit on failure.

Usage (repository root):  python3 work/R45-T015/check.py [--full] [--skip-defects]
"""
import csv
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = "R45-T015"
TEST_CLASS = "HowManyTimesRotatedIsolationTest"
TEST_FQCN = "com.thealgorithms.searches." + TEST_CLASS
SRC_REL = "src/main/java/com/thealgorithms/searches/HowManyTimesRotated.java"
TEST_REL = "src/test/java/com/thealgorithms/searches/" + TEST_CLASS + ".java"
MUTATION_NEEDLE = "return mid;"
MUTATION_REPLACEMENT = "return mid + 1;"
MIN_EVIDENCE_ROWS = 6

# id -> (regex searched in the source, what the line establishes)
PRECONDITIONS = {
    "P1": (r"class HowManyTimesRotated", "package-private final class, no instance state (static entry points only)"),
    "P2": (r"public static int rotated\(int\[\] a\)", "pure entry point: takes an int[], returns int, no other parameters"),
    "P3": (r"int high = a\.length - 1;", "search range is the whole array"),
    "P4": (r"if \(a\[mid\] < a\[mid - 1\] && a\[mid\] < a\[mid \+ 1\]\)",
           "reads a[mid-1] and a[mid+1]: needs an interior minimum, so length >= 3 for a terminating call"),
    "P5": (r"Note: The array cannot contain duplicates", "input domain: distinct elements"),
    "P6": (r"new Scanner\(System\.in\)", "only external dependency: stdin read by main, none in rotated"),
}

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def fail(msg):
    print("CHECK FAILED: " + msg, file=sys.stderr)
    sys.exit(1)


def sh(cmd, cwd, env=None, log=None):
    print("$ " + " ".join(cmd) + "   (cwd=" + str(cwd) + ")")
    p = subprocess.run(cmd, cwd=str(cwd), env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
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


def report_path(repo):
    return repo / "target" / "surefire-reports" / ("TEST-" + TEST_FQCN + ".xml")


def surefire(repo):
    rp = report_path(repo)
    if not rp.exists():
        return None
    root = ET.parse(rp).getroot()
    counts = {k: int(root.get(k, "0")) for k in ("tests", "failures", "errors", "skipped")}
    bad = []
    for tc in root.iter("testcase"):
        if tc.find("failure") is not None or tc.find("error") is not None:
            bad.append(tc.get("name"))
    counts["failed_tests"] = bad
    return counts


def find_preconditions():
    lines = (ROOT / SRC_REL).read_text(encoding="utf-8").splitlines()
    rows = []
    for pid, (pattern, meaning) in PRECONDITIONS.items():
        hits = [i + 1 for i, line in enumerate(lines) if re.search(pattern, line)]
        if len(hits) != 1:
            fail("precondition %s: pattern %r matched %d lines in %s (adjust PRECONDITIONS)" % (pid, pattern, len(hits), SRC_REL))
        rows.append({"id": pid, "file": SRC_REL, "line": hits[0], "source": lines[hits[0] - 1].strip(), "establishes": meaning})
    with (OUT / "preconditions.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "file", "line", "source", "establishes"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print("  %s %s:%d  %s" % (r["id"], SRC_REL, r["line"], r["source"]))
    return rows


def main():
    args = sys.argv[1:]
    mvn = shutil.which("mvn")
    if mvn is None:
        fail("Maven (mvn) not found on PATH. Install JDK 21 + Maven.")
    if not (ROOT / SRC_REL).exists():
        fail("source not found: " + SRC_REL + " (run from a checkout of the repository)")
    if not (ROOT / TEST_REL).exists():
        fail("test class missing; unzip the package at the repository root")

    for old in list(OUT.glob("evidence_*.csv")) + [OUT / "results.json", OUT / "defects.json"]:
        if old.exists():
            old.unlink()
    tool_versions(mvn)
    print("Preconditions (source lines):")
    pre_rows = find_preconditions()

    # 1. Focused native check.
    cmd = [mvn, "-B", "test", "-Dtest=" + TEST_CLASS, "-Dsurefire.failIfNoSpecifiedTests=false"]
    (OUT / "actual_command.txt").write_text(" ".join(cmd) + "\n", encoding="utf-8")
    env = dict(os.environ, R45_EVIDENCE_DIR=str(OUT))
    env.pop("R45_RUN_DEFECTS", None)
    p = sh(cmd, ROOT, env, OUT / "mvn_test_output.txt")
    counts = surefire(ROOT)
    if counts is None:
        fail("no surefire report; see mvn_test_output.txt (compile error?)")
    executed = counts["tests"] - counts["skipped"]
    if executed <= 0:
        fail("zero tests executed")
    if p.returncode != 0 or counts["failures"] or counts["errors"]:
        fail("mvn test failed: %s; see mvn_test_output.txt and evidence_fixture.csv" % counts)

    # 2. Evidence sanity.
    ef = OUT / "evidence_fixture.csv"
    if not ef.exists():
        fail("evidence_fixture.csv was not written")
    with ef.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) < MIN_EVIDENCE_ROWS:
        fail("only %d evidence rows, need >= %d" % (len(rows), MIN_EVIDENCE_ROWS))
    bad = [r for r in rows if r["status"] != "PASS"]
    if bad:
        fail("expected != actual: " + json.dumps(bad[:3]))

    full_rc = None
    if "--full" in args:
        fp = sh([mvn, "-B", "test"], ROOT, None, OUT / "mvn_test_full_output.txt")
        full_rc = fp.returncode
        if full_rc != 0:
            fail("full `mvn test` failed; see mvn_test_full_output.txt")

    # 3. Mutation check in a temporary copy: the same tests must fail.
    tmp = Path(tempfile.mkdtemp(prefix=TASK + "-mutation-"))
    try:
        copy = tmp / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "target", "work", "node_modules"))
        src = copy / SRC_REL
        text = src.read_text(encoding="utf-8")
        if text.count(MUTATION_NEEDLE) != 1:
            fail("cannot apply mutation: %r occurs %d times (edit MUTATION_NEEDLE)" % (MUTATION_NEEDLE, text.count(MUTATION_NEEDLE)))
        src.write_text(text.replace(MUTATION_NEEDLE, MUTATION_REPLACEMENT), encoding="utf-8")
        menv = dict(os.environ)
        menv.pop("R45_EVIDENCE_DIR", None)
        menv.pop("R45_RUN_DEFECTS", None)
        mp = sh(cmd, copy, menv, OUT / "mutation_mvn_output.txt")
        mc = surefire(copy)
        if mc is None:
            fail("mutated copy did not compile/run; see mutation_mvn_output.txt")
        if mp.returncode == 0 or mc["failures"] + mc["errors"] == 0:
            fail("tests still PASS with the implementation deliberately broken")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 4. Informational: demonstrate the known defects (these tests are EXPECTED to fail).
    defects = None
    if "--skip-defects" not in args:
        denv = dict(os.environ, R45_RUN_DEFECTS="1")
        denv.pop("R45_EVIDENCE_DIR", None)
        sh(cmd, ROOT, denv, OUT / "defects_mvn_output.txt")
        dc = surefire(ROOT)
        defects = {"failed_tests": dc["failed_tests"] if dc else None,
                   "note": "defect* tests are expected to fail on the audited source; not a check failure"}
        (OUT / "defects.json").write_text(json.dumps(defects, indent=2) + "\n", encoding="utf-8")
        # Re-run the normal configuration so target/ reflects the passing run.
        sh(cmd, ROOT, env, OUT / "mvn_test_output_rerun.txt")

    result = {
        "task": TASK,
        "command": " ".join(cmd),
        "tests_run": counts["tests"],
        "tests_executed_default_run": executed,
        "skipped_defect_demos": counts["skipped"],
        "failures": counts["failures"],
        "errors": counts["errors"],
        "evidence_rows": len(rows),
        "preconditions": [{"id": r["id"], "line": r["line"]} for r in pre_rows],
        "full_mvn_test_exit_code": full_rc,
        "mutation": {"needle": MUTATION_NEEDLE, "replacement": MUTATION_REPLACEMENT,
                     "tests_failed_as_expected": mc["failures"] + mc["errors"]},
        "defect_demo": defects,
    }
    (OUT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
