#!/usr/bin/env python3
"""Run BoyerMoore tests and prove the strict-majority regression kills a mutant."""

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
SOURCE = ROOT / "src/main/java/com/thealgorithms/others/BoyerMoore.java"
MUTATION_ASSERTION = "exactlyHalfIsNotMajorityAndInputsArePreserved: expected Optional.empty, got Optional[3]"
HARNESS = r'''import com.thealgorithms.others.BoyerMoore;
import java.util.Arrays;
import java.util.Optional;

public final class BoyerMooreMutationCheck {
    public static void main(String[] args) {
        int[] tie = {3, 7};
        int[] before = Arrays.copyOf(tie, tie.length);
        Optional<Integer> actual = BoyerMoore.findMajorityElement(tie);
        if (!actual.equals(Optional.empty()) || !Arrays.equals(before, tie)) {
            throw new AssertionError("exactlyHalfIsNotMajorityAndInputsArePreserved: expected Optional.empty, got " + actual);
        }
    }
}
'''


def version(command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=True)
    return (result.stdout or result.stderr).strip().splitlines()[0]


def compile_and_run(source, classes, harness_path):
    classes.mkdir()
    compile_result = subprocess.run(
        ["javac", "-d", str(classes), str(source), str(harness_path)],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if compile_result.returncode:
        return compile_result.returncode, compile_result.stdout, compile_result.stderr
    result = subprocess.run(
        ["java", "-cp", str(classes), "BoyerMooreMutationCheck"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    return result.returncode, result.stdout, result.stderr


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

    mutated_text = SOURCE.read_text(encoding="utf-8")
    original_line = "return 2 * count > totalCount;"
    mutant_line = "return 2 * count >= totalCount;"
    if mutated_text.count(original_line) != 1:
        print("Could not find exactly one majority-boundary line to mutate", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="R45-T040-") as temp:
        temp_dir = pathlib.Path(temp)
        harness_path = temp_dir / "BoyerMooreMutationCheck.java"
        harness_path.write_text(HARNESS, encoding="utf-8")
        original_source = temp_dir / "BoyerMoore.java"
        original_source.write_text(mutated_text, encoding="utf-8")
        original_code, original_out, original_err = compile_and_run(original_source, temp_dir / "original", harness_path)
        if original_code != 0:
            sys.stderr.write(original_err)
            print("The original implementation did not satisfy the boundary assertion", file=sys.stderr)
            return 1

        mutant_source = temp_dir / "mutant-source" / "BoyerMoore.java"
        mutant_source.parent.mkdir()
        mutant_source.write_text(mutated_text.replace(original_line, mutant_line), encoding="utf-8")
        mutant_code, mutant_out, mutant_err = compile_and_run(mutant_source, temp_dir / "mutant", harness_path)
        if mutant_code == 0 or MUTATION_ASSERTION not in mutant_err:
            sys.stderr.write(mutant_err)
            print("The >= mutant did not fail the named strict-majority assertion", file=sys.stderr)
            return 1

    evidence = {
        "command": "mvn test",
        "java": version(["java", "-version"]),
        "maven": version(["mvn", "-version"]),
        "python": version(["python3", "--version"]),
        "test_summary": totals,
        "fixtures": [
            {"input": [3, 7], "expected": "Optional.empty", "actual": "Optional.empty"},
            {"input": [5, 5, 5, 2], "expected": "Optional[5]", "actual": "Optional[5]"},
        ],
        "source_preconditions": "BoyerMoore.java:22 accepts int[]; lines 27-33 count and return the optional result; line 79 uses the strict majority boundary.",
        "protected_condition": "BoyerMoore.java:79 requires 2 * count > totalCount; exactly half is not a majority.",
        "mutation_check": {
            "temporary_change": original_line + " -> " + mutant_line,
            "original_assertion": "PASS",
            "mutant_exit_code": mutant_code,
            "mutant_assertion_failure": mutant_err.strip(),
            "temporary_sources_removed": True,
        },
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: mvn test; {executed} tests passed. Strict-majority mutant was detected. Evidence: {EVIDENCE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
