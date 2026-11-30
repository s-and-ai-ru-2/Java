# R45-T022 — LongestCommonSubstring — issue #47

Kaashvi Saini, 2601010424, D Lab 1. Working fork: Kaashviw3spaces/Java.
Status: completed and verified locally on branch `student/2601010424/R45-T022` (unpushed).
Base: `master` at `54d056dd35619d94e2d5c85c6d55c36bc3ca6841`.

## Domain & Contract

`LongestCommonSubstring.longestCommonSubstring(final String a, final String b)` accepts two Java `String` references (including `null`) and returns a `String`. It has no observable mutation or external dependency. The source change documents existing behavior in Javadoc; no guards, exception policies, or algorithm changes were added.

| Domain partition and pinned source | Fixture | Expected | Actual Java result |
| --- | --- | --- | --- |
| Interior, example and lines 36–46 | `"abcdef"` / `"zcdemf"` | `"cde"` | Passed |
| Boundary, lines 28–29 | `null` in either position, both `null`, `null`/empty | `""` | Passed (5 cases) |
| Boundary, lines 28–29 | empty in either position, both empty | `""` | Passed (3 cases) |
| Minimum nonempty, lines 36–46 | `"a"/"a"`; `"a"/"b"`; `"a"/"A"` | `"a"`; `""`; `""` | Passed (3 cases) |
| Contiguity, lines 38–45 | `"abc"/"ac"` | `"a"` (not `"ac"`) | Passed |
| Full match, line 53 | `"abc"/"abc"` | `"abc"` | Passed |
| Equal maximum, lines 36 and 40 | `"abXcd"/"cdYab"` | `"ab"` (earliest in first input) | Passed |
| Repetition, lines 38–42 | `"aaaa"/"aa"` | `"aa"` | Passed |
| UTF-16 code units, line 38 | `"éa"/"zé"`; `"\uD83D\uDE00"/"\uD83D\uDE01"` | `"é"`; `"\uD83D"` (shared high surrogate) | Passed (2 cases) |
| Outside Java signature | arrays, tree nodes, numbers as arguments | Compile-time type mismatch; no invented runtime exception | N/A (enforced by Java types) |

All `String`/`null` combinations are supported by the existing guard (`if (a == null || b == null || a.isEmpty() || b.isEmpty()) return "";`). Null is supported (returns `""`). There is no documented numeric or string-length rejection boundary.

## Issue Discrepancy Note

Issue #47 mentions building a binary search tree with keys `4, 2, 6, 1, 3, 5, 7` and exercising the operation at the root and at a leaf using an existing node type. `LongestCommonSubstring.java` is a string utility class with no node type, tree operation, or tree input. Following the target file and item-specific guidance, the implementation and tests cover the string contract and document this discrepancy here and in the final report.

## Verification Commands & Results

```sh
python3 work/R45-T022/check.py
mvn test
mvn checkstyle:check
```

- **Tool versions**: OpenJDK `21.0.13.1`, Apache Maven `3.10.2`, Python `3.15.0`.
- **Focused check (`python3 work/R45-T022/check.py`)**: Passed (`exit_code: 0`, `tests_executed: 30` — `LongestCommonSubstringBoundaryTest`: 18/18 passed, `LongestCommonSubstringTest`: 12/12 passed, 0 failures, 0 errors, 0 skips). See `actual-results.json` and `verification.log`.
- **Full Maven suite (`mvn -B -ntp test`)**: Passed (`Tests run: 10284, Failures: 0, Errors: 0, Skipped: 0`).
- **Checkstyle (`mvn -B -ntp checkstyle:check`)**: Passed (`0 Checkstyle violations`).
- **Implementation defects found**: None.
