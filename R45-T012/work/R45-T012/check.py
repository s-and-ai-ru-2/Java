#!/usr/bin/env python3
"""Focused runner for R45-T012. Run from the repository root:
    python3 work/R45-T012/check.py
Runs `mvn test` for the new JUnit class, requires a nonzero test count,
verifies the source lines that establish each precondition, saves evidence
in work/R45-T012/, and exits non-zero on any failure."""
import glob, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work", "R45-T012")
SRC = os.path.join(ROOT, "src/main/java/com/thealgorithms/datastructures/lists/TortoiseHareAlgo.java")
TEST_CLASS = "TortoiseHareAlgoBoundaryTest"
CMD = ["mvn", "-B", "test", f"-Dtest={TEST_CLASS}", "-Dsurefire.failIfNoSpecifiedTests=false"]

# precondition -> regex that must match a line in the source
PRECONDITIONS = {
    "Node class declaration": r"class\s+Node\b",
    "empty-list guard (head == null)": r"head\s*==\s*null",
    "middle loop condition": r"fast\s*!=\s*null\s*&&\s*fast\.next\s*!=\s*null",
}

def sh(cmd):
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        return (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return f"{cmd[0]}: not found"

def main():
    os.makedirs(OUT, exist_ok=True)
    failures = []

    # 1. source preconditions with line numbers
    lines = open(SRC, encoding="utf-8").read().splitlines()
    pre = {}
    for name, rx in PRECONDITIONS.items():
        hits = [i + 1 for i, l in enumerate(lines) if re.search(rx, l)]
        pre[name] = hits
        if not hits:
            failures.append(f"precondition not found in source: {name}")
    print("Source preconditions (line numbers):", json.dumps(pre, indent=2))

    # 2. run the native check
    print("Command:", " ".join(CMD))
    r = subprocess.run(CMD, cwd=ROOT, capture_output=True, text=True)
    log = r.stdout + r.stderr
    open(os.path.join(OUT, "mvn_output.log"), "w").write(log)
    if r.returncode != 0:
        failures.append(f"mvn test exited with {r.returncode}")

    # 3. nonzero test count from surefire XML
    tests = fails = 0
    for f in glob.glob(os.path.join(ROOT, "target/surefire-reports", f"TEST-*{TEST_CLASS}.xml")):
        s = ET.parse(f).getroot()
        tests += int(s.get("tests", 0))
        fails += int(s.get("failures", 0)) + int(s.get("errors", 0))
    if tests == 0:
        failures.append("zero tests executed")
    if fails:
        failures.append(f"{fails} test failure(s)")

    # 4. evidence
    evidence = {
        "command": " ".join(CMD),
        "tests_run": tests,
        "failures_or_errors": fails,
        "preconditions": pre,
        "tool_versions": {
            "java": sh(["java", "-version"]).splitlines()[0:2],
            "mvn": sh(["mvn", "-v"]).splitlines()[0:1],
            "python": sys.version.split()[0],
        },
        "result": "FAIL" if failures else "PASS",
        "failures": failures,
    }
    json.dump(evidence, open(os.path.join(OUT, "evidence.json"), "w"), indent=2)
    print(json.dumps(evidence, indent=2))
    sys.exit(1 if failures else 0)

if __name__ == "__main__":
    main()
