import re
import subprocess
import sys

command = [
    "mvn",
    "-Djacoco.skip=true",
    "-Dtest=FindMinRecursionTest",
    "test",
]

result = subprocess.run(
    command,
    text=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
)
print(result.stdout)

if result.returncode != 0:
    sys.exit(result.returncode)

summaries = re.findall(
    r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)",
    result.stdout,
)

if not summaries:
    print("ERROR: No test summary found.")
    sys.exit(1)

tests, failures, errors, skipped = map(int, summaries[-1])

print(f"\\nFocused test totals: {tests} run, {failures} failures, "
      f"{errors} errors, {skipped} skipped.")

if tests == 0 or failures or errors:
    sys.exit(1)
