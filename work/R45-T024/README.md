# R45-T024 — ActivitySelection — issue #49

Kaashvi Saini, 2601010424, D Lab 1. Working fork: Kaashviw3spaces/Java.
Status: completed and verified locally on branch `student/2601010424/R45-T024` (unpushed).
Base: `master` at `54d056dd35619d94e2d5c85c6d55c36bc3ca6841`.

## Contract, Preconditions & Approach

`ActivitySelection.activitySelection(int[] startTimes, int[] endTimes)` returns `ArrayList<Integer>` of original activity indices in ascending finish-time order, preserving input order on finish ties. Touching endpoints (`start >= lastEndTime`) are compatible. Input arrays are left unmodified. There are no time, randomness, network, account, or GUI dependencies.

Preconditions below cite the pinned baseline source before documentation additions:

| Precondition or domain choice | Establishing source line | Generator |
| --- | --- | --- |
| Nonnull `startTimes` | Line 28 (`startTimes.length`) | Allocated `int[]` |
| Nonnull `endTimes` and one end per start | Lines 39–40 index both arrays | Equal array lengths |
| At least one activity | Lines 51–52 read `activities[0]` | `1` through `8` activities |
| Valid scheduling intervals | Lines 18–20 define activities and overlap | Duration `1` through `6` |
| Bounded values avoid overflow assumptions | Line 45 comparator, line 59 comparison | Starts `-4`..`15`, ends at most `21` |

## Fixtures, Expected Results, and Actual Results

| `starts` | `ends` | Expected original indices | Actual Java result |
| --- | --- | --- | --- |
| `[1]` | `[2]` | `[0]` | Passed (`smallestSupportedInputSelectsItsOnlyActivity`) |
| `[5,1,3,2,8]` | `[7,2,5,4,9]` | `[1,3,0,4]` | Passed (`ordinaryUnsortedInputReturnsOriginalIndicesInSelectionOrder`) |
| `[0,1]` and `[0,0,2]` | `[1,2]` and `[2,2,3]` | `[0,1]` and `[0,2]` | Passed (`touchingEndpointsAndTiedFinishTimesHaveExplicitResults`) |
| 128 generated cases (`seed 2601010424L`) | 1..8 activities, durations 1..6 | Exhaustive subset oracle | Passed (`128/128`) |

## Verification Commands & Results

```sh
python3 work/R45-T024/check.py
python3 work/R45-T024/mutation_check.py
mvn test
mvn checkstyle:check
```

- **Tool versions**: OpenJDK `21.0.13.1`, Apache Maven `3.10.2`, Python `3.15.0`.
- **Focused check (`python3 work/R45-T024/check.py`)**: Passed (`exit_code: 0`, `tests_executed: 134` — `ActivitySelectionInvariantTest`: 131/131 passed, `ActivitySelectionTest`: 3/3 passed, 0 failures, 0 errors, 0 skips). See `actual-results.json` and `verification.log`.
- **Mutation check (`python3 work/R45-T024/mutation_check.py`)**: Passed (`detected: true`, `mutant_maven_exit_code: 1`, `tests: 131`, `failures: 53`, `errors: 0`, `skipped: 0`) when mutating `activities[i][1] >= lastEndTime` to `>` in an isolated temporary copy. See `mutation-result.json`.
- **Full Maven suite (`mvn -B -ntp test`)**: Passed (`Tests run: 10397, Failures: 0, Errors: 0, Skipped: 0`).
- **Checkstyle (`mvn -B -ntp checkstyle:check`)**: Passed (`0 Checkstyle violations`).
- **Implementation defects found**: None.
