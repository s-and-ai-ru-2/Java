#!/usr/bin/env python3
import re
import subprocess
import sys

command = ["mvn", "-Djacoco.skip=true", "-Dtest=CombinationTest", "test"]
print("Running:", " ".join(command), flush=True)

try:
    result = subprocess.run(
        command,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=180,
    )
except subprocess.TimeoutExpired as error:
    print(error.stdout or "")
    print("FAIL: Maven timed out.")
    sys.exit(1)

print(result.stdout)

summaries = re.findall(
    r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)",
    result.stdout,
)

if result.returncode != 0 or not summaries:
    print("FAIL: Maven failed or no test summary was found.")
    sys.exit(1)

tests, failures, errors, skipped = map(int, summaries[-1])

if tests == 0 or failures or errors:
    print("FAIL: Test verification did not pass.")
    sys.exit(1)

print(f"PASS: {tests} tests, {failures} failures, {errors} errors, {skipped} skipped.")
