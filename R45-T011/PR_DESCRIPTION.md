# R42-T031: Image input schema validator (Kuzushiji-MNIST – CNN, dataset contract)

**Student:** Tanishk Yadav (2601010362) · **Branch:** `R42-T031` (assigned working branch: `student/2601010362`)
**Base:** the S-AI-Projects organisation fork of DL-Simplified (not upstream).

## Result
Adds `course-labs/r42-t031/` with a stdlib-only validator for `record_id, group_id, pixels, label`.
Each failure is reported as record ID + field + reason; no record is dropped or mutated.
Missing ID, malformed numeric/text/tensor data and duplicate record IDs fail with specific reasons.

**Data is SYNTHETIC** (six 4×4 images: 3 all-zero label 0, 3 white-diagonal label 1). It is NOT Kuzushiji-MNIST;
results are pipeline verification only, not evidence of real-world performance.
Train/validation/test are explicit and disjoint by group (g1/g2/g3).

## Checks
- `python3 -m unittest discover -s course-labs/r42-t031 -p "test_*.py"` → 18 tests, OK
- `bash work/R42-T031/run_checks.sh` also verifies a deliberately changed expectation exits non-zero
- Evidence (inputs, expected vs actual, tool versions): `work/R42-T031/` — remove from any later upstream branch.

## Limits
Fixed 4×4 shape; tiny data; real-data extension would need separate source/licence/access/split documentation.

- [ ] Instructor review requested
