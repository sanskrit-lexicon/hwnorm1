# -*- coding: utf-8 -*-
"""Deterministic 400-pair stratified sampler and scorer for HWN-H1.

Generates a frozen 400-row sample (200 same-dict-collision / unattested,
200 cross-dict-only / attested) across Issues #7, #10, and #12, with empty
human annotation columns, and scores Cohen's kappa + P/R/F0.5 once annotated.
"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.dirname(os.path.abspath(__file__))
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

from hwnorm1c import normalize_key
from norm_prototypes import (
    compute_f_beta,
    evaluate_issue_7,
    load_sanhw1_entries,
    normalize_am_to_a,
    normalize_yaro_dve,
)

SEED = 20261202
VALID_LABELS = {"true_variant", "false_merge"}


def _collect_key_rule_pairs(entries, rule_fn, issue_label):
    """Collect (stratum, form_a, form_b, proto_key, dicts_a, dicts_b, colliding_dicts) pairs."""
    proto_buckets = defaultdict(lambda: defaultdict(list))
    for hw, dicts in entries:
        bk = normalize_key(hw)
        pk = rule_fn(bk)
        proto_buckets[pk][bk].append((hw, dicts))

    same_dict = []
    cross_dict = []
    for pk in sorted(proto_buckets):
        by_base = proto_buckets[pk]
        if len(by_base) < 2:
            continue
        base_keys = sorted(by_base)
        bk_a, bk_b = base_keys[0], base_keys[1]
        hw_a, dicts_a = sorted(by_base[bk_a], key=lambda x: x[0])[0]
        hw_b, dicts_b = sorted(by_base[bk_b], key=lambda x: x[0])[0]

        dict_to_bks = defaultdict(set)
        for bk, items in by_base.items():
            for _hw, dset in items:
                for d in dset:
                    dict_to_bks[d].add(bk)
        colliding = sorted(d for d, bks in dict_to_bks.items() if len(bks) > 1)
        row = {
            "issue": issue_label,
            "stratum": "same_dict_collision" if colliding else "cross_dict_only",
            "form_a": hw_a,
            "form_b": hw_b,
            "normkey": pk,
            "dicts_a": ",".join(sorted(dicts_a)),
            "dicts_b": ",".join(sorted(dicts_b)),
            "colliding_dicts": ",".join(colliding),
        }
        if colliding:
            same_dict.append(row)
        else:
            cross_dict.append(row)
    return same_dict, cross_dict


def build_stratified_sample(entries, seed=SEED):
    """Build a frozen 400-row stratified sample (200 harm-proxy, 200 cross-dict/attested)."""
    rng = random.Random(seed)
    hw_to_dicts = {hw: dicts for hw, dicts in entries}

    # Issue #7 (ar$ -> f): 50 unattested + 50 attested
    res7 = evaluate_issue_7(entries)
    ar_unatt_rows = [
        {
            "issue": "issue_7_ar",
            "stratum": "same_dict_collision",
            "form_a": hw,
            "form_b": cand,
            "normkey": cand,
            "dicts_a": ",".join(sorted(hw_to_dicts.get(hw, set()))),
            "dicts_b": ",".join(sorted(hw_to_dicts.get(cand, set()))),
            "colliding_dicts": "unattested_in_opt62",
        }
        for hw, cand in sorted(res7["ar_unattested"])
    ]
    ar_att_rows = [
        {
            "issue": "issue_7_ar",
            "stratum": "cross_dict_only",
            "form_a": hw,
            "form_b": cand,
            "normkey": cand,
            "dicts_a": ",".join(sorted(hw_to_dicts.get(hw, set()))),
            "dicts_b": ",".join(sorted(hw_to_dicts.get(cand, set()))),
            "colliding_dicts": "",
        }
        for hw, cand in sorted(res7["ar_attested"])
    ]

    # Issue #10 (yaro dve): 50 same-dict + 50 cross-dict
    same10, cross10 = _collect_key_rule_pairs(entries, normalize_yaro_dve, "issue_10_yaro_dve")
    # Issue #12 (am$ -> a): 100 same-dict + 100 cross-dict
    same12, cross12 = _collect_key_rule_pairs(entries, normalize_am_to_a, "issue_12_am_to_a")

    def _take(pool, k):
        if len(pool) <= k:
            return list(pool)
        return rng.sample(pool, k)

    selected = (
        _take(ar_unatt_rows, 50)
        + _take(ar_att_rows, 50)
        + _take(same10, 50)
        + _take(cross10, 50)
        + _take(same12, 100)
        + _take(cross12, 100)
    )
    for idx, row in enumerate(selected, start=1):
        row["sample_id"] = f"HWN-G{idx:03d}"
        row["annotator1_label"] = ""
        row["annotator2_label"] = ""
        row["adjudicated_label"] = ""
        row["notes"] = ""
    return selected


def write_sample_csv(rows, out_path):
    fieldnames = [
        "sample_id",
        "issue",
        "stratum",
        "form_a",
        "form_b",
        "normkey",
        "dicts_a",
        "dicts_b",
        "colliding_dicts",
        "annotator1_label",
        "annotator2_label",
        "adjudicated_label",
        "notes",
    ]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def cohens_kappa(labels_a, labels_b):
    """Compute Cohen's kappa over paired binary/categorical labels."""
    n = len(labels_a)
    if n == 0 or len(labels_b) != n:
        return 0.0
    agree = sum(1 for a, b in zip(labels_a, labels_b, strict=True) if a == b)
    po = agree / n
    cats = set(labels_a) | set(labels_b)
    pe = sum(
        (labels_a.count(c) / n) * (labels_b.count(c) / n)
        for c in cats
    )
    if math.isclose(1.0 - pe, 0.0):
        return 1.0 if math.isclose(po, 1.0) else 0.0
    return (po - pe) / (1.0 - pe)


