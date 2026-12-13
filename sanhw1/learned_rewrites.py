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


def load_hwnorm1c_groups(path):
    """Parse collapse-group lines into normkey -> set(keys).

    Real format (one line per group): `normkey:normkey:D1,D2;variant:dicts;...`
    — the head segment repeats the normkey, then `;`-separated variant
    segments `key:dicts`. Malformed head lines and malformed variant segments
    are skipped and counted, never silently dropped.
    """
    groups = {}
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
            normkey, key0, _dicts = head
            keys = {key0}
            for seg in segments[1:]:
                parts = seg.split(":")
                if len(parts) != 2 or not parts[0]:
                    skipped_segments += 1
                    continue
                keys.add(parts[0])
            groups[normkey] = keys
    stats = {"lines_total": total, "lines_skipped_malformed": skipped_lines,
             "segments_skipped_malformed": skipped_segments,
             "groups": len(groups)}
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


def learn_ops(groups, max_group_size=8, max_pairs_per_group=6):
    """Count per-op support (# distinct normkey groups yielding the op).

    Per group, every non-representative key is aligned to the representative
    (the lexicographically shortest key); oversized groups are skipped and
    counted, pairs per group capped.
    """
    op_groups = defaultdict(set)
    op_example = {}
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
    support = {op: len(gsets) for op, gsets in op_groups.items()}
    ranked = sorted(support.items(), key=lambda kv: (-kv[1], kv[0]))
    return ranked, op_example, stats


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
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    entries = load_sanhw1_entries(args.sanhw1)
    groups, group_stats = load_hwnorm1c_groups(args.hwnorm1c)
    ranked, op_example, learn_stats = learn_ops(groups)
    usable = [(op, sup) for op, sup in ranked if sup >= args.min_support]
    top = usable[: args.top_k]
    learned_rule_fn = build_rule_fn(top)

    learned = evaluate_key_rule(entries, learned_rule_fn)
    hand = {
        "issue7_ar_to_f": evaluate_key_rule(entries, hand_rule_ar_f),
        "issue12_am_to_a": evaluate_key_rule(entries, hand_rule_am_a),
        "issue10_yaro_dve_guarded": evaluate_key_rule(entries, normalize_yaro_dve_guarded),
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
