# R45-T021 — SelfOrganizingLinkedList — issue #46

Kaashvi Saini, 2601010424, D Lab 1. Working fork: Kaashviw3spaces/Java.
Status: completed and verified locally on branch `student/2601010424/R45-T021` (unpushed).
Base: `master` at `54d056dd35619d94e2d5c85c6d55c36bc3ca6841`.

## Contract & Approach

Public contract: `insert` appends values (including `null` and duplicates) at the tail; `search` returns a boolean and moves the first `Objects.equals` match to the front without changing `size`. Empty lists, singletons, duplicate values, and `null` elements are supported. Searching the head or a missing key preserves all links. `getHeadValue` returns `null` for either an empty list or a `null` head value; `isEmpty` distinguishes those cases. There are no external dependencies beyond `java.util.Objects`.

Seven JUnit tests in `SelfOrganizingLinkedListContractTest` supplement the six existing tests in `SelfOrganizingLinkedListTest`. Read-only `MethodHandles.privateLookupIn` `VarHandle` lookup verifies private `Node` identities and `next` links independently of public return values (avoiding `setAccessible`); no visibility or public API changes were made. The source change in `SelfOrganizingLinkedList.java` is Javadoc documentation only.

## Fixtures, Expected Results, and Actual Results

| Literal fixture | Expected | Actual Java result |
| --- | --- | --- |
| Empty list, search `"A"` | `false`; size `0`; `null` head | Passed (`emptyListIsSupported`) |
| Singleton `"A"`, search `"A"` then `"missing"` | `true` then `false`; same A node, `null` tail | Passed (`singletonSearchPreservesItsNodeAndNullTail`) |
| `A→B→C`, search `"B"` | `true`; original nodes `B→A→C→null`; size `3` | Passed (`movingMiddleOfABCRewiresTheOriginalNodes`) |
| `A→B→C`, search `"C"` | `true`; original nodes `C→A→B→null`; size `3` | Passed (`movingTailOfABCLeavesANullTerminatedChain`) |
| `A→B→C`, search `"A"` then `"missing"` | `true` then `false`; original links unchanged | Passed (`headAndMissingSearchesPreserveEveryLink`) |
| `X→A(first)→A(second)`, search `"A"` | `true`; `firstA→X→secondA→null` | Passed (`duplicateValuesMoveOnlyTheFirstMatchingNode`) |
| `A→null`, search `null` | `true`; `nullNode→A→null`; size `2` | Passed (`nullIsAStoredAndSearchableValue`) |

## Verification Commands & Results

```sh
python3 work/R45-T021/check.py
mvn test
mvn checkstyle:check
```

- **Tool versions**: OpenJDK `21.0.13.1`, Apache Maven `3.10.2`, Python `3.15.0`.
- **Focused check (`python3 work/R45-T021/check.py`)**: Passed (`exit_code: 0`, `tests_executed: 13` — `SelfOrganizingLinkedListContractTest`: 7/7 passed, `SelfOrganizingLinkedListTest`: 6/6 passed, 0 failures, 0 errors, 0 skips). See `actual-results.json` and `verification.log`.
- **Full Maven suite (`mvn -B -ntp test`)**: Passed (`Tests run: 10273, Failures: 0, Errors: 0, Skipped: 0`).
- **Checkstyle / SpotBugs / PMD (`mvn -B -ntp checkstyle:check spotbugs:check pmd:check`)**: Passed (`0` violations/bugs).
- **Implementation defects found**: None.
