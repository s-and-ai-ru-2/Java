from pathlib import Path
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work" / "R45-T032"
REPORTS = ROOT / "target" / "surefire-reports"

WORK.mkdir(parents=True, exist_ok=True)


def run_command(command):
    return subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


# Record tool versions.
version_commands = [
    ["java", "-version"],
    ["mvn", "-version"],
    ["python3", "--version"],
]

version_log = []

for command in version_commands:
    result = run_command(command)
    version_log.append("$ " + " ".join(command))
    version_log.append(result.stdout)

    if result.returncode != 0:
        (WORK / "tool_versions.txt").write_text(
            "\n".join(version_log)
        )
        print(result.stdout)
        sys.exit(result.returncode)

(WORK / "tool_versions.txt").write_text(
    "\n".join(version_log)
)

# Ensure Maven is using JDK 21.
maven_version = version_log[3]

if "Java version: 21" not in maven_version:
    print("ERROR: Maven must use JDK 21.")
    sys.exit(1)

# Run the required native Maven check.
command = ["mvn", "test"]
print("Running: mvn test")

start_time = time.time()
result = run_command(command)

(WORK / "maven-output.txt").write_text(result.stdout)
print(result.stdout)

# Read fresh Surefire XML reports.
total_tests = 0
total_failures = 0
total_errors = 0
total_skipped = 0
matrix_tests = 0

if REPORTS.exists():
    for report in REPORTS.glob("TEST-*.xml"):
        if report.stat().st_mtime < start_time - 1:
            continue

        root = ET.parse(report).getroot()

        tests = int(root.attrib.get("tests", 0))
        failures = int(root.attrib.get("failures", 0))
        errors = int(root.attrib.get("errors", 0))
        skipped = int(root.attrib.get("skipped", 0))

        total_tests += tests
        total_failures += failures
        total_errors += errors
        total_skipped += skipped

        if root.attrib.get("name") == (
            "com.thealgorithms.matrix.matrixexponentiation.FibonacciTest"
        ):
            matrix_tests += tests

summary = f"""
Command: mvn test
Maven exit code: {result.returncode}
Total tests: {total_tests}
Failures: {total_failures}
Errors: {total_errors}
Skipped: {total_skipped}
Matrix Fibonacci tests: {matrix_tests}
"""

(WORK / "results.txt").write_text(summary)

print(summary)

if result.returncode != 0:
    print("CHECK FAILED: Maven returned a non-zero exit code.")
    sys.exit(result.returncode)

if total_tests == 0 or matrix_tests < 7:
    print("CHECK FAILED: Expected test reports were not found.")
    sys.exit(1)

if total_failures or total_errors:
    print("CHECK FAILED: One or more tests failed.")
    sys.exit(1)

print("CHECK PASSED")