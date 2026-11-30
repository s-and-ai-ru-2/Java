# R42-T031 — Image input schema validator (Kuzushiji-MNIST – CNN, dataset contract)

Bounded component for student Tanishk Yadav (2601010362). It is **not** a reproduction of the full project.

## Data is SYNTHETIC
`fixture.json` holds six synthetic 4×4 grayscale images (CPU smoke fixture). It is **not** Kuzushiji-MNIST.
Passing results are **pipeline verification only**, not evidence of real-world or model performance.

| record_id | group_id | label | image | split |
|---|---|---|---|---|
| r1 | g1 | 0 | all zeros | train |
| r2 | g1 | 1 | white (255) diagonal | train |
| r3 | g2 | 0 | all zeros | validation |
| r4 | g2 | 1 | white diagonal | validation |
| r5 | g3 | 0 | all zeros | test |
| r6 | g3 | 1 | white diagonal | test |

## Data contract
| field | rule |
|---|---|
| record_id | non-empty `str`, unique |
| group_id | non-empty `str`; whole group lives in exactly one split |
| pixels | 4×4 nested list of `int` in [0, 255] (bool, float, str, NaN rejected) |
| label | `int` in {0, 1} (bool/float/str rejected) |
Unknown extra fields are reported.

## Behaviour
`validate_records(records)` returns `Failure(record_id, field, reason)` for every problem. It never drops or
mutates records. A record with a missing/invalid ID is reported as `<index N>`.
`validate_splits(records, splits)` checks train/validation/test are disjoint by group (no leakage) and cover every record.

## Run
```
python3 -m unittest discover -s course-labs/r42-t031 -p "test_*.py"
python3 course-labs/r42-t031/pipeline.py
bash work/R42-T031/run_checks.sh     # tests + evidence + deliberate-failure check
```
Standard library only; offline, CPU-only, runs in well under a second. Fixed seed 42 is used for order-independence.

## Limits
Tiny synthetic data; shape fixed at 4×4. Real 28×28 Kuzushiji-MNIST would need a separate extension recording its
source, licence, access requirements and split design. No such data is used here.
