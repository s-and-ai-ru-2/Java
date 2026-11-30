# R45-T015: controlled-state tests for HowManyTimesRotated

Base: S-AI-Projects fork (`s-and-ai-ru-2/Java`), compare branch `R45-T015`. Not for upstream.

## What changed
- New `HowManyTimesRotatedIsolationTest` (JUnit 5) in `src/test/java/com/thealgorithms/searches/`.
  Separate from any existing `HowManyTimesRotatedTest`. No change to the implementation or its interface.

## State control
- `rotated(int[])` has no external dependency; tests run the fixture twice on fresh copies, then another valid input,
  then the fixture again, and check the input array is unchanged.
- `main` depends on stdin/stdout only; the test injects `System.in`, captures `System.out`, restores both.
- No dependency parameter was introduced, so there is no default to preserve.

## Fixtures (literal inputs, hand-calculated expected values, see work/R45-T015/README.md)
[3,1,2] -> 1 (smallest valid), [11,12,15,18,2,5,6,8] -> 4 (ordinary), [6,7,1,2,3,4,5] -> 2 (interleaved input).
Each precondition is tied to a source line in `preconditions.csv`.

## Findings
Length-1 input throws, sorted arrays and some rotations never terminate, and the comment's `[15,17,2,3,5] -> 3`
disagrees with the code (returns 2). Shown by skipped-by-default `defect*` tests; not fixed here (out of scope).

## Checks
Command: <paste work/R45-T015/actual_command.txt>   Tests run: <paste tests_run from results.json>
Mutation check: changing `return mid;` to `return mid + 1;` in a temporary copy makes the tests fail.

Remove `work/R45-T015/` before any later upstream branch.
