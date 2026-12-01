# R45-T035 — FindMinRecursion evidence

## Source inspection
- Target: src/main/java/com/thealgorithms/maths/FindMinRecursion.java
- Lines 17–20: recursive method accepts an array and bounds; empty arrays throw IllegalArgumentException.
- Lines 21–22: single-element base case returns that element.
- Lines 25–30: recursively calculates the minimum and returns Math.min(leftMin, rightMin).
- Lines 39–40: whole-array overload delegates to the recursive method.
- The method reads the input array and does not modify it.
- External dependencies: none. No clock, random generator, network, UI, or other external state.
- Implementation change: none needed; the function is already deterministic and pure.

## Test fixtures and expected results
Expected values were calculated directly from the literal input arrays.

| Fixture | Input | Expected minimum |
|---|---|---:|
| Smallest valid | {3} | 3 |
| Ordinary | {8, 3, 6, 2, 9} | 2 |

## Regression checks
- Smallest valid input is called twice; its array is checked for unchanged contents.
- Ordinary input is called twice; its array is checked for unchanged contents.
- The ordinary input is called again after a different valid input to check input isolation.
- Existing empty-input exception test is retained.

## Test execution
- Focused command: python3 work/R45-T035/check.py
- Maven command used by runner: mvn -Djacoco.skip=true -Dtest=FindMinRecursionTest test
- Result: 9 tests run, 0 failures, 0 errors, 0 skipped.
- Build result: BUILD SUCCESS.
- JaCoCo was skipped using -Djacoco.skip=true.

## Full project test suite
- Command: `mvn clean -Djacoco.skip=true test`
- Result: 10,269 tests run, 0 failures, 0 errors, 0 skipped.
- Build result: BUILD SUCCESS.
- Total time: 33.061 seconds.
- JaCoCo was skipped using `-Djacoco.skip=true`.
