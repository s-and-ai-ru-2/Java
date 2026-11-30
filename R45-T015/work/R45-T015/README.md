# R45-T015 evidence

Run from the repository root:  `python3 work/R45-T015/check.py`  (`--full` adds the whole suite, `--skip-defects` skips the defect demo)

check.py writes: actual_command.txt, tool_versions.txt, preconditions.csv (source line for each precondition),
evidence_fixture.csv (input / expected / actual), mvn_test_output.txt, mutation_mvn_output.txt, defects.json,
defects_mvn_output.txt, results.json (non-zero test count). Do not edit these by hand.

## Dependencies of HowManyTimesRotated (step 2)
- `rotated(int[] a)`: none. No time, randomness, network, files, static state or UI. It only reads `a`.
- `main(String[])`: reads `System.in` through `new Scanner(System.in)` and prints to `System.out`.
  The tests inject stdin and capture/restore stdout, so no real console is needed.
- No dependency parameter is introduced and the implementation is not edited, so existing callers are unaffected.

## Expected values calculated by hand before running (result = index of the minimum element)
| Input | Expected | Hand trace |
|---|---|---|
| [3,1,2] (smallest valid) | 1 | mid=1: 1<3 and 1<2 -> break, return 1 |
| [11,12,15,18,2,5,6,8] | 4 | mid=3: 18>15, 18>2 -> low=2; mid=4: 2<18, 2<5 -> return 4 |
| [6,7,1,2,3,4,5] | 2 | mid=3: 2>1, 2<3 -> high=4; mid=2: 1<7, 1<2 -> return 2 |

## Findings (not fixed in this task; no implementation change)
1. Length-1 array `[7]`: `a[mid - 1]` with mid=0 throws `ArrayIndexOutOfBoundsException`.
2. `[1,2,3,4]` (the source comment says "0 or 4 (Both valid)"): state repeats (low=0, high=2, mid=1) forever.
   Same for `[2,3,1]`, `[30,40,50,10,20]`: the minimum at the last index or a stuck bound never terminates.
3. The comment says `[15,17,2,3,5]` needs 3 rotations; the code returns 2 (index of the minimum).
   For the comment's own definition (move first element to the end) the count would be `n - indexOfMin`
   for a minimum not at index 0, which equals the index only when it is n/2, as in the 8-element example.
The three `defect*` tests in the test class show these (skipped by default, run by check.py as an informational step).
Because of 1 and 2, "smallest valid input" here means the smallest array the current code handles: length 3, interior minimum.
