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


_YARO_DVE_GUARDED_CONS = "kKgGcCwWqQtTpPbByrlvSzs"
_RE_YARO_DVE_GUARDED_DUP = re.compile(
    rf"([{_VOWELS}])([{_YARO_DVE_GUARDED_CONS}])\2(?=[{_ALL_CONSONANTS}])"
)
_RE_YARO_DVE_GUARDED_ASP = re.compile(
    rf"([{_VOWELS}])([{_YARO_DVE_GUARDED_CONS}])([{_YARO_DVE_GUARDED_CONS}])(?=[{_ALL_CONSONANTS}])"
)


def normalize_yaro_dve_guarded(key):
    """Issue #10 conditioned (HWN-H5): exclude nasals (n/m/N/Y/R) and d/D/j/J sandhi boundaries."""
    out = _RE_YARO_DVE_GUARDED_DUP.sub(r"\1\2", key)
    out = _RE_YARO_DVE_GUARDED_ASP.sub(_yaro_dve_asp_sub, out)
    return out


_AR_INDECLINABLE_SUFFIXES = ("antar", "punar", "prAtar", "svar", "ahar")
_AR_AGENT_SUFFIXES = ("tar", "kar", "har", "dar")


def is_conditioned_ar_stem(hw):
    """Issue #7 conditioned (HWN-H4): restrict ar$ -> f to -tar/-kar/-har/-dar stems, excluding indeclinables."""
    if not hw.endswith(_AR_AGENT_SUFFIXES):
        return False
    return not hw.endswith(_AR_INDECLINABLE_SUFFIXES)


def normalize_am_to_a(key):
    """Issue #12 prototype: normalize trailing 'am' to 'a'."""
    return _RE_AM_END.sub("a", key)


AP_ONLY_AM_DICTS = frozenset({"AP"})


def normalize_am_to_a_ap_only(key, dict_codes, existing_normkeys):
    """Issue #12 safe rule: drop trailing 'am' only for AP-only attested pairs.

    AP (Apte 1957) prints many neuter nouns with final -m (e.g. 'vanam')
    where other dictionaries use -a ('vana'). Verbs and indeclinables such
    as 'gam', 'nam', 'yam', 'aham', 'evam', 'svayam' all occur in other
    dictionaries, so restricting the rule to AP-only keys that already have
    a counterpart without -m leaves them untouched.
    """
    if not key.endswith("am"):
        return key
    if set(dict_codes) != AP_ONLY_AM_DICTS:
        return key
    if key[:-1] not in existing_normkeys:
        return key
    return key[:-1]


def evaluate_am_to_a_ap_only(entries):
    """Measure the AP-only 'am$ -> a' rule over (hw, dicts) entries."""
    existing_normkeys = {normalize_key(key) for key, _ in entries}
    changed = []
    protected = []
    for key, codes in entries:
        norm = normalize_key(key)
        if not norm.endswith("am"):
            continue
        updated = normalize_am_to_a_ap_only(norm, codes, existing_normkeys)
        if updated != norm:
            changed.append((key, norm, updated))
        else:
            protected.append(norm)
    return {
        "candidate_count": len(changed) + len(protected),
        "changed_count": len(changed),
        "protected_count": len(protected),
        "changed_sample": changed[:10],
    }


