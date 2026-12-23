# -*- coding: utf-8 -*-
"""HWN-H10: Brill-Moore-style learned generic rewrites from committed collapse pairs.

Learns generic substitution operations from the committed variant groups in
sanhw1/hwnorm1c.txt (distinct headwords sharing one normkey), ranks them by
support, and scores the top-K learned ruleset with the SAME silver-standard
harness used for the hand-crafted candidate rules (norm_prototypes.py:
evaluate_key_rule -> silver_precision / harm_rate / new_merges_count).

Method notes:
- Within-group differences re-derive ops the committed pipeline already applies;
  under evaluate_key_rule they self-eliminate (they merge no further distinct
  base normkeys). The measured value comes from GENERALIZATION: a learned op
  applied to base keys the committed pipeline never merged (the Brill & Moore
  2000 noisy-channel shape, aclanthology.org/P00-1037).
- Silver harm proxy and denominators are unchanged from the committed harness;
  no shipping gate is touched or relaxed (two-gates principle, H825).
- Fence honoured: this mines committed collapse pairs, NOT unattested headword
  mining (refuted: T2607-01, 38.6% precision).

Dictionary-set conditioning (the 23-12-2026 queue item, Rank 5): hand rule #7
earns its F0.5 by restricting candidates to the normalization.pdf dictionary
sets (OPT_6_1/6_2/6_3). The learned analogue gates each op to its SUPPORT
DICTIONARIES — the union of dict codes of the hwnorm1c groups that yielded the
op — and applies the op only to base normkeys attested in at least one of them.
Conditioning operates at base-key granularity with the key's attestation taken
as the union over all dictionaries listing it: that is the faithful-to-
production model, since a promoted rule rewrites at key level in hwnorm1c and
the same-dict collision harm is then measured at dictionary level by the
unchanged harness. The naive (unconditioned) variant stays refuted; this
re-score tests whether support-dict conditioning changes that verdict.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict

from hwnorm1c import normalize_key
from norm_prototypes import (
    _RE_AM_END,
    _RE_AR_END,
    evaluate_key_rule,
    load_sanhw1_entries,
    normalize_yaro_dve_guarded,
)

# Sentinels for string boundaries; SLP1 keys are ASCII letters only.
START = "^"
END = "$"


def load_hwnorm1c_groups_full(path):
    """Parse collapse-group lines into (groups, group_dicts, stats).

    Same parsing contract as :func:`load_hwnorm1c_groups` (malformed lines and
    segments skipped and counted), plus per-group dictionary sets: each
    segment carries `key:dicts` with comma-separated dict codes, and
    `group_dicts[normkey]` is the union over all segments of the line
    (updated, so duplicate normkey lines union rather than overwrite).
    """
    groups = {}
    group_dicts = defaultdict(set)
    skipped_lines = 0
    skipped_segments = 0
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            segments = line.split(";")
            head = segments[0].split(":")
            if len(head) != 3:
                skipped_lines += 1
                continue
            normkey, key0, head_dicts = head
            keys = {key0}
            group_dicts[normkey].update(d for d in head_dicts.split(",") if d)
            for seg in segments[1:]:
                parts = seg.split(":")
                if len(parts) != 2 or not parts[0]:
                    skipped_segments += 1
                    continue
                keys.add(parts[0])
                group_dicts[normkey].update(d for d in parts[1].split(",") if d)
            groups[normkey] = keys
    stats = {"lines_total": total, "lines_skipped_malformed": skipped_lines,
             "segments_skipped_malformed": skipped_segments,
             "groups": len(groups)}
    return groups, group_dicts, stats


def load_hwnorm1c_groups(path):
    """Back-compat wrapper: (groups, stats) without per-group dict sets."""
    groups, _group_dicts, stats = load_hwnorm1c_groups_full(path)
    return groups, stats


def _edit_script(a, b):
    """Levenshtein alignment backtrace: list of (i, x, y) unit edits on a.

    Each edit is (position_in_a, source_chars, target_chars) with
    len(x) + len(y) == 1 (unit substitution / deletion / insertion).
    """
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1,
                           dp[i - 1][j - 1] + cost)
    edits = []
    i, j = m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            edits.append((i - 1, a[i - 1], ""))
            i -= 1
        elif j > 0 and dp[i][j] == dp[i][j - 1] + 1:
            edits.append((i, "", b[j - 1]))
            j -= 1
        else:
            edits.append((i - 1, a[i - 1], b[j - 1]))
            i, j = i - 1, j - 1
    edits.reverse()
    return edits


def op_from_edit(a, pos, x, y):
    """Generalize one unit edit at pos in `a` into a context-bounded rewrite.

    Op shape: (left, x, right, y) where left/right are the immediately
    adjacent source characters, or START/END sentinels at boundaries.
    """
    left = a[pos - 1] if pos - 1 >= 0 else START
    right_idx = pos + len(x)
    right = a[right_idx] if right_idx < len(a) else END
    return (left, x, right, y)


def op_pattern(op):
    """Compile an op to a regex over SLP1 keys that ENFORCES both contexts.

    The left context is a fixed-width lookbehind (or '^' anchor at string
    start); the right context a lookahead (or '$' anchor at string end).
    Only the x-chars themselves are matched and replaced, so the contexts
    survive the rewrite.
    """
    left, x, right, _y = op
    pat = ""
    if left == START:
        pat += "^"
    elif left:
        pat += "(?<=" + re.escape(left) + ")"
    pat += re.escape(x)
    if right == END:
        pat += "$"
    elif right:
        pat += "(?=" + re.escape(right) + ")"
    return pat


def op_replacement(_op, y):
    return y


def learn_ops(groups, max_group_size=8, max_pairs_per_group=6, group_dicts=None):
    """Count per-op support (# distinct normkey groups yielding the op).

    Per group, every non-representative key is aligned to the representative
    (the lexicographically shortest key); oversized groups are skipped and
    counted, pairs per group capped.

    When `group_dicts` (normkey -> dict-code set) is passed, the fourth return
    value maps each op to the UNION of the supporting groups' dictionary codes
    — the learned analogue of the hand rules' OPT_6_* source-dictionary sets.
    """
    op_groups = defaultdict(set)
    op_example = {}
    op_dictsets = defaultdict(set)
    stats = {"align_groups_used": 0, "align_groups_skipped_oversize": 0,
             "pairs_aligned": 0, "pairs_with_edits": 0}
    for normkey, keys in groups.items():
        if len(keys) < 2:
            continue
        if len(keys) > max_group_size:
            stats["align_groups_skipped_oversize"] += 1
            continue
        rep = normkey if normkey in keys else min(keys, key=lambda k: (len(k), k))
        n_pairs = 0
        used_ops = set()
        for key in sorted(keys):
            if key == rep or n_pairs >= max_pairs_per_group:
                continue
            n_pairs += 1
            stats["pairs_aligned"] += 1
            for pos, x, y in _edit_script(key, rep):
                stats["pairs_with_edits"] += 1
                op = op_from_edit(key, pos, x, y)
                op_groups[op].add(normkey)
                used_ops.add(op)
                op_example.setdefault(op, (key, rep))
        if n_pairs:
            stats["align_groups_used"] += 1
            if group_dicts is not None:
                for op in used_ops:
                    op_dictsets[op].update(group_dicts.get(normkey, ()))
    support = {op: len(gsets) for op, gsets in op_groups.items()}
    ranked = sorted(support.items(), key=lambda kv: (-kv[1], kv[0]))
    frozen_dicts = {op: frozenset(ds) for op, ds in op_dictsets.items()}
    return ranked, op_example, stats, frozen_dicts


def build_rule_fn(ranked_ops):
    """First-match cascade: apply the highest-support op that matches and changes the key."""
    compiled = [(op, re.compile(op_pattern(op)), op[3]) for op, _sup in ranked_ops]

    def rule_fn(key):
        for _op, pat, y in compiled:
            new_key = pat.sub(y, key, count=1)
            if new_key != key:
                return new_key
        return key

    return rule_fn


def compute_base_key_dicts(entries):
    """Map base normkey -> union of dict codes over every headword mapping to it.

    The faithful-to-production granularity for dictionary-set conditioning: a
    promoted rule rewrites at key level, and a key's attestation is the union
    over all dictionaries listing any headword that normalizes to it.
    """
    base_key_dicts = defaultdict(set)
    for hw, dicts in entries:
        base_key_dicts[normalize_key(hw)].update(dicts)
    return {bk: frozenset(ds) for bk, ds in base_key_dicts.items()}


def build_conditioned_rule_fn(ranked_ops, op_dictsets, base_key_dicts):
    """Support-dictionary-conditioned first-match cascade.

    An op fires on a base key only when the key's attesting dictionaries
    intersect the op's support dictionaries (the union of dict codes of the
    hwnorm1c groups that yielded the op) — the learned analogue of hand rule
    #7's OPT_6_1_DICTS gate. Ops whose support set is empty never fire.
    Cascade order and first-match semantics are identical to build_rule_fn.
    """
    compiled = [
        (op, re.compile(op_pattern(op)), op[3], op_dictsets.get(op, frozenset()))
        for op, _sup in ranked_ops
    ]

    def rule_fn(key):
        entry_dicts = base_key_dicts.get(key)
        if not entry_dicts:
            return key
        for _op, pat, y, sup_dicts in compiled:
            if not (entry_dicts & sup_dicts):
                continue
            new_key = pat.sub(y, key, count=1)
            if new_key != key:
                return new_key
        return key

    return rule_fn


def hand_rule_ar_f(key):
    return _RE_AR_END.sub("f", key)


def hand_rule_am_a(key):
    return _RE_AM_END.sub("a", key)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sanhw1", nargs="?", default="sanhw1/sanhw1.txt")
    parser.add_argument("hwnorm1c", nargs="?", default="sanhw1/hwnorm1c.txt")
    parser.add_argument("--top-k", type=int, default=25)
    parser.add_argument("--min-support", type=int, default=5)
    parser.add_argument("--condition", action="store_true",
                        help="also re-score support-dictionary-conditioned "
                             "rulesets (top-k, top-2k, all at min-support)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    entries = load_sanhw1_entries(args.sanhw1)
    groups, group_dicts, group_stats = load_hwnorm1c_groups_full(args.hwnorm1c)
    ranked, op_example, learn_stats, op_dictsets = learn_ops(
        groups, group_dicts=group_dicts)
    usable = [(op, sup) for op, sup in ranked if sup >= args.min_support]
    top = usable[: args.top_k]
    learned_rule_fn = build_rule_fn(top)

    learned = evaluate_key_rule(entries, learned_rule_fn)
    hand = {
        "issue7_ar_to_f": evaluate_key_rule(entries, hand_rule_ar_f),
        "issue12_am_to_a": evaluate_key_rule(entries, hand_rule_am_a),
        "issue10_yaro_dve_guarded": evaluate_key_rule(entries, normalize_yaro_dve_guarded),
    }

    conditioned = {}
    naive_extra = {}
    if args.condition:
        base_key_dicts = compute_base_key_dicts(entries)
        rulesets = [
            ("topk", top),
            ("top2k", usable[: 2 * args.top_k]),
            ("all_minsupport", usable),
        ]
        # naive counterparts at each ruleset size: isolates the conditioning
        # effect from the ruleset-size effect on the same run
        for label, ops in rulesets:
            m = evaluate_key_rule(entries, build_rule_fn(ops))
            naive_extra[f"learned_{label}_naive"] = {
                "ops": len(ops),
                "keys_changed": m["keys_changed"],
                "new_merges_count": m["new_merges_count"],
                "cross_dict_only_merges": m["cross_dict_only_merges"],
                "same_dict_collision_groups": m["same_dict_collision_groups"],
                "silver_precision": m["silver_precision"],
                "harm_rate": m["harm_rate"],
                "new_merges_sample": m["new_merges_sample"][:10],
                "same_dict_collision_sample": m["same_dict_collision_sample"][:10],
            }
        for label, ops in rulesets:
            rule_fn = build_conditioned_rule_fn(ops, op_dictsets, base_key_dicts)
            metrics = evaluate_key_rule(entries, rule_fn)
            conditioned[f"learned_{label}_conditioned"] = {
                "ops": len(ops),
                "keys_changed": metrics["keys_changed"],
                "new_merges_count": metrics["new_merges_count"],
                "cross_dict_only_merges": metrics["cross_dict_only_merges"],
                "same_dict_collision_groups": metrics["same_dict_collision_groups"],
                "silver_precision": metrics["silver_precision"],
                "harm_rate": metrics["harm_rate"],
                "new_merges_sample": metrics["new_merges_sample"][:10],
                "same_dict_collision_sample": metrics["same_dict_collision_sample"][:10],
            }
        # per-op support-dictionary sets for the measured top-k (provenance of the gate)
        top_op_dictsets = {
            ":".join(op): sorted(op_dictsets.get(op, ()))
            for op, _sup in top
        }

    result = {
        "hypothesis": "HWN-H10",
        "ancestor_paper": "Brill & Moore 2000, ACL (P00-1037)",
        "denominators": {
            "sanhw1_entries": len(entries),
            **group_stats,
            **learn_stats,
            "ops_total_distinct": len(ranked),
            "ops_at_min_support": len(usable),
            "top_k": len(top),
            "min_support": args.min_support,
        },
        "learned_topk_metrics": learned,
        "hand_rules_metrics": hand,
        "top_ops": [
            {"op": list(op), "support": sup, "example_pair": op_example.get(op)}
            for op, sup in top
        ],
    }
    if args.condition:
        result["naive_ruleset_metrics"] = naive_extra
        result["conditioned_metrics"] = conditioned
        result["top_op_support_dicts"] = top_op_dictsets
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        d = result["denominators"]
        lm = learned
        print(f"HWN-H10 learned rewrites (top {d['top_k']}, support >= "
              f"{d['min_support']}) on {d['sanhw1_entries']} entries:")
        print(f"  new_merges={lm['new_merges_count']} "
              f"silver_precision={lm['silver_precision']} "
              f"harm_rate={lm['harm_rate']}")
        for name, hm in hand.items():
            print(f"  [hand] {name}: new_merges={hm['new_merges_count']} "
                  f"silver_precision={hm['silver_precision']} "
                  f"harm_rate={hm['harm_rate']}")
        for name, nm in naive_extra.items():
            print(f"  [naive] {name} ({nm['ops']} ops): "
                  f"new_merges={nm['new_merges_count']} "
                  f"silver_precision={nm['silver_precision']} "
                  f"harm_rate={nm['harm_rate']}")
        for name, cm in conditioned.items():
            print(f"  [conditioned] {name} ({cm['ops']} ops): "
                  f"new_merges={cm['new_merges_count']} "
                  f"silver_precision={cm['silver_precision']} "
                  f"harm_rate={cm['harm_rate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
