# R45-T014 evidence

Run from the repository root:

    python3 work/R45-T014/check.py          # add --full for the entire mvn test suite

Files written by check.py (do not edit by hand; they are the evidence):

| File | Content |
|---|---|
| actual_command.txt | exact Maven command executed |
| tool_versions.txt | java, maven, python, OS versions |
| mvn_test_output.txt | Maven output of the focused run |
| evidence_fixture.csv | fixture checks: expected vs actual |
| evidence_cases.csv | 150 seeded property cases (seed 20261130): inputs, expected, actual |
| mutation_mvn_output.txt | Maven output in the temp copy with the invariant broken (must show failures) |
| results.json | non-zero test count, failures, mutation outcome |

## Expected values calculated by hand before running (step 2)

Vertices: A=0, B=1, C=2, D=3.

| Input | Expected | Reason |
|---|---|---|
| undirected triangle A-B-C + isolated D | false | 3-cycle is an odd cycle |
| literal lists A:[B], B:[C], C:[A], D:[] | false | colours A=1, B=0, C=1; C meets A with equal colour |
| path A-B-C | true | no odd cycle |
| path A-B-C + isolated D | true | isolated vertex cannot create a cycle |
| triangle alone / triangle + D | false / false | same |
| single vertex, no edges | true | trivially two-colourable |

If a baseline value differs from the actual one, record the mismatch and explain it
in the PR rather than changing the expectation to match the code (task step 2).
