# R45-T034 — Combination Property Tests

## Target
src/main/java/com/thealgorithms/backtracking/Combination.java

## Test file
src/test/java/com/thealgorithms/backtracking/CombinationTest.java

## Contract observations
- Returns List<TreeSet<T>>.
- n == 0 returns an empty list.
- Negative n throws IllegalArgumentException.
- The input array is cloned before sorting.
- Each result is a TreeSet.
- Results are generated through sorted traversal.

## Literal fixtures
Input: [7], n = 1
Expected: [{7}]

Input: [3, 1, 2], n = 2
Expected: [{1, 2}, {1, 3}, {2, 3}]

## Property checks
- 100 deterministic generated cases using seed 45034.
- Independently generated expected combinations.
- Result ordering and contents.
- Original input remains unchanged.
- Equivalent fresh inputs produce equivalent results.
- Combination length greater than input length returns an empty list.

## Focused verification
Command: mvn -Dtest=CombinationTest test
Result: 9 tests, 0 failures, 0 errors, 0 skipped.

Runner: `python3 work/R45-T034/check.py`
Result: 9 tests passed, 0 failures, 0 errors, 0 skipped.
JaCoCo skipped using `-Djacoco.skip=true`.

## Full Maven verification

Command: `mvn clean -Djacoco.skip=true test`

Result: BUILD SUCCESS
Tests run: 10,270
Failures: 0
Errors: 0
Skipped: 0

Environment: OpenJDK 21.0.13.1, Apache Maven 3.10.2, macOS 27.2.1 (aarch64).
JaCoCo report generation was skipped using `-Djacoco.skip=true`.

## Source line references

In `src/main/java/com/thealgorithms/backtracking/Combination.java`:

- Lines 23–25: Method signature and negative combination-length exception.
- Lines 28–30: Zero-length combination returns an empty list.
- Lines 31–32: Input array is cloned and sorted.
- Lines 34–36: Result uses `List<TreeSet<T>>` and returns the generated combinations.
- Lines 48–64: Backtracking logic; each result is copied into a new TreeSet.

## Mutation check

Temporarily replaced `T[] array = arr.clone();` with `T[] array = arr;`.
The focused tests detected the input mutation:
- Ordinary fixture failed its input-preservation assertion.
- Deterministic generated-case test failed its input-preservation assertion.

The original implementation was restored immediately.
After restoration: `python3 work/R45-T034/check.py` passed with 9 tests, 0 failures, 0 errors, and 0 skipped.
