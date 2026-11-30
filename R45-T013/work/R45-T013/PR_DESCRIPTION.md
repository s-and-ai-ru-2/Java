# R45-T013 · FairShareScheduling.addWeight — independent reference comparison
Student: Sonali Verma (2601010449) · Branch: `R45-T013` (from `student/2601010449`) · Base: s-and-ai-ru-2/Java

## What was checked
`User.addWeight(int)` in `src/main/java/com/thealgorithms/scheduling/FairShareScheduling.java` (~line 29, pinned commit 6edd2d8).
Contract: `totalWeight += weight`, returns void, touches nothing else (name, allocatedResources unchanged), no external state.

## Result
- Smallest input: fresh user, `addWeight(0)` -> 0. Ordinary input: `addWeight(5)` then `addWeight(2)` -> 5, 7.
- 29 cases (weights 0..20 singly + 8 sequences) compared with an independently computed table (plain summation done in Python, `work/R45-T013/expected_table.json`); each case is also run on two fresh equivalent users. No mismatches, so no implementation fix was needed.
- Representative result documented in the Javadoc of `addWeight`.
- `check.py` prints the actual source line for every precondition.

## Checks
`python3 work/R45-T013/check.py` -> runs `mvn -B test -Dtest=FairShareSchedulingAddWeightReferenceTest` (JDK 21), requires tests > 0 and 0 failures, and re-compares saved actuals. Evidence: `work/R45-T013/` (command.txt, tool_versions.txt, mvn_output.txt, actual_results.tsv, summary.json).
Tests count: <fill from summary.json>

Note: `work/R45-T013/` must be removed from any later upstream branch.
