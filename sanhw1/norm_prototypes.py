# -*- coding: utf-8 -*-
"""Prototype normalization rules for issues #7, #10, and #12.

Non-production prototypes for evaluating candidate rules against sanhw1/sanhw1.txt
before deciding whether to integrate them into sanhw1/hwnorm1c.py.
"""
import re
from collections import defaultdict

from hwnorm1c import normalize_key, rxX_helper_data

# Issue #7: Convention 6 (rkArAnta / -f stems) dictionary sets from normalization.pdf
OPT_6_1_DICTS = frozenset({"BHS", "CCS", "PW", "PWG", "SCH"})
OPT_6_2_DICTS = frozenset({
    "ACC", "AP", "AP90", "BEN", "BOP", "BUR", "CAE", "GRA", "GST", "IEG",
    "INM", "MD", "MW", "MW72", "PD", "SHS", "STC", "VCP", "VEI", "WIL", "YAT",
})
OPT_6_3_DICTS = frozenset({"PUI", "SKD"})

# Issue #10: yaro dve (Panini 8.4.47 anaci ca) — geminate consonant after vowel before consonant
_VOWELS = "aAiIuUfFxXeEoO"
_YAR_CONSONANTS = "kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzs"  # all consonants except h
_ALL_CONSONANTS = _YAR_CONSONANTS + "h"

_RE_YARO_DVE_DUP = re.compile(
    rf"([{_VOWELS}])([{_YAR_CONSONANTS}])\2(?=[{_ALL_CONSONANTS}])"
)
_RE_YARO_DVE_ASP = re.compile(
    rf"([{_VOWELS}])([{_YAR_CONSONANTS}])([{_YAR_CONSONANTS}])(?=[{_ALL_CONSONANTS}])"
)
_RE_AM_END = re.compile(r"am$")
_RE_AR_END = re.compile(r"ar$")
_RE_AA_END = re.compile(r"A$")


def _yaro_dve_asp_sub(match):
    v, x, cap_x = match.group(1), match.group(2), match.group(3)
    if rxX_helper_data.get(x) == cap_x:
        return v + cap_x
    return v + x + cap_x


def normalize_yaro_dve(key):
    """Issue #10 prototype: collapse V + C + C (+ C2) -> V + C (+ C2) and V + x + X (+ C2) -> V + X (+ C2)."""
    out = _RE_YARO_DVE_DUP.sub(r"\1\2", key)
    out = _RE_YARO_DVE_ASP.sub(_yaro_dve_asp_sub, out)
    return out


def normalize_am_to_a(key):
    """Issue #12 prototype: normalize trailing 'am' to 'a'."""
    return _RE_AM_END.sub("a", key)


def load_sanhw1_entries(path):
    """Load (hw, set_of_dicts) pairs from sanhw1.txt."""
    entries = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line:
                continue
            hw, dictstr = line.split(":", 1)
            entries.append((hw, set(dictstr.split(","))))
    return entries


def evaluate_issue_7(entries):
    """Evaluate Issue #7 (ar$ -> f and A$ -> f) using dictionary-group attestation."""
    opt62_f_words = {
        hw for hw, dicts in entries
        if hw.endswith("f") and (dicts & OPT_6_2_DICTS)
    }

    ar_attested = []
    ar_unattested = []
    for hw, dicts in entries:
        if hw.endswith("ar") and (dicts & OPT_6_1_DICTS):
            cand = _RE_AR_END.sub("f", hw)
            if cand in opt62_f_words:
                ar_attested.append((hw, cand))
            else:
                ar_unattested.append((hw, cand))

    aa_attested = []
    aa_unattested = []
    for hw, dicts in entries:
        if hw.endswith("A") and (dicts & OPT_6_3_DICTS):
            cand = _RE_AA_END.sub("f", hw)
            if cand in opt62_f_words:
                aa_attested.append((hw, cand))
            else:
                aa_unattested.append((hw, cand))

    return {
        "opt62_f_count": len(opt62_f_words),
        "ar_attested": ar_attested,
        "ar_unattested": ar_unattested,
        "aa_attested": aa_attested,
        "aa_unattested": aa_unattested,
    }


def evaluate_key_rule(entries, rule_fn):
    """Measure new normkey collapses added on top of hwnorm1c.normalize_key()."""
    base_groups = defaultdict(list)
    proto_groups = defaultdict(list)
    changed_examples = []

    for hw, _dicts in entries:
        base_key = normalize_key(hw)
        proto_key = rule_fn(base_key)
        base_groups[base_key].append(hw)
        proto_groups[proto_key].append(hw)
        if proto_key != base_key:
            changed_examples.append((hw, base_key, proto_key))

    new_merges = [
        (pk, hws) for pk, hws in proto_groups.items()
        if len({normalize_key(hw) for hw in hws}) > 1
    ]
    return {
        "base_normkeys": len(base_groups),
        "proto_normkeys": len(proto_groups),
        "keys_changed": len(changed_examples),
        "new_merges_count": len(new_merges),
        "new_merges_sample": new_merges[:15],
        "changed_sample": changed_examples[:15],
    }


if __name__ == "__main__":
    import sys

    sanhw1_path = sys.argv[1] if len(sys.argv) > 1 else "sanhw1/sanhw1.txt"
    all_entries = load_sanhw1_entries(sanhw1_path)
    print(f"Loaded {len(all_entries)} headwords from {sanhw1_path}")

    res7 = evaluate_issue_7(all_entries)
    print("\n=== Issue #7 (rkArAnta: ar$/A$ -> f) ===")
    print(f"Option 6.2 -f headwords: {res7['opt62_f_count']}")
    print(f"Option 6.1 -ar attested in 6.2: {len(res7['ar_attested'])}, unattested: {len(res7['ar_unattested'])}")
    print("  ar attested sample:", res7["ar_attested"][:10])
    print("  ar unattested sample:", res7["ar_unattested"][:10])
    print(f"Option 6.3 -A attested in 6.2: {len(res7['aa_attested'])}, unattested: {len(res7['aa_unattested'])}")
    print("  A attested sample:", res7["aa_attested"][:10])

    res10 = evaluate_key_rule(all_entries, normalize_yaro_dve)
    print("\n=== Issue #10 (yaro dve) ===")
    print(res10)

    res12 = evaluate_key_rule(all_entries, normalize_am_to_a)
    print("\n=== Issue #12 (am$ -> a) ===")
    print(res12)
