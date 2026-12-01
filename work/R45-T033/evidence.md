# R45-T033 — LUDecomposition Verification

## Target
src/main/java/com/thealgorithms/matrix/LUDecomposition.java

## Public interface
- Input: square double[][] matrix
- Method: LUDecomposition.decompose(double[][])
- Result: LU object containing L and U matrices
- Mutation: input matrix is not modified
- Dependencies: none; deterministic calculation

## Supported domain
The implementation allocates n x n matrices and documents a square-matrix input.
Rectangular matrices are not treated as supported inputs.

## Independent expected results
For a 1x1 input [[5]]:
L = [[1]]
U = [[5]]

For input [[2, 0], [4, 3]]:
L = [[1, 0], [2, 1]]
U = [[2, 0], [0, 3]]

For input [[4, 3], [6, 3]]:
L = [[1, 0], [1.5, 1]]
U = [[4, 3], [0, -1.5]]

## Twenty-case verification
The test generates 20 distinct 2x2 matrices:
A = [[v, 2], [3, v + 4]], for v = 1 through 20.

Independent expected values:
L = [[1, 0], [3/v, 1]]
U = [[v, 2], [0, v + 4 - 6/v]]

The test compares each L and U row against these expected values.

## Tests
JUnit test file:
src/test/java/com/thealgorithms/matrix/LUDecompositionTest.java

Verification runner:
work/R45-T033/check.py

The focused JUnit run completed with exit code 0.
Six tests passed before the 20-case test was expanded; the updated focused test run also completed with exit code 0.

## Environment
Java and Maven versions will be recorded with the verification run.
