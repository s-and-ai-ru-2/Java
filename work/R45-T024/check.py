#!/usr/bin/env python3
"""Run this task's JUnit classes in a real repository; never accept skipped tests."""

import argparse
import datetime
import json
import os
import platform
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

TASK = "R45-T024"
NEW_CLASS = "com.thealgorithms.greedyalgorithms.ActivitySelectionInvariantTest"
EXISTING_CLASS = "com.thealgorithms.greedyalgorithms.ActivitySelectionTest"
MIN_NEW_TESTS = 131
CONTRACT_LINES = "Pinned ActivitySelection.java:28 requires nonnull starts;39-40 requires an end per start;51 requires nonempty starts;18-20 defines valid activities. Generated domain: equal-length arrays, 1..8 positive-duration activities; starts -4..15, durations 1..6. Ordering:45 stable sort;59 touching endpoints allowed."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Actual repository root, if this package is still outside the checkout")
    args = parser.parse_args()
    evidence = Path(__file__).resolve().parent
    root = (args.repo or evidence.parents[1]).resolve()
    log = []
    result = {
        "task": TASK,
        "repository_root": str(root),
        "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "blocked",
        "tests_executed": 0,
        "tool_versions": {"python": platform.python_version()},
    }

    def say(message):
        print(message, flush=True)
        log.append(message)

    env = os.environ.copy()
    homebrew_jdk21 = Path("/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home")
    if "JAVA_HOME" not in env and homebrew_jdk21.is_dir():
        env["JAVA_HOME"] = str(homebrew_jdk21)
        env["PATH"] = f"/opt/homebrew/opt/openjdk@21/bin:{env.get('PATH', '')}"

    def run(command):
        say("$ " + " ".join(command))
        try:
            process = subprocess.run(command, cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
            item = {"exit_code": process.returncode, "output": process.stdout}
        except OSError as error:
            item = {"exit_code": 127, "output": str(error)}
        say(item["output"].rstrip())
        return item

    def finish(code):
        result["exit_code"] = code
        (evidence / "actual-results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        (evidence / "verification.log").write_text("\n".join(log) + "\n", encoding="utf-8")
        return code

    say(f"Task: {TASK}; Python: {platform.python_version()}; root: {root}")
    say(CONTRACT_LINES)
    java = run(["java", "-version"])
    maven = run(["mvn", "-version"])
    result["tool_versions"].update(java=java, maven=maven)
    command = ["mvn", "-B", "-ntp", f"-Dtest={NEW_CLASS},{EXISTING_CLASS}", "-DfailIfNoTests=true", "test"]
    result["test_command"] = command
    blockers = []
    if not (root / "pom.xml").is_file():
        blockers.append("No pom.xml: this directory is a review package, not the assignment checkout.")
    source = root / "src/test/java" / (NEW_CLASS.replace(".", "/") + ".java")
    if not source.is_file():
        blockers.append("The new JUnit source is not installed in the selected repository.")
    if java["exit_code"] != 0 or not re.search(r'(?:version\s+"?|openjdk\s+)21(?:[.\s"])', java["output"]):
        blockers.append("JDK 21 is unavailable to the runner.")
    if maven["exit_code"] != 0:
        blockers.append("Maven is unavailable or cannot start.")
    elif not re.search(r"Java version:\s*21(?:[.,\s])", maven["output"]):
        blockers.append("Maven is not using Java 21.")
    if blockers:
        result["blockers"] = blockers
        for blocker in blockers:
            say("BLOCKED: " + blocker)
        say("No JUnit tests ran. This is not a passing verification.")
        return finish(2)

    reports = root / "target/surefire-reports"
    classes = (NEW_CLASS, EXISTING_CLASS)
    previous = {}
    for name in classes:
        path = reports / f"TEST-{name}.xml"
        previous[name] = path.stat().st_mtime_ns if path.exists() else None
    execution = run(command)
    result["maven_exit_code"] = execution["exit_code"]
    result["suites"] = []
    problems = []
    for name in classes:
        path = reports / f"TEST-{name}.xml"
        if not path.is_file() or path.stat().st_mtime_ns == previous[name]:
            problems.append(f"No fresh Surefire report for {name}.")
            continue
        try:
            suite = ET.parse(path).getroot()
            counts = {key: int(suite.get(key, "0")) for key in ("tests", "failures", "errors", "skipped")}
            result["suites"].append({"name": name, **counts})
            result["tests_executed"] += counts["tests"] - counts["skipped"]
            say(f"{name}: {counts}")
            minimum = MIN_NEW_TESTS if name == NEW_CLASS else 1
            if counts["tests"] < minimum or any(counts[key] for key in ("failures", "errors", "skipped")):
                problems.append(f"Expected at least {minimum} tests and zero failures, errors, or skips in {name}.")
            for failure in suite.iter():
                if failure.tag in ("failure", "error", "skipped"):
                    say(ET.tostring(failure, encoding="unicode")[:8000])
        except (ET.ParseError, ValueError, OSError) as error:
            problems.append(f"Unreadable report {path}: {error}")
    if execution["exit_code"] != 0:
        problems.append(f"Maven failed with exit {execution['exit_code']}.")
    result["problems"] = problems
    result["status"] = "failed" if problems else "passed"
    for problem in problems:
        say("FAIL: " + problem)
    say(f"{result['status'].upper()}: {result['tests_executed']} tests executed.")
    return finish(max(1, execution["exit_code"]) if problems else 0)


if __name__ == "__main__":
    sys.exit(main())
