"""Schema validator for image input records (record_id, group_id, pixels, label).

Standard library only. Never drops records: every problem becomes a Failure
carrying the record ID, the field and a specific reason.
Data used here is a SYNTHETIC smoke fixture, not Kuzushiji-MNIST.
"""
import json
import math
import os
from collections import namedtuple

Failure = namedtuple("Failure", ["record_id", "field", "reason"])

FIELDS = ("record_id", "group_id", "pixels", "label")
HEIGHT = WIDTH = 4
PIXEL_MIN, PIXEL_MAX = 0, 255
LABELS = (0, 1)
HERE = os.path.dirname(os.path.abspath(__file__))


def load_fixture(path=None):
    with open(path or os.path.join(HERE, "fixture.json"), encoding="utf-8") as f:
        return json.load(f)


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _check_text(rec, field, rid, out):
    if field not in rec or rec[field] is None:
        out.append(Failure(rid, field, "missing"))
        return False
    v = rec[field]
    if not isinstance(v, str):
        out.append(Failure(rid, field, "expected text (str), got %s" % type(v).__name__))
        return False
    if not v.strip():
        out.append(Failure(rid, field, "empty text"))
        return False
    return True


def _check_pixels(rec, rid, out):
    if "pixels" not in rec or rec["pixels"] is None:
        out.append(Failure(rid, "pixels", "missing"))
        return
    p = rec["pixels"]
    if not isinstance(p, list):
        out.append(Failure(rid, "pixels", "expected %dx%d nested list, got %s" % (HEIGHT, WIDTH, type(p).__name__)))
        return
    if len(p) != HEIGHT:
        out.append(Failure(rid, "pixels", "wrong shape: expected %d rows, got %d" % (HEIGHT, len(p))))
        return
    for i, row in enumerate(p):
        if not isinstance(row, list):
            out.append(Failure(rid, "pixels", "row %d is not a list (got %s)" % (i, type(row).__name__)))
            return
        if len(row) != WIDTH:
            out.append(Failure(rid, "pixels", "ragged/wrong shape: row %d has %d columns, expected %d" % (i, len(row), WIDTH)))
            return
    for i, row in enumerate(p):
        for j, v in enumerate(row):
            if isinstance(v, float) and math.isnan(v):
                out.append(Failure(rid, "pixels", "NaN at [%d][%d]" % (i, j)))
            elif not _is_int(v):
                out.append(Failure(rid, "pixels", "non-integer value %r (%s) at [%d][%d]" % (v, type(v).__name__, i, j)))
            elif not PIXEL_MIN <= v <= PIXEL_MAX:
                out.append(Failure(rid, "pixels", "value %d out of range [%d, %d] at [%d][%d]" % (v, PIXEL_MIN, PIXEL_MAX, i, j)))


def _check_label(rec, rid, out):
    if "label" not in rec or rec["label"] is None:
        out.append(Failure(rid, "label", "missing"))
        return
    v = rec["label"]
    if not _is_int(v):
        out.append(Failure(rid, "label", "expected integer, got %s %r" % (type(v).__name__, v)))
    elif v not in LABELS:
        out.append(Failure(rid, "label", "value %d not in allowed labels %s" % (v, list(LABELS))))


def validate_records(records):
    """Return a list of Failure. Empty list means every record is valid."""
    out = []
    first_seen = {}
    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            out.append(Failure("<index %d>" % idx, "record", "expected object, got %s" % type(rec).__name__))
            continue
        id_ok = _check_text(rec, "record_id", "<index %d>" % idx, out)
        rid = rec["record_id"] if id_ok else "<index %d>" % idx
        if id_ok:
            if rid in first_seen:
                out.append(Failure(rid, "record_id", "duplicate record ID (first seen at index %d, again at index %d)" % (first_seen[rid], idx)))
            else:
                first_seen[rid] = idx
        _check_text(rec, "group_id", rid, out)
        _check_pixels(rec, rid, out)
        _check_label(rec, rid, out)
        for extra in sorted(set(rec) - set(FIELDS)):
            out.append(Failure(rid, extra, "unexpected field"))
    return out


def validate_splits(records, splits):
    """Check train/validation/test are explicit, disjoint by group, and cover every record."""
    out = []
    owner = {}
    for name, groups in splits.items():
        for g in groups:
            if g in owner and owner[g] != name:
                out.append(Failure("<split>", "group_id", "group %r in both %r and %r (leakage)" % (g, owner[g], name)))
            owner[g] = name
    for rec in records:
        if isinstance(rec, dict) and rec.get("group_id") not in owner:
            out.append(Failure(str(rec.get("record_id")), "group_id", "group %r not assigned to any split" % (rec.get("group_id"),)))
    return out


def format_failures(failures):
    return "\n".join("record_id=%s field=%s reason=%s" % f for f in failures)


if __name__ == "__main__":
    fx = load_fixture()
    fails = validate_records(fx["records"]) + validate_splits(fx["records"], fx["splits"])
    print("records: %d, failures: %d (SYNTHETIC fixture; pipeline verification only)" % (len(fx["records"]), len(fails)))
    if fails:
        print(format_failures(fails))
        raise SystemExit(1)