def score_annotated_csv(csv_path):
    """Score Cohen's kappa and silver-proxy P/R/F0.5 on an annotated gold CSV."""
    with open(csv_path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    a1, a2 = [], []
    tp = fp = fn = tn = 0
    for r in rows:
        l1 = r["annotator1_label"].strip()
        l2 = r["annotator2_label"].strip()
        adj = r["adjudicated_label"].strip() or l1
        if l1 in VALID_LABELS and l2 in VALID_LABELS:
            a1.append(l1)
            a2.append(l2)
        if adj in VALID_LABELS:
            pred_harm = r["stratum"] == "same_dict_collision"
            gold_harm = adj == "false_merge"
            if pred_harm and gold_harm:
                tp += 1
            elif pred_harm and not gold_harm:
                fp += 1
            elif not pred_harm and gold_harm:
                fn += 1
            else:
                tn += 1

    kappa = cohens_kappa(a1, a2) if a1 else None
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f05 = compute_f_beta(prec, rec, beta=0.5)
    return {
        "total_rows": len(rows),
        "double_annotated": len(a1),
        "cohens_kappa": round(kappa, 4) if kappa is not None else None,
        "harm_proxy_tp": tp,
        "harm_proxy_fp": fp,
        "harm_proxy_fn": fn,
        "harm_proxy_tn": tn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f05": round(f05, 4),
    }


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--score" in args:
        idx = args.index("--score")
        csv_path = args[idx + 1]
        print(score_annotated_csv(csv_path))
    else:
        sanhw1_path = args[0] if args else os.path.join(SANHW1_DIR, "sanhw1.txt")
        out_csv = args[1] if len(args) > 1 else os.path.join(ROOT_DIR, "docs", "gold_400_sample.csv")
        all_entries = load_sanhw1_entries(sanhw1_path)
        sample_rows = build_stratified_sample(all_entries)
        write_sample_csv(sample_rows, out_csv)
        print(f"Wrote {len(sample_rows)} stratified rows to {out_csv}")
