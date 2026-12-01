# R45-T032 — Fibonacci Boundary Cases

## Source contract

- Source: src/main/java/com/thealgorithms/matrix/matrixexponentiation/Fibonacci.java
- Method: public static BigDecimal[][] fib(int n)
- Input: int n, using zero-based Fibonacci indexing.
- Supported domain: non-negative indices.
- Return value: 2 x 2 BigDecimal matrix.
- Fibonacci value: matrix entry [0][1].
- Dependency: MatrixUtil.multiply and java.math.BigDecimal.
- Mutation: fib(0) returns the shared IDENTITY_MATRIX. Positive inputs produce multiplication results.
- Negative input behavior is not specified by the source contract and is not tested.

## Boundary and regression cases

| Input | Category | Expected matrix | Actual matrix | Result |
|---|---|---|---|---|
| 0 | Lower boundary | [[1,0],[0,1]] | [[1,0],[0,1]] | PASS |
| 1 | First positive index | [[1,1],[1,0]] | [[1,1],[1,0]] | PASS |
| 2 | Interior | [[2,1],[1,1]] | [[2,1],[1,1]] | PASS |
| 5 | Interior | [[8,5],[5,3]] | [[8,5],[5,3]] | PASS |
| 10 | Regression | [[89,55],[55,34]] | [[89,55],[55,34]] | PASS |

## Test execution

- Automated runner: python3 work/R45-T032/check.py
- Native Maven command: mvn test
- Cleanup command: mvn clean — BUILD SUCCESS
- JDK: 21.0.13.1
- Maven: 3.10.2

### Full test results

- Maven exit code: 0
- Total tests: 10267
- Failures: 0
- Errors: 0
- Skipped: 0
- Matrix Fibonacci tests: 7
- Final status: CHECK PASSED

### Saved evidence

- work/R45-T032/check.py
- work/R45-T032/tool_versions.txt
- work/R45-T032/maven-output.txt
- work/R45-T032/results.txt
