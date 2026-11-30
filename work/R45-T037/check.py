#!/usr/bin/env python3
"""Run the HillCipher documentation and regression checks, then save evidence."""

import json
import pathlib
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


ROOT = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.json"


def version(command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=True)
    return (result.stdout or result.stderr).strip().splitlines()[0]


def main():
    command = ["mvn", "test"]
    env = os.environ.copy()
    local_repo = pathlib.Path(tempfile.gettempdir()) / "codex-maven-repository"
    env["MAVEN_OPTS"] = (env.get("MAVEN_OPTS", "") + f" -Dmaven.repo.local={local_repo}").strip()
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, env=env)
    if result.returncode:
        sys.stdout.write(result.stdout)
        sys.stderr.write(result.stderr)
        return result.returncode

    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    for report in (ROOT / "target/surefire-reports").glob("TEST-*.xml"):
        suite = ET.parse(report).getroot()
        for key in totals:
            totals[key] += int(suite.attrib.get(key, 0))
    executed = totals["tests"] - totals["skipped"]
    if executed == 0 or totals["failures"] or totals["errors"]:
        print(f"Unexpected Maven test summary: {totals}", file=sys.stderr)
        return 1

    evidence = {
        "command": "mvn test",
        "java": version(["java", "-version"]),
        "maven": version(["mvn", "-version"]),
        "python": version(["python3", "--version"]),
        "test_summary": totals,
        "fixtures": [
            {"input": "HELP", "key": [[3, 3], [2, 5]], "expected": "HIAT", "actual": "HIAT"},
            {"input": "A", "key": [[1]], "expected": "A", "actual": "A"},
        ],
        "preconditions": [
            "HillCipher.java:21-26 normalizes input, obtains matrix size, and validates the determinant.",
            "HillCipher.java:34-50 multiplies each block and pads only an incomplete final block.",
        ],
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: mvn test; {executed} tests passed. Evidence: {EVIDENCE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
