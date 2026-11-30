import copy
import json
import os
import random
import unittest

import pipeline as P

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 42
with open(os.path.join(HERE, "expected_results.json"), encoding="utf-8") as f:
    EXPECTED = json.load(f)


def good():
    return copy.deepcopy(P.load_fixture())["records"]


def one(fails, field):
    m = [f for f in fails if f.field == field]
    assert len(m) == 1, fails
    return m[0]


class TestFixture(unittest.TestCase):
    def test_valid_fixture_passes(self):
        fx = P.load_fixture()
        self.assertEqual(len(fx["records"]), EXPECTED["fixture_record_count"])
        self.assertEqual(len(P.validate_records(fx["records"])), EXPECTED["fixture_failure_count"])

    def test_fixture_content(self):
        recs = good()
        counts = {}
        for r in recs:
            counts[str(r["label"])] = counts.get(str(r["label"]), 0) + 1
            flat = [v for row in r["pixels"] for v in row]
            if r["label"] == 0:
                self.assertEqual(set(flat), {0})
            else:
                self.assertEqual([r["pixels"][i][i] for i in range(4)], [255] * 4)
                self.assertEqual(sum(1 for v in flat if v == 255), 4)
        self.assertEqual(counts, EXPECTED["label_counts"])
        self.assertEqual(len({r["record_id"] for r in recs}), 6)

    def test_fixture_labelled_synthetic(self):
        self.assertIn("SYNTHETIC", P.load_fixture()["_label"])

    def test_order_independent_with_fixed_seed(self):
        recs = good()
        random.Random(SEED).shuffle(recs)
        self.assertEqual(P.validate_records(recs), [])

    def test_splits_explicit_and_disjoint(self):
        fx = P.load_fixture()
        self.assertEqual(set(fx["splits"]), {"train", "validation", "test"})
        self.assertEqual(P.validate_splits(fx["records"], fx["splits"]), [])

    def test_split_leakage_detected(self):
        fx = P.load_fixture()
        fx["splits"]["test"].append("g1")
        f = P.validate_splits(fx["records"], fx["splits"])
        self.assertTrue(any("leakage" in x.reason for x in f))

    def test_unassigned_group_detected(self):
        fx = P.load_fixture()
        fx["splits"]["test"] = []
        f = P.validate_splits(fx["records"], fx["splits"])
        self.assertEqual({x.record_id for x in f}, {"r5", "r6"})


class TestFailures(unittest.TestCase):
    def test_missing_id(self):
        r = good()
        del r[0]["record_id"]
        f = one(P.validate_records(r), "record_id")
        self.assertEqual(list(f), EXPECTED["bad_record_failures"]["missing_id"])

    def test_numeric_out_of_range(self):
        r = good()
        r[0]["record_id"] = "x1"
        r[0]["pixels"][0][0] = 256
        f = one(P.validate_records(r), "pixels")
        self.assertEqual(list(f), EXPECTED["bad_record_failures"]["pixel_out_of_range"])

    def test_numeric_malformed_types(self):
        for bad, frag in [(1.5, "non-integer"), ("7", "non-integer"), (True, "non-integer"),
                          (float("nan"), "NaN"), (-1, "out of range")]:
            r = good()
            r[1]["pixels"][2][2] = bad
            f = one(P.validate_records(r), "pixels")
            self.assertEqual(f.record_id, "r2")
            self.assertIn(frag, f.reason)

    def test_text_malformed(self):
        r = good()
        r[2]["record_id"] = 123
        r[3]["group_id"] = "  "
        r[4]["group_id"] = None
        fails = P.validate_records(r)
        self.assertIn("expected text", one([x for x in fails if x.record_id == "<index 2>"], "record_id").reason)
        self.assertEqual(one([x for x in fails if x.record_id == "r4"], "group_id").reason, "empty text")
        self.assertEqual(one([x for x in fails if x.record_id == "r5"], "group_id").reason, "missing")

    def test_label_malformed(self):
        for bad, frag in [("1", "expected integer"), (2, "not in allowed"), (0.0, "expected integer"), (True, "expected integer")]:
            r = good()
            r[0]["label"] = bad
            self.assertIn(frag, one(P.validate_records(r), "label").reason)

    def test_tensor_malformed(self):
        cases = {
            "not a list": ("pixels", "r1", "got str"),
            "3 rows": ("pixels", "r1", "wrong shape"),
            "ragged": ("pixels", "r1", "ragged"),
            "row not list": ("pixels", "r1", "not a list"),
        }
        variants = {
            "not a list": "0000",
            "3 rows": [[0] * 4] * 3,
            "ragged": [[0] * 4, [0] * 3, [0] * 4, [0] * 4],
            "row not list": [[0] * 4, 5, [0] * 4, [0] * 4],
        }
        for name, (field, rid, frag) in cases.items():
            r = good()
            r[0]["pixels"] = variants[name]
            f = one(P.validate_records(r), field)
            self.assertEqual(f.record_id, rid, name)
            self.assertIn(frag, f.reason, name)

    def test_duplicate_record_id(self):
        r = good()
        r[1]["record_id"] = "r1"
        f = one(P.validate_records(r), "record_id")
        self.assertEqual(list(f), EXPECTED["bad_record_failures"]["duplicate_id"])

    def test_missing_pixels_and_label(self):
        r = good()
        del r[0]["pixels"]
        del r[0]["label"]
        fields = {f.field for f in P.validate_records(r)}
        self.assertEqual(fields, {"pixels", "label"})

    def test_unexpected_field(self):
        r = good()
        r[0]["extra"] = 1
        self.assertEqual(list(one(P.validate_records(r), "extra")), ["r1", "extra", "unexpected field"])

    def test_non_object_record(self):
        f = P.validate_records([good()[0], "oops"])
        self.assertEqual(list(f[0]), ["<index 1>", "record", "expected object, got str"])

    def test_no_silent_drop(self):
        r = good()
        r[0]["label"] = 9
        r[1]["pixels"] = None
        r[2]["group_id"] = ""
        before = len(r)
        fails = P.validate_records(r)
        self.assertEqual(len(r), before)
        self.assertEqual({f.record_id for f in fails}, {"r1", "r2", "r3"})


if __name__ == "__main__":
    unittest.main()