def load_sanhw1_entries(path):
    """Load (hw, set_of_dicts) pairs from sanhw1.txt."""
    entries = []
    with open(path, encoding="utf-8") as f:
        for lineno, raw_line in enumerate(f, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                continue
            hw, sep, dictstr = line.partition(":")
            if not sep or not hw or not dictstr:
                raise ValueError(
                    f"{path}:{lineno}: expected 'word:dicts' line, got {line!r}"
                )
            entries.append((hw, set(dictstr.split(","))))
    return entries


def compute_f_beta(precision, recall, beta=0.5):
    """Compute F_beta score; returns 0.0 when precision and recall are both 0."""
    if precision <= 0.0 and recall <= 0.0:
        return 0.0
    b2 = beta * beta
    denom = b2 * precision + recall
    if denom == 0.0:
        return 0.0
    return (1.0 + b2) * precision * recall / denom


def evaluate_issue_7(entries):
    """Evaluate Issue #7 (ar$ -> f and A$ -> f) with precision, harm rate, and F0.5.

    Silver-standard proxy:
    - Attested (TP proxy): candidate -f form appears in OPT_6_2_DICTS.
    - Unattested (FP / harm proxy): candidate -f form does NOT appear in OPT_6_2_DICTS
      (e.g., indeclinables like 'antar' -> 'antf', 'punar' -> 'punf', or feminine '-A' stems).
    - Same-dict collision: candidate -f form already exists in the same dictionary as the source.
    """
    opt62_f_words = {
        hw for hw, dicts in entries
        if hw.endswith("f") and (dicts & OPT_6_2_DICTS)
    }
    hw_to_dicts = {hw: dicts for hw, dicts in entries}

    def _eval_suffix(source_dicts, suffix_re, suffix_str, predicate=None):
        attested = []
        unattested = []
        same_dict_collisions = []
        for hw, dicts in entries:
            if hw.endswith(suffix_str) and (dicts & source_dicts):
                if predicate is not None and not predicate(hw):
                    continue
                cand = suffix_re.sub("f", hw)
                if cand in opt62_f_words:
                    attested.append((hw, cand))
                else:
                    unattested.append((hw, cand))
                cand_dicts = hw_to_dicts.get(cand)
                if cand_dicts and (dicts & source_dicts & cand_dicts):
                    same_dict_collisions.append((hw, cand, sorted(dicts & source_dicts & cand_dicts)))
        total = len(attested) + len(unattested)
        precision = len(attested) / total if total else 0.0
        harm_rate = len(unattested) / total if total else 0.0
        recall_proxy = len({cand for _, cand in attested}) / len(opt62_f_words) if opt62_f_words else 0.0
        f05 = compute_f_beta(precision, recall_proxy, beta=0.5)
        return {
            "attested": attested,
            "unattested": unattested,
            "same_dict_collisions": same_dict_collisions,
            "total_candidates": total,
            "precision": round(precision, 4),
            "harm_rate": round(harm_rate, 4),
            "recall_vs_opt62_f": round(recall_proxy, 4),
            "f05": round(f05, 4),
        }

    ar_res = _eval_suffix(OPT_6_1_DICTS, _RE_AR_END, "ar")
    ar_cond_res = _eval_suffix(OPT_6_1_DICTS, _RE_AR_END, "ar", predicate=is_conditioned_ar_stem)
    aa_res = _eval_suffix(OPT_6_3_DICTS, _RE_AA_END, "A")

    return {
        "opt62_f_count": len(opt62_f_words),
        "ar_attested": ar_res["attested"],
        "ar_unattested": ar_res["unattested"],
        "ar_metrics": {k: v for k, v in ar_res.items() if k not in ("attested", "unattested")},
        "ar_conditioned_metrics": {k: v for k, v in ar_cond_res.items() if k not in ("attested", "unattested")},
        "aa_attested": aa_res["attested"],
        "aa_unattested": aa_res["unattested"],
        "aa_metrics": {k: v for k, v in aa_res.items() if k not in ("attested", "unattested")},
    }


def evaluate_key_rule(entries, rule_fn):
    """Measure normkey collapses and same-dictionary collision harm on top of hwnorm1c.normalize_key().

    Silver-standard harm proxy:
    - A new merge group collapses >=2 distinct base normkeys into one proto normkey.
    - If any single dictionary D attests headwords from >=2 distinct base normkeys in that
      merged group, it is counted as a same-dictionary collision (harm / over-normalization proxy).
    """
    # Only the count of distinct base keys is reported, so a set suffices
    # (BUGHUNT L5: this was a defaultdict(list) holding every headword).
    base_keys = set()
    # proto_key -> base_key -> list of (hw, dicts)
    proto_buckets = defaultdict(lambda: defaultdict(list))
    changed_examples = []

    for hw, dicts in entries:
        base_key = normalize_key(hw)
        proto_key = rule_fn(base_key)
        base_keys.add(base_key)
        proto_buckets[proto_key][base_key].append((hw, dicts))
        if proto_key != base_key:
            changed_examples.append((hw, base_key, proto_key))

    new_merges = []
    same_dict_collision_groups = []
    for pk, by_base in proto_buckets.items():
        if len(by_base) <= 1:
            continue
        hws = [hw for items in by_base.values() for hw, _ in items]
        new_merges.append((pk, hws))

        # Check if any single dictionary appears in >=2 distinct base_key buckets
        dict_to_base_keys = defaultdict(set)
        for bk, items in by_base.items():
            for _hw, dicts in items:
                for d in dicts:
                    dict_to_base_keys[d].add(bk)
        colliding_dicts = sorted(d for d, bks in dict_to_base_keys.items() if len(bks) > 1)
        if colliding_dicts:
            same_dict_collision_groups.append((pk, sorted(by_base.keys()), colliding_dicts[:5]))

    total_headwords = len(entries)
    new_merges_count = len(new_merges)
    collision_count = len(same_dict_collision_groups)
    cross_dict_only = new_merges_count - collision_count
    silver_precision = cross_dict_only / new_merges_count if new_merges_count else 0.0
    harm_rate = collision_count / new_merges_count if new_merges_count else 0.0

    return {
        "total_headwords": total_headwords,
        "base_normkeys": len(base_keys),
        "proto_normkeys": len(proto_buckets),
        "keys_changed": len(changed_examples),
        "change_rate": round(len(changed_examples) / total_headwords, 6) if total_headwords else 0.0,
        "new_merges_count": new_merges_count,
        "cross_dict_only_merges": cross_dict_only,
        "same_dict_collision_groups": collision_count,
        "silver_precision": round(silver_precision, 4),
        "harm_rate": round(harm_rate, 4),
        "new_merges_sample": new_merges[:10],
        "same_dict_collision_sample": same_dict_collision_groups[:10],
        "changed_sample": changed_examples[:10],
    }


if __name__ == "__main__":
    import json
    import sys

    args = sys.argv[1:]
    as_json = "--json" in args
    pos_args = [a for a in args if a != "--json"]
    sanhw1_path = pos_args[0] if pos_args else "sanhw1/sanhw1.txt"
    all_entries = load_sanhw1_entries(sanhw1_path)

    res7 = evaluate_issue_7(all_entries)
    res10 = evaluate_key_rule(all_entries, normalize_yaro_dve)
    res10_guarded = evaluate_key_rule(all_entries, normalize_yaro_dve_guarded)
    res12 = evaluate_key_rule(all_entries, normalize_am_to_a)
    res12_ap_only = evaluate_am_to_a_ap_only(all_entries)

    if as_json:
        summary = {
            "total_headwords": len(all_entries),
            "issue_7": {
                "opt62_f_count": res7["opt62_f_count"],
                "ar_metrics": {k: v for k, v in res7["ar_metrics"].items() if k != "same_dict_collisions"},
                "ar_conditioned_metrics": {k: v for k, v in res7["ar_conditioned_metrics"].items() if k != "same_dict_collisions"},
                "aa_metrics": {k: v for k, v in res7["aa_metrics"].items() if k != "same_dict_collisions"},
            },
            "issue_10_yaro_dve": {k: v for k, v in res10.items() if not k.endswith("_sample")},
            "issue_10_yaro_dve_guarded": {k: v for k, v in res10_guarded.items() if not k.endswith("_sample")},
            "issue_12_am_to_a": {k: v for k, v in res12.items() if not k.endswith("_sample")},
            "issue_12_am_to_a_ap_only": {k: v for k, v in res12_ap_only.items() if not k.endswith("_sample")},
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"Loaded {len(all_entries)} headwords from {sanhw1_path}")
        print("\n=== Issue #7 (rkArAnta: ar$/A$ -> f) ===")
        print(f"Option 6.2 -f headwords: {res7['opt62_f_count']}")
        print("  ar metrics:", {k: v for k, v in res7["ar_metrics"].items() if k != "same_dict_collisions"})
        print("  ar attested sample:", res7["ar_attested"][:10])
        print("  ar unattested sample:", res7["ar_unattested"][:10])
        print("  A metrics:", {k: v for k, v in res7["aa_metrics"].items() if k != "same_dict_collisions"})
        print("  A attested sample:", res7["aa_attested"][:10])

        print("\n=== Issue #10 (yaro dve) ===")
        print({k: v for k, v in res10.items() if k != "changed_sample"})

        print("\n=== Issue #12 (am$ -> a) ===")
        print({k: v for k, v in res12.items() if k != "changed_sample"})
        print("AP-only attested-pair rule:", {k: v for k, v in res12_ap_only.items() if k != "changed_sample"})
