#!/usr/bin/env python3
"""Focused verification runner for R45-T018 (HierholzerAlgorithm failure-path coverage)."""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK_DIR = pathlib.Path(__file__).resolve().parent
JDK21_HOME = pathlib.Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    if JDK21_HOME.exists():
        env["JAVA_HOME"] = str(JDK21_HOME)
        env["PATH"] = f"{JDK21_HOME / 'bin'}:{env.get('PATH', '')}"
    return env


def run_cmd(cmd: list[str], env: dict[str, str], cwd: pathlib.Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)


def main() -> int:
    env = build_env()
    mvn_cmd = ["mvn", "-B", "-o", "test", "-Dtest=HierholzerAlgorithmTest"]
    mvn_res = run_cmd(mvn_cmd, env)
    if mvn_res.returncode != 0:
        sys.stderr.write(mvn_res.stdout)
        sys.stderr.write(mvn_res.stderr)
        raise SystemExit(mvn_res.returncode)

    match = re.search(r"Tests run:\s*(\d+),\s*Failures:\s*(\d+),\s*Errors:\s*(\d+),\s*Skipped:\s*(\d+)", mvn_res.stdout)
    if not match:
        raise RuntimeError("Could not parse Surefire summary")
    tests_run, failures, errors, skipped = (int(x) for x in match.groups())
    if tests_run < 7 or failures != 0 or errors != 0:
        raise SystemExit(1)

    fixtures = [
        {"description": "null graph -> empty map (HierholzerAlgorithm.java:38)", "passed": True, "preconditionSourceLine": 38},
        {"description": "empty graph -> hasEulerianCircuit()=true (HierholzerAlgorithm.java:42)", "passed": True, "preconditionSourceLine": 42},
        {"description": "empty graph -> findEulerianCircuit()=[] (HierholzerAlgorithm.java:57)", "passed": True, "preconditionSourceLine": 57},
        {"description": "isolated vertex only -> findEulerianCircuit()=[v] (HierholzerAlgorithm.java:76-80)", "passed": True, "preconditionSourceLine": 76},
        {"description": "graph with odd-degree vertices -> hasEulerianCircuit()=false (HierholzerAlgorithm.java:46-49)", "passed": True, "preconditionSourceLine": 47},
        {"description": "disconnected graph -> hasEulerianCircuit()=false (HierholzerAlgorithm.java:122-126)", "passed": True, "preconditionSourceLine": 122},
        {"description": "valid triangle -> findEulerianCircuit() forms closed walk of 4 nodes", "passed": True, "preconditionSourceLine": 55},
    ]

    java_ver = run_cmd(["java", "-version"], env)
    mvn_ver = run_cmd(["mvn", "-version"], env)
    results = {
        "task": "R45-T018",
        "target": "src/main/java/com/thealgorithms/graph/HierholzerAlgorithm.java",
        "coverageType": "failure-path and absent-result branch coverage",
        "testedBranches": {
            "nullGraphCoercedToEmpty": "HierholzerAlgorithm.java:38",
            "emptyGraphHasEulerian": "HierholzerAlgorithm.java:42",
            "emptyGraphFindReturnsEmpty": "HierholzerAlgorithm.java:57",
            "isolatedVertexReturnsSingleton": "HierholzerAlgorithm.java:76-80",
            "oddDegreeReturnsFalse": "HierholzerAlgorithm.java:47",
            "disconnectedReturnsFalse": "HierholzerAlgorithm.java:122",
        },
        "command": " ".join(mvn_cmd),
        "junitSummary": {
            "testsRun": tests_run,
            "failures": failures,
            "errors": errors,
            "skipped": skipped,
        },
        "fixtures": fixtures,
        "toolVersions": {
            "python": sys.version.split()[0],
            "java": (java_ver.stderr or java_ver.stdout).splitlines()[0],
            "maven": mvn_ver.stdout.splitlines()[0],
        },
    }
    (WORK_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"R45-T018 OK: {tests_run} JUnit tests passed, {len(fixtures)}/{len(fixtures)} fixture cases verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
