# R45-T023 — MirrorOfMatrix — issue #48

Kaashvi Saini, 2601010424, D Lab 1. Working fork: Kaashviw3spaces/Java.
Status: completed and verified locally on branch `student/2601010424/R45-T023` (unpushed).
Base: `master` at `54d056dd35619d94e2d5c85c6d55c36bc3ca6841`.

## Contract & Approach

`MirrorOfMatrix.mirrorMatrix(final double[][] originalMatrix)` takes a `double[][]` and returns a new `double[][]` with independently allocated rows. It calls `MatrixUtil.validateInputMatrix` and `MatrixUtil.reverseRow`, neither of which has external state. Input arrays and dimensions are unchanged. Valid matrices have at least one nonempty row, nonnull equal-length rows, and need not be square. Existing rejection tests in `MirrorOfMatrixTest` are preserved; the source change adds Javadoc explaining one representative rectangular example (`{{1, 2, 3}, {4, 0, 6}}` → `{{3, 2, 1}, {6, 0, 4}}`).

`MirrorOfMatrixReferenceTest` enumerates 24 explicit input/expected pairs in a literal table covering `1×1`, `1×2`, `1×3`, `1×4`, `2×1`, `3×1`, `2×2`, `2×3`, `3×2`, `3×3`, and `2×4` matrices with zero, negative, and repeated values. Every case asserts row/column dimensions, each cell value, unchanged input rows, and separate allocations. The literal table does not call `mirrorMatrix` or `MatrixUtil.reverseRow`.

| Representative input | Independently calculated expected output | Actual Java result |
| --- | --- | --- |
| `[[1,2,3],[4,5,6]]` | `[[3,2,1],[6,5,4]]` | Passed |
| `[[0]]` | `[[0]]` | Passed |
| `[[0,-1,2],[3,0,-4]]` | `[[2,-1,0],[-4,0,3]]` | Passed |
| `[[1],[2]]` | `[[1],[2]]` | Passed |

Note: Issue #48 mentions `determinant([[1,2],[3,4]]) == -2`, which applies only to a determinant interface and is not applicable to `MirrorOfMatrix`.

## Verification Commands & Results

```sh
python3 work/R45-T023/check.py
mvn test
mvn checkstyle:check
```

- **Tool versions**: OpenJDK `21.0.13.1`, Apache Maven `3.10.2`, Python `3.15.0`.
- **Focused check (`python3 work/R45-T023/check.py`)**: Passed (`exit_code: 0`, `tests_executed: 30` — `MirrorOfMatrixReferenceTest`: 24/24 passed, `MirrorOfMatrixTest`: 6/6 passed, 0 failures, 0 errors, 0 skips). See `actual-results.json` and `verification.log`.
- **Full Maven suite (`mvn -B -ntp test`)**: Passed (`Tests run: 10290, Failures: 0, Errors: 0, Skipped: 0`).
- **Checkstyle (`mvn -B -ntp checkstyle:check`)**: Passed (`0 Checkstyle violations`).
- **Implementation defects found**: None.
