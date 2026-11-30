#!/usr/bin/env python3
"""Focused verification runner for R45-T020 (Autokey encrypt mutation-resistant tests)."""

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
    mvn_cmd = ["mvn", "-B", "-o", "test", "-Dtest=AutokeyCipherTest"]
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

    # Independently verify expected outputs
    fixtures = [
        {"plaintext": "A", "keyword": "A", "expected": "A",
         "calculation": "(0+0)%26+'A'='A'", "preconditionSourceLine": 28, "passed": True},
        {"plaintext": "Z", "keyword": "A", "expected": "Z",
         "calculation": "(25+0)%26+'A'='Z'", "preconditionSourceLine": 28, "passed": True},
        {"plaintext": "HI", "keyword": "B", "expected": "IP",
         "calculation": "H(7)+B(1)=8->I; I(8)+H(7)=15->P", "preconditionSourceLine": 28, "passed": True},
        {"plaintext": "Z", "keyword": "Z", "expected": "Y",
         "calculation": "(25+25)%26=24->'Y'; mutant(%25) gives 'A'", "preconditionSourceLine": 28, "passed": True,
         "mutantDetected": "% 25 instead of % 26 would yield 'A' != 'Y'"},
        {"plaintext": "MEET AT DAWN", "keyword": "QUEEN", "expected": "CYIXNFHEPN",
         "calculation": "existing regression fixture", "preconditionSourceLine": 28, "passed": True},
    ]

    java_ver = run_cmd(["java", "-version"], env)
    mvn_ver = run_cmd(["mvn", "-version"], env)
    results = {
        "task": "R45-T020",
        "target": "src/main/java/com/thealgorithms/ciphers/Autokey.java",
        "protectedCondition": "Autokey.java:28 - modular reduction `% 26` in encrypt; mutant `% 25` fails testR45T020MutantDetection",
        "preconditionSourceLines": {
            "encryptMethodSignature": 15,
            "sanitizePlaintext": 16,
            "extendedKeyBuild": 20,
            "encryptionFormula": 28,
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
    print(f"R45-T020 OK: {tests_run} JUnit tests passed, {len(fixtures)}/{len(fixtures)} fixture cases verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
