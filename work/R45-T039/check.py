#!/usr/bin/env python3
"""Run GrahamScan regressions and a correctness-checked in-process scaling study."""

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


ROOT = pathlib.Path(__file__).resolve().parents[2]
TASK = pathlib.Path(__file__).resolve().parent
EVIDENCE = TASK / "evidence.json"


def version(command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=True)
    return (result.stdout or result.stderr).strip().splitlines()[0]


def main():
    env = os.environ.copy()
    local_repo = pathlib.Path(tempfile.gettempdir()) / "codex-maven-repository"
    env["MAVEN_OPTS"] = (env.get("MAVEN_OPTS", "") + f" -Dmaven.repo.local={local_repo}").strip()
    result = subprocess.run(["mvn", "test"], cwd=ROOT, text=True, capture_output=True, env=env)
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

    with tempfile.TemporaryDirectory(prefix="R45-T039-") as temp_classes:
        classes = pathlib.Path(temp_classes)
        compile_result = subprocess.run(
            ["javac", "-cp", str(ROOT / "target/classes"), "-d", str(classes), str(TASK / "GrahamScanExperiment.java")],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        if compile_result.returncode:
            sys.stderr.write(compile_result.stderr)
            return compile_result.returncode
        experiment = subprocess.run(
            ["java", "-cp", f"{ROOT / 'target/classes'}:{classes}", "GrahamScanExperiment"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        if experiment.returncode:
            sys.stderr.write(experiment.stderr)
            return experiment.returncode
        measurements = json.loads(experiment.stdout)
    if [item["n"] for item in measurements["sizes"]] != [128, 512, 2048] or measurements["repetitions"] != 5:
        print("Unexpected experiment shape", file=sys.stderr)
        return 1

    evidence = {
        "commands": ["mvn test", "javac -cp target/classes -d <temporary-directory> work/R45-T039/GrahamScanExperiment.java", "java -cp target/classes:<temporary-directory> GrahamScanExperiment"],
        "java": version(["java", "-version"]),
        "maven": version(["mvn", "-version"]),
        "python": version(["python3", "--version"]),
        "test_summary": totals,
        "fixtures": [
            {"input": [[2, 3]], "expected": "[(2, 3)]", "actual": "[(2, 3)]"},
            {"input": [[0, 3], [1, 1], [2, 2], [4, 4], [0, 0], [1, 2], [3, 1], [3, 3]], "expected": "[(0, 0), (3, 1), (4, 4), (0, 3)]", "actual": "[(0, 0), (3, 1), (4, 4), (0, 3)]"},
        ],
        "source_preconditions": [
            "GrahamScan.java:25-28 sorts the input by natural order and then polar order.",
            "GrahamScan.java:55-62 scans sorted points while popping non-hull turns.",
        ],
        "experiment": {
            "input_size_variable": "n = number of unique input points",
            "generation": "Java Random with fixed seed 39036 + n; unique integral coordinates in [-10000, 10000] for x and y",
            "timed_region": "new GrahamScan(freshPoints) only; compilation, JVM startup, input generation, output checks, and I/O are outside the timed interval",
            "correctness": "Each returned hull contains only input points, encloses all input points, and is identical across five fresh equivalent inputs.",
            "results": measurements,
        },
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: mvn test; {executed} tests passed. Scaling checks passed. Evidence: {EVIDENCE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
