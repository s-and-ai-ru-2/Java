# R45-T025 — PrimMST.minKey — issue #50

Kaashvi Saini, 2601010424, D Lab 1. Working fork: Kaashviw3spaces/Java.
Status: completed and verified locally on branch `student/2601010424/R45-T025` (unpushed).
Base: `master` at `54d056dd35619d94e2d5c85c6d55c36bc3ca6841`.

## Contract, External Dependencies & Preconditions

`PrimMST.minKey(int[] key, Boolean[] mstSet)` is package-private and returns an `int` index into the fixed five-vertex graph (`V = 5`). Same-package tests call it directly without changing the public interface.

**External state / dependencies**: None. `minKey` reads only its two array arguments and the immutable `private static final int V = 5`, mutates neither array, and has no time, randomness, network, filesystem, GUI, account, or mutable instance dependencies. The source change adds explanatory Javadoc only; no dependency seam parameter is needed.

| Requirement | Pinned source before documentation changes |
| --- | --- |
| At least five entries in each nonnull array | Line 10 (`V = 5`); accesses at lines 18–19 |
| First five `Boolean` entries must be nonnull | Line 19 unboxing `!mstSet[v]` |
| Return first smallest unselected finite-key index | Lines 18–21 strict `<` comparison and ascending scan |
| Return `-1` when none qualifies (including all `MAX_VALUE`) | Lines 15–16 initialization and line 19 strict `<` comparison |

## Fixtures, Expected Results, and Actual Results

| Literal `key` | Included `mstSet` | Expected index | Actual Java result |
| --- | --- | --- | --- |
| `[8,7,6,5,4]` | `[T,T,T,T,F]` | `4` | Passed (`smallestSupportedArraysCanHaveOneRemainingCandidate`) |
| `[10,3,7,1,5]` | `[F,F,F,T,F]` | `1` | Passed (`ordinaryInputIgnoresTheSmallerAlreadySelectedKey`) |
| `[10,3,7,1,5]` × 2 (fresh instances) | `[F,F,F,T,F]` | `1`, `1` | Passed (`sameFixtureTwiceWithFreshStateHasTheSameLiteralResult`) |
| `[10,3,7,1,5]` → `[0,8,6,4,2]` → `[10,3,7,1,5]` (same instance) | `[F,F,F,T,F]` → `[T,F,F,F,F]` → `[F,F,F,T,F]` | `1`, `4`, `1` | Passed (`anotherInputCannotAffectALaterCallOnTheSameInstance`) |
| `[4,2,2,9,8]` | `[F,F,F,F,F]` | `1` | Passed (`equalMinimumKeysChooseTheFirstUnselectedIndex`) |
| `[1,2,3,4,5]` | `[T,T,T,T,T]` | `-1` | Passed (`allSelectedVerticesReturnTheExistingSentinel`) |
| `[MAX,MAX,MAX,MAX,MAX]` | `[F,F,F,F,F]` | `-1` | Passed (`infiniteKeysWithoutAFiniteCandidateReturnTheExistingSentinel`) |
| `[0,-1,MIN,3,4]` | `[F,F,F,F,F]` | `2` | Passed (`minimumIntegerKeyIsAValidCandidate`) |

## Verification Commands & Results

```sh
python3 work/R45-T025/check.py
mvn test
mvn checkstyle:check
```

- **Tool versions**: OpenJDK `21.0.13.1`, Apache Maven `3.10.2`, Python `3.15.0`.
- **Focused check (`python3 work/R45-T025/check.py`)**: Passed (`exit_code: 0`, `tests_executed: 12` — `PrimMSTMinKeyRepeatabilityTest`: 8/8 passed, `PrimMSTTest`: 4/4 passed, 0 failures, 0 errors, 0 skips). See `actual-results.json` and `verification.log`.
- **Full Maven suite (`mvn -B -ntp test`)**: Passed (`Tests run: 10274, Failures: 0, Errors: 0, Skipped: 0`).
- **Checkstyle / SpotBugs / PMD (`mvn -B -ntp checkstyle:check spotbugs:check pmd:check`)**: Passed (`0` violations/bugs).
- **Implementation defects found**: None.
