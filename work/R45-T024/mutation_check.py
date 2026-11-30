#!/usr/bin/env python3
"""Require a green baseline, then detect a touching-endpoint mutant in a temporary copy."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Actual repository root")
    args = parser.parse_args()
    evidence = Path(__file__).resolve().parent
    root = (args.repo or evidence.parents[1]).resolve()
    # A missing compiler, missing checkout, or broken baseline cannot count as a killed mutant.
    baseline = subprocess.run([sys.executable, str(evidence / "check.py"), "--repo", str(root)], check=False)
    outcome = {"mutation": "activities[i][1] >= lastEndTime -> activities[i][1] > lastEndTime", "status": "blocked", "baseline_exit_code": baseline.returncode}
    if baseline.returncode != 0:
        print("BLOCKED: baseline was not verified; mutation check did not run.")
        (evidence / "mutation-result.json").write_text(json.dumps(outcome, indent=2) + "\n")
        return baseline.returncode

    with tempfile.TemporaryDirectory(prefix="kaashvi-r45-t024-") as temporary:
        copied = Path(temporary) / "Java"
        shutil.copytree(root, copied, ignore=shutil.ignore_patterns(".git", "target", "work", "node_modules"))
        source = copied / "src/main/java/com/thealgorithms/greedyalgorithms/ActivitySelection.java"
        original = source.read_text()
        old = "activities[i][1] >= lastEndTime"
        if original.count(old) != 1:
            raise RuntimeError("Expected exactly one endpoint comparison; source differs from the reviewed fixture.")
        source.write_text(original.replace(old, "activities[i][1] > lastEndTime"))
        name = "com.thealgorithms.greedyalgorithms.ActivitySelectionInvariantTest"
        command = ["mvn", "-B", "-ntp", f"-Dtest={name}", "-DfailIfNoTests=true", "test"]
        env = os.environ.copy()
        homebrew_jdk21 = Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")
        if "JAVA_HOME" not in env and homebrew_jdk21.is_dir():
            env["JAVA_HOME"] = str(homebrew_jdk21)
            env["PATH"] = f"/opt/homebrew/opt/openjdk@21/bin:{env.get('PATH', '')}"
        print("Temporary-copy command:", " ".join(command), flush=True)
        process = subprocess.run(command, cwd=copied, env=env, check=False)
        report = copied / "target/surefire-reports" / f"TEST-{name}.xml"
        if report.is_file():
            suite = ET.parse(report).getroot()
            counts = {key: int(suite.get(key, "0")) for key in ("tests", "failures", "errors", "skipped")}
            outcome.update(counts)
            outcome["detected"] = process.returncode != 0 and counts["tests"] > 0 and counts["failures"] > 0 and counts["errors"] == 0 and counts["skipped"] == 0
        else:
            outcome["detected"] = False
        outcome["status"] = "passed" if outcome["detected"] else "failed"
        outcome["mutant_maven_exit_code"] = process.returncode
        outcome["small_readable_witness"] = {"starts": [0, 0, 2], "ends": [2, 2, 3], "expected": [0, 2], "mutant_expected_by_inspection": [0]}
    (evidence / "mutation-result.json").write_text(json.dumps(outcome, indent=2) + "\n")
    print(json.dumps(outcome, indent=2))
    return 0 if outcome["detected"] else 1


if __name__ == "__main__":
    sys.exit(main())
