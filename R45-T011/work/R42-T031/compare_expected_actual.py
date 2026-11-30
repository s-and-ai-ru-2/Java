"""Step 6: write expected-vs-actual to work/R42-T031/ and exit non-zero on any mismatch."""
import copy, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "course-labs", "r42-t031"))
import pipeline as P

exp = json.load(open(os.path.join(ROOT, "course-labs", "r42-t031", "expected_results.json")))
fx = P.load_fixture()
base = fx["records"]
actual = {"fixture_record_count": len(base),
          "fixture_failure_count": len(P.validate_records(base)),
          "label_counts": {}, "bad_record_failures": {}}
for r in base:
    k = str(r["label"]); actual["label_counts"][k] = actual["label_counts"].get(k, 0) + 1
r = copy.deepcopy(base); del r[0]["record_id"]
actual["bad_record_failures"]["missing_id"] = list(P.validate_records(r)[0])
r = copy.deepcopy(base); r[0]["record_id"] = "x1"; r[0]["pixels"][0][0] = 256
actual["bad_record_failures"]["pixel_out_of_range"] = list(P.validate_records(r)[0])
r = copy.deepcopy(base); r[1]["record_id"] = "r1"
actual["bad_record_failures"]["duplicate_id"] = list(P.validate_records(r)[0])

ok = actual == exp
out = {"synthetic_fixture_note": fx["_label"], "expected": exp, "actual": actual, "match": ok}
json.dump(out, open(os.path.join(ROOT, "work", "R42-T031", "expected_vs_actual.json"), "w"), indent=2)
print("expected == actual:", ok)
sys.exit(0 if ok else 1)
