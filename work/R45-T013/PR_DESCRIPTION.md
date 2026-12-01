# R45-T013 · `FairShareScheduling.addWeight` — independent reference comparison

**Student:** Sonali Verma (2601010449) · **Branch:** `R45-T013` (from `54d056dd`)
**Base:** `s-and-ai-ru-2/Java` (`master`, organisation fork — NOT upstream `TheAlgorithms/Java`)
**Issue:** Closes #58

## What changed
- Added contract Javadoc on `FairShareScheduling.User#addWeight(int)` in `src/main/java/com/thealgorithms/scheduling/FairShareScheduling.java` documenting:
  - Behavior: `this.totalWeight += weight`, returns `void`, leaves `name` and `allocatedResources` untouched, and uses no external state.
  - Boundaries: valid boundaries (`0`, `Integer.MAX_VALUE`), valid interior (positive `int` accumulation), and unguarded/unsupported cases (negative weights and 32-bit `int` overflow wrap-around are unchecked; non-`int` arguments are rejected at compile time).
  - Representative result: a new user starts with `totalWeight = 0`; after `addWeight(3)` and `addWeight(4)` the `totalWeight` is `7` (`allocatedResources` stays `0`).
- Relocated and expanded `src/test/java/com/thealgorithms/scheduling/FairShareSchedulingAddWeightReferenceTest.java` (JUnit 5, 7 tests) comparing 29 reference-table cases (weights `0`..`20` singly + 8 multi-step sequences) across fresh equivalent `User` copies, plus boundary-side tests (`0`, `1`, `-1`, `[5, -2]`, `Integer.MAX_VALUE`, and `Integer.MAX_VALUE + 1` wrap-around) and mutation isolation (`name` and `allocatedResources` unchanged).
- Left `src/test/java/com/thealgorithms/scheduling/FairShareSchedulingTest.java` and implementation logic unchanged.

## Checks & Evidence (`work/R45-T013/`)
- `python3 work/R45-T013/check.py` → `ALL CHECKS PASSED`
  - Maven command: `mvn -B test -Dtest=FairShareSchedulingAddWeightReferenceTest -Dsurefire.failIfNoSpecifiedTests=false`
  - Tests run: `7`, Failures: `0`, Errors: `0`, Skipped: `0`
  - Oracle cross-check: `29` reference-table cases and `36` total evidence rows verified against an independent Python 32-bit summation oracle in `work/R45-T013/inputs_expected_actual.json` and `work/R45-T013/results.json`.
  - Source preconditions verified with line numbers (`P1`–`P7`: lines `18, 25, 26, 48, 49, 33, 42`).
- `mvn -B test -Dtest=FairShareSchedulingTest,FairShareSchedulingAddWeightReferenceTest` → `Tests run: 11, Failures: 0, Errors: 0, Skipped: 0`, `BUILD SUCCESS`
- `mvn checkstyle:check` → `0 Checkstyle violations`, `BUILD SUCCESS`
- Boundary partition table: `work/R45-T013/boundary_table.md`
- Tool versions: `work/R45-T013/tool_versions.txt` (`openjdk 21.0.13.1`, `Apache Maven 3.10.2`, `Python 3.14.7`).

Note: `work/R45-T013/` evidence files must be removed from any later upstream branch.
