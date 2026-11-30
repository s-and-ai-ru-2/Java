#!/usr/bin/env bash
# Offline, CPU-only check. Exits non-zero on any failure.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
EV="$ROOT/work/R42-T031"
cd "$ROOT"
{ python3 --version; echo "unittest: stdlib"; echo "platform: $(uname -sr)"; } > "$EV/tool_versions.txt" 2>&1
cp course-labs/r42-t031/fixture.json "$EV/input_fixture.json"
cp course-labs/r42-t031/expected_results.json "$EV/expected_results.json"

python3 -m unittest discover -s course-labs/r42-t031 -p "test_*.py" > "$EV/test_output.txt" 2>&1
RC=$?
cat "$EV/test_output.txt"
N=$(grep -oE "^Ran [0-9]+" "$EV/test_output.txt" | awk '{print $2}')
if [ $RC -ne 0 ] || [ -z "$N" ] || [ "$N" -le 0 ]; then echo "CHECK FAILED (rc=$RC, tests=${N:-none})"; exit 1; fi
python3 course-labs/r42-t031/pipeline.py > "$EV/actual_pipeline_output.txt" 2>&1 || exit 1
python3 work/R42-T031/compare_expected_actual.py || exit 1

# Deliberate-failure check: change an expected value in a temp copy; tests MUST fail.
TMP="$(mktemp -d)"; cp course-labs/r42-t031/* "$TMP/"
sed -i 's/"fixture_record_count": 6/"fixture_record_count": 7/' "$TMP/expected_results.json"
python3 -m unittest discover -s "$TMP" -p "test_*.py" > "$EV/mutation_output.txt" 2>&1
MRC=$?
rm -rf "$TMP"
if [ $MRC -eq 0 ]; then echo "CHECK FAILED: mutated expectation still passed"; exit 1; fi
cat > "$EV/summary.txt" <<EOT
R42-T031 evidence (SYNTHETIC fixture; pipeline verification only)
tests run: $N, real run exit code: $RC (expected 0)
deliberately-changed expectation exit code: $MRC (expected non-zero)
expected vs actual: see expected_results.json, test_output.txt, actual_pipeline_output.txt, mutation_output.txt
EOT
cat "$EV/summary.txt"
