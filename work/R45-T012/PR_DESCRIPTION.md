# R45-T012 · Define the supported boundaries of `Node` (`TortoiseHareAlgo.java`)

**Student:** Sonali Verma (2601010449) · **Branch:** `R45-T012` (from `54d056dd`)
**Base:** `s-and-ai-ru-2/Java` (`master`, organisation fork — NOT upstream `TheAlgorithms/Java`)
**Issue:** Closes #57

## What changed
- Documented the supported boundary contract in Javadoc on both `TortoiseHareAlgo` and `TortoiseHareAlgo.Node` in `src/main/java/com/thealgorithms/datastructures/lists/TortoiseHareAlgo.java` (valid boundaries `0`, `1`, `2` nodes; valid interior `n >= 3` returning index `n / 2` 0-based; `toString()` formatting `"[v0, v1, ...]"`; `null` element values unconstrained; external `Node` instantiation unsupported because the constructor is `private`). No implementation behavior was changed.
- Relocated and expanded `src/test/java/com/thealgorithms/datastructures/lists/TortoiseHareAlgoBoundaryTest.java` (JUnit 5, 9 tests) with literal inputs and hand-computed expected outputs covering both sides of every documented boundary, and corrected the prior wrong `toString()` expectation (`"[1 -> 2 -> 3]"` → `"[1, 2, 3]"`).
- Left `src/test/java/com/thealgorithms/datastructures/lists/TortoiseHareAlgoTest.java` unchanged.

## Checks & Evidence (`work/R45-T012/`)
- `python3 work/R45-T012/check.py` → `ALL CHECKS PASSED`
  - Maven command: `mvn -B test -Dtest=TortoiseHareAlgoBoundaryTest -Dsurefire.failIfNoSpecifiedTests=false`
  - Tests run: `9`, Failures: `0`, Errors: `0`, Skipped: `0`, Evidence rows: `9`
  - Source preconditions verified with line numbers (`P1`–`P7` in `work/R45-T012/inputs_expected_actual.json` and `work/R45-T012/results.json`)
- `mvn -B test -Dtest=TortoiseHareAlgoBoundaryTest` → `Tests run: 9, Failures: 0, Errors: 0, Skipped: 0`, `BUILD SUCCESS`
- `mvn checkstyle:check` → `0 Checkstyle violations`, `BUILD SUCCESS`
- Boundary partition table: `work/R45-T012/boundary_table.md`
- Tool versions: `work/R45-T012/tool_versions.txt` (`openjdk 21.0.13.1`, `Apache Maven 3.10.2`, `Python 3.14.7`).

Note: `work/R45-T012/` evidence files must be removed from any later upstream branch.
