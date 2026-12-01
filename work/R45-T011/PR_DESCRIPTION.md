# R45-T011 · ComplexNumberMultiply — Contract regression tests

**Student:** Sonali Verma (2601010449) · **Branch:** `R45-T011` (from `54d056dd`)
**Base:** `s-and-ai-ru-2/Java` (`master`, organisation fork — NOT upstream `TheAlgorithms/Java`)
**Issue:** Closes #56

## What changed
- Added concise input/output contract Javadoc on `ComplexNumberMultiply` and `multiply(String, String)` in `src/main/java/com/thealgorithms/maths/ComplexNumberMultiply.java` documenting accepted input format (`-?\d+\+-?\d+i`), output format (`real+imaginaryi`), `IllegalArgumentException` on `null`/invalid inputs, immutability, and absence of external state.
- Added `src/test/java/com/thealgorithms/maths/ComplexNumberMultiplyContractTest.java` (JUnit 5, 6 tests) using literal inputs and independently hand-computed expected outputs for:
  - Smallest valid input: `"0+0i" * "0+0i"` → `"0+0i"`
  - Ordinary input: `"1+2i" * "3+4i"` → `"-5+10i"`
  - Repeated / domain boundary inputs: `"1+-1i" * "1+-1i"` → `"0+-2i"` and `"-1+0i" * "-1+0i"` → `"1+0i"`
  - Purity / no observable mutation: input `String` references/values unchanged across repeated and interleaved calls (`"0+1i" * "0+1i"` → `"-1+0i"`)
  - Precondition failures: `null`, `""`, `"1-1i"` throwing `IllegalArgumentException`
- Left `src/test/java/com/thealgorithms/maths/ComplexNumberMultiplyTest.java` and implementation logic unchanged.

## Checks & Evidence (`work/R45-T011/`)
- `python3 work/R45-T011/check.py` → `ALL CHECKS PASSED`
  - Maven command: `mvn -B test -Dtest=ComplexNumberMultiplyContractTest -Dsurefire.failIfNoSpecifiedTests=false`
  - Tests run: `6`, Failures: `0`, Errors: `0`, Skipped: `0`, Evidence rows: `10`
  - Source preconditions verified with line numbers (`P1`–`P9` in `work/R45-T011/inputs_expected_actual.json` and `work/R45-T011/results.json`)
- `mvn checkstyle:check` → `0 Checkstyle violations`, `BUILD SUCCESS`
- Tool versions saved in `work/R45-T011/tool_versions.txt` (`openjdk 21.0.13.1`, `Apache Maven 3.10.2`, `Python 3.14.7`).

Note: `work/R45-T011/` evidence files must be removed from any later upstream PR.
