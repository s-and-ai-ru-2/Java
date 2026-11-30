#!/usr/bin/env python3
"""Runner for R45-T013. Run from anywhere inside the repo: python3 work/R45-T013/check.py
Exits non-zero if: source preconditions are missing, mvn test fails, zero tests ran, or actual != expected."""
import json, pathlib, re, subprocess, sys, shutil, xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = ROOT / "work" / "R45-T013"
SRC = ROOT / "src/main/java/com/thealgorithms/scheduling/FairShareScheduling.java"
TEST = "FairShareSchedulingAddWeightReferenceTest"
fail = lambda m: sys.exit(f"FAIL: {m}")

def sh(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)

# 1. source preconditions, with the actual line number of each
if not SRC.exists(): fail(f"{SRC} missing")
lines = SRC.read_text().splitlines()
need = {
  "addWeight definition": r"void\s+addWeight\s*\(\s*int\s+\w+\s*\)",
  "totalWeight accumulates (+=)": r"totalWeight\s*\+=",
  "totalWeight starts at 0": r"totalWeight\s*=\s*0",
  "allocatedResources starts at 0": r"allocatedResources\s*=\s*0",
}
found = {}
for name, pat in need.items():
    hit = next((i + 1 for i, l in enumerate(lines) if re.search(pat, l)), None)
    if hit is None: fail(f"precondition not found in source: {name}")
    found[name] = hit
    print(f"precondition '{name}': {SRC.name} line {hit}: {lines[hit-1].strip()}")

# 2. tool versions
versions = {}
for k, cmd in {"java": ["java", "-version"], "mvn": ["mvn", "-version"], "python": [sys.executable, "--version"]}.items():
    if shutil.which(cmd[0]) is None: fail(f"{cmd[0]} not installed")
    versions[k] = sh(cmd)[1].strip()
(WORK / "tool_versions.txt").write_text("\n\n".join(f"[{k}]\n{v}" for k, v in versions.items()) + "\n")

# 3. native check
cmd = ["mvn", "-B", "test", f"-Dtest={TEST}"]
print("running:", " ".join(cmd))
rc, out = sh(cmd)
(WORK / "mvn_output.txt").write_text(out)
(WORK / "command.txt").write_text(" ".join(cmd) + "\n")
if rc != 0: print(out[-3000:]); fail(f"mvn test exited {rc}")
reports = list((ROOT / "target/surefire-reports").glob(f"TEST-*{TEST}.xml"))
if not reports: fail("no surefire report")
suite = ET.parse(reports[0]).getroot()
n, bad = int(suite.get("tests")), int(suite.get("failures")) + int(suite.get("errors"))
if n == 0: fail("zero tests executed")
if bad: fail(f"{bad} failing tests")
print(f"tests run: {n}, failures: 0")

# 4. independent re-comparison of saved actuals against the Python-computed table
exp = json.loads((WORK / "expected_table.json").read_text())["cases"]
actual = (ROOT / "target/addweight_actual.tsv").read_text().splitlines()[1:]
shutil.copy(ROOT / "target/addweight_actual.tsv", WORK / "actual_results.tsv")
if len(actual) != len(exp) or len(exp) < 20: fail("case count mismatch / fewer than 20 cases")
for e, a in zip(exp, actual):
    cols = a.split("\t")
    if (int(cols[2]), int(cols[3]), int(cols[4])) != (e["expected_totalWeight"],) * 3:
        fail(f"case {e['id']} {e['weights']}: expected {e['expected_totalWeight']}, got {cols[3:]}")
(WORK / "summary.json").write_text(json.dumps({"command": " ".join(cmd), "tests_run": n, "cases_compared": len(exp), "source_lines": found}, indent=2))
print(f"OK: {len(exp)} cases match; evidence saved in {WORK}")
