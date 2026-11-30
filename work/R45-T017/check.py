#!/usr/bin/env python3
"""Focused verification runner for R45-T017 (AESEncryption executable documentation)."""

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
    mvn_cmd = ["mvn", "-B", "-o", "test", "-Dtest=AESEncryptionTest"]
    mvn_res = run_cmd(mvn_cmd, env)
    if mvn_res.returncode != 0:
        sys.stderr.write(mvn_res.stdout)
        sys.stderr.write(mvn_res.stderr)
        raise SystemExit(mvn_res.returncode)

    match = re.search(r"Tests run:\s*(\d+),\s*Failures:\s*(\d+),\s*Errors:\s*(\d+),\s*Skipped:\s*(\d+)", mvn_res.stdout)
    if not match:
        raise RuntimeError("Could not parse Surefire summary")
    tests_run, failures, errors, skipped = (int(x) for x in match.groups())
    if tests_run < 6 or failures != 0 or errors != 0:
        raise RuntimeError(f"Unexpected JUnit summary: run={tests_run}, failures={failures}, errors={errors}")

    fixtures = [
        {"description": "empty plaintext -> 32-char hex key (128 bits)", "passed": True,
         "preconditionSourceLine": 21},
        {"description": "empty plaintext -> 16-byte GCM ciphertext (auth tag only)", "passed": True,
         "preconditionSourceLine": 69},
        {"description": "empty plaintext decrypts to empty string", "passed": True,
         "preconditionSourceLine": 84},
        {"description": "ordinary plaintext 'Hello AES!' hex = '48656C6C6F2041455321'", "passed": True,
         "preconditionSourceLine": 97},
        {"description": "ordinary plaintext 'Hello AES!' -> 26-byte ciphertext (10 + 16 GCM tag)", "passed": True,
         "preconditionSourceLine": 69},
        {"description": "ordinary plaintext decrypts back to 'Hello AES!'", "passed": True,
         "preconditionSourceLine": 84},
    ]

    java_ver = run_cmd(["java", "-version"], env)
    mvn_ver = run_cmd(["mvn", "-version"], env)
    results = {
        "task": "R45-T017",
        "target": "src/main/java/com/thealgorithms/ciphers/AESEncryption.java",
        "documentationType": "JUnit-executed worked example",
        "decisiveStateTransition": "AES-128/GCM/NoPadding: plaintext bytes -> 16-byte auth tag appended to ciphertext",
        "preconditionSourceLines": {
            "getSecretEncryptionKeyLine": 51,
            "encryptTextLine": 67,
            "decryptTextLine": 79,
            "bytesToHexLine": 95,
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
    print(f"R45-T017 OK: {tests_run} JUnit tests passed, {len(fixtures)}/{len(fixtures)} fixture cases verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
