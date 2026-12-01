#!/usr/bin/env python3
import subprocess
import sys

command = ["mvn", "-Djacoco.skip=true", "test"]
print("Running:", " ".join(command), flush=True)

result = subprocess.run(command, check=False)

if result.returncode != 0:
    print("Verification FAILED.")
    sys.exit(result.returncode)

print("Verification PASSED.")
