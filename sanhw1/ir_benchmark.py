# -*- coding: utf-8 -*-
"""HWN-H8: two-tier soft lookup — 1,000-query IR benchmark + MRR@5 comparison.

Derives a frozen, deterministic extrinsic IR testbed from committed data and
compares BINARY hwnorm1c collapse lookup against the TWO-TIER soft lookup the
agenda hypothesis proposes (HWN-H8):

  - Tier 1 ("stages 2-4 exact"): the committed normalize_key cascade MINUS the
    four final-vowel-stripping rules (aM/aH/uH/iH) — the stage-5 family that
    carries 12.61% collision harm and 93.6% of all hwnorm1c collisions
    (stage_funnel V1). Tier-1 key equality = low-harm collapse.
  - Tier 2: the full stage-5 collapse as a RANKED FALLBACK.

Benchmark conventions (all deterministic, no hand labels):

  - Query strata (seeded RNG, frozen CSV artifact):
      A (600) citation-form queries — surface headwords from non-trivial
              binary collapse groups (|G5| >= 2), band-weighted;
      B (300) inflected typing queries — stage-5-REVERSED forms of a/u/i-final
              sources (S -> S+'H' / S+'M', the committed stripping family's
              exact reverse), band-weighted;
      C (100) post-r gemination typing queries — rC -> rCC reversal of sources
              with a post-r single consonant (the rxx rule's exact reverse).
  - Gold (learner-read contract: "exact headword searches rank exact matches
    first while still surfacing -aH/-aM citation variants below"):
      gold form = the query string itself IF it exists as a headword, ELSE the
      source lemma the query was derived from. Relevant entries = entries
      whose headword equals the gold form.
  - Systems share the candidate universe (G5(Q)) and the frequency signal
    (DCS-2021 freqBand, bandingRule: 5=very-common ... 1=hapax, missing=0);
    they differ ONLY in the tier-provenance signal:
      binary  : rank by (freqBand desc, hw asc)
      two-tier: rank by (tier1_match desc [k24(hw) == k24(Q)], freqBand desc,
                hw asc) — tier-1 members above stage-5-only members.
    This isolates the value of stage provenance that pure collapse discards;
    no surface-exactness shortcut is given to either system.
  - Metrics @5: MRR (RR of the first gold-form entry), Recall@1, Recall@5,
    GroupRecall@5 (mean fraction of the source G5 group surfaced in top-5 —
    the fallback-utility non-degradation axis).

Reproduce:

    python3 sanhw1/ir_benchmark.py sanhw1/sanhw1.txt \
        --dcs ~/Documents/GitHub/csl-atlas/data/dcs/dcs_lemma_summary.json \
        --json

The frozen query artifact lands at data/hwn_h8/ir_benchmark_1000.csv
(--freeze-csv, committed); re-running the committed script against it with
--queries replays the exact sample. No shipping gate is touched (two-gates,
H825): hwnorm1c.py and its invariant tests are read-only inputs here.
"""
import argparse
import csv
import json
import os
import random
import sys
from collections import defaultdict

from hwnorm1c import (
    ant_at,
    homorganic_nasal,
    normalize_key,
    normalize_key_C,
    rxx_rx,
    rxX_rX,
    ttr_tr,
)
from norm_prototypes import load_sanhw1_entries

SEED = 20261223
STRAUM_A_N = 600
STRATUM_B_N = 300
STRATUM_C_N = 100
TOP_K = 5

_R_CONS = "kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsHM"


def tier1_key(a):
    """Committed normalize_key cascade minus the stage-5 family (aM/aH/uH/iH).

    Rule order preserved from normalize_key; only the four final-vowel
    stripping rules are skipped, so low-harm stages 2-4 still collapse
    (homorganic nasal, post-r gemination/aspiration, ttr, -ant, candrata C).
    """
    for f in (homorganic_nasal, rxx_rx, rxX_rX, ttr_tr, ant_at, normalize_key_C):
        a = f(a)
    return a


def load_dcs_bands(path):
    """SLP1 lemma -> freqBand (5=very-common ... 1=hapax); missing file -> {}."""
    if not path or not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {lemma: entry.get("freqBand", 0)
            for lemma, entry in data.get("lemmas", {}).items()}


def reverse_rxx(hw):
    """Reverse the rxx rule once: first post-r single consonant -> doubled.

    Returns None when the headword has no reversible rC site (r followed by a
    consonant that is not already doubled).
    """
    for i, ch in enumerate(hw):
        if ch == "r" and i + 1 < len(hw) and hw[i + 1] in _R_CONS:
            nxt = hw[i + 1]
            if i + 2 < len(hw) and hw[i + 2] == nxt:
                continue  # already doubled — rxx output, nothing to reverse
            return hw[: i + 1] + nxt + hw[i + 1 :]
    return None


def derive_queries(entries, bands, seed=SEED):
    """Stratified, band-weighted, deterministic 1,000-query derivation.

    Returns a list of dicts: query_id, stratum, query_form, source_hw,
    source_freq_band, gold_form, source_k5, source_k24, source_group_size5.
    Pools are sorted lexicographically before sampling so the sample is
    independent of dict iteration order.
    """
    rng = random.Random(seed)
    hw_set = {hw for hw, _ds in entries}
    k5_groups = defaultdict(list)
    for hw, _ds in entries:
        k5_groups[normalize_key(hw)].append(hw)
    for members in k5_groups.values():
        members.sort()

    def band(hw):
        return bands.get(hw, 0)

    def weight(hw):
        return band(hw) + 1  # unattested still sampleable at weight 1

    def gold_form(q, s):
        return q if q in hw_set else s

    queries = []

    # --- Stratum A: citation-form queries from non-trivial collapse groups ---
    pool_a = sorted({hw for members in k5_groups.values() if len(members) >= 2
                     for hw in members})
    seen = set()
    while len([q for q in queries if q["stratum"] == "A"]) < STRAUM_A_N:
        s = rng.choices(pool_a, weights=[weight(w) for w in pool_a], k=1)[0]
        if s in seen:
            continue
        seen.add(s)
        k5 = normalize_key(s)
        queries.append({
            "query_id": len(queries) + 1, "stratum": "A", "query_form": s,
            "source_hw": s, "source_freq_band": band(s), "gold_form": gold_form(s, s),
            "source_k5": k5, "source_k24": tier1_key(s),
            "source_group_size5": len(k5_groups[k5]),
        })

    # --- Stratum B: stage-5-reversed inflected typing queries ---
    pool_b = sorted(hw for hw, _ds in entries if hw.endswith(("a", "u", "i")))
    seen_b = set()
    while len([q for q in queries if q["stratum"] == "B"]) < STRATUM_B_N:
        s = rng.choices(pool_b, weights=[weight(w) for w in pool_b], k=1)[0]
        if s.endswith("a"):
            q = s + ("H" if rng.random() < 0.5 else "M")
        else:  # u / i finals: the uH / iH rules' reverse
            q = s + "H"
        if q in seen_b:
            continue
        seen_b.add(q)
        queries.append({
            "query_id": len(queries) + 1, "stratum": "B", "query_form": q,
            "source_hw": s, "source_freq_band": band(s),
            "gold_form": gold_form(q, s), "source_k5": normalize_key(s),
            "source_k24": tier1_key(s),
            "source_group_size5": len(k5_groups[normalize_key(s)]),
        })

    # --- Stratum C: post-r gemination typing queries (rxx reverse) ---
    pool_c = sorted({(hw, reverse_rxx(hw)) for hw, _ds in entries
                     if reverse_rxx(hw) is not None})
    seen_c = set()
    while len([q for q in queries if q["stratum"] == "C"]) < STRATUM_C_N:
        source, q = pool_c[rng.randrange(len(pool_c))]
        if q in seen_c:
            continue
        seen_c.add(q)
        queries.append({
            "query_id": len(queries) + 1, "stratum": "C",
            "query_form": q, "source_hw": source,
            "source_freq_band": band(source), "gold_form": gold_form(q, source),
            "source_k5": normalize_key(source), "source_k24": tier1_key(source),
            "source_group_size5": len(k5_groups[normalize_key(source)]),
        })

    for i, q in enumerate(queries, 1):
        q["query_id"] = i
    return queries


def rank_candidates(candidates, query_k24, bands):
    """Return the two rankings over one candidate universe.

    candidates: list of headwords in G5(Q). binary: (band desc, hw asc).
    two-tier: (tier1_match desc, band desc, hw asc). Both deterministic.
    """
    binary = sorted(candidates, key=lambda hw: (-bands.get(hw, 0), hw))
    two_tier = sorted(
        candidates,
        key=lambda hw: (0 if tier1_key(hw) == query_k24 else 1,
                        -bands.get(hw, 0), hw))
    return binary, two_tier


def metrics_for_query(ranked, gold_form, group_members, k=TOP_K):
    """MRR / Recall@1 / Recall@5 / GroupRecall@5 for one ranking (top-k)."""
    top = ranked[:k]
    rr = 0.0
    for rank, hw in enumerate(top, 1):
        if hw == gold_form:
            rr = 1.0 / rank
            break
    hit1 = 1.0 if top and top[0] == gold_form else 0.0
    hit5 = 1.0 if gold_form in top else 0.0
    group_set = set(group_members)
    group_recall = len(group_set & set(top)) / len(group_set) if group_set else 0.0
    return rr, hit1, hit5, group_recall


def run_benchmark(queries, entries, bands):
    """Evaluate both systems over the query set; per-stratum + overall rows."""
    k5_groups = defaultdict(list)
    for hw, _ds in entries:
        k5_groups[normalize_key(hw)].append(hw)
    for members in k5_groups.values():
        members.sort()

    def evaluate(rows):
        n = len(rows)
        if not n:
            return {"n": 0}
        agg = {"mrr": 0.0, "recall1": 0.0, "recall5": 0.0, "group_recall5": 0.0}
        agg_t = dict(agg)
        changed = 0
        for q in rows:
            members = k5_groups.get(q["source_k5"], [])
            # the tier-1 comparison key comes from the TYPED query form
            # (stratum B: k24 of S+'H'/'M' preserves the final, by design)
            qb = tier1_key(q["query_form"])
            binary, two_tier = rank_candidates(members, qb, bands)
            rr, h1, h5, gr = metrics_for_query(binary, q["gold_form"], members)
            agg["mrr"] += rr; agg["recall1"] += h1
            agg["recall5"] += h5; agg["group_recall5"] += gr
            rr, h1, h5, gr = metrics_for_query(two_tier, q["gold_form"], members)
            agg_t["mrr"] += rr; agg_t["recall1"] += h1
            agg_t["recall5"] += h5; agg_t["group_recall5"] += gr
            if binary[:TOP_K] != two_tier[:TOP_K]:
                changed += 1
        out = {
            "n": n,
            "binary": {k: round(v / n, 4) for k, v in agg.items()},
            "two_tier": {k: round(v / n, 4) for k, v in agg_t.items()},
            "delta_mrr": round((agg_t["mrr"] - agg["mrr"]) / n, 4),
            "changed_top5_rankings": changed,
        }
        return out

    result = {"overall": evaluate(queries)}
    for stratum in ("A", "B", "C"):
        rows = [q for q in queries if q["stratum"] == stratum]
        result[f"stratum_{stratum}"] = evaluate(rows)
    return result


def freeze_csv(queries, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "query_id", "stratum", "query_form", "source_hw",
            "source_freq_band", "gold_form", "source_k5", "source_k24",
            "source_group_size5"])
        writer.writeheader()
        writer.writerows(queries)


def load_frozen_csv(path):
    queries = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            row["query_id"] = int(row["query_id"])
            row["source_freq_band"] = int(row["source_freq_band"])
            row["source_group_size5"] = int(row["source_group_size5"])
            queries.append(row)
    return queries


def _selftest():
    """Toy-fixture assertions for tier1_key, reversal, ranking, and metrics."""
    assert tier1_key("evaM") == "evaM"          # stage-5 final kept in tier 1
    assert tier1_key("evaH") == "evaH"
    assert tier1_key("karmma") == "karma"       # rxx (stage 3) still collapses
    assert tier1_key("evaManta") == "evaManta"  # no final stripping mid-word
    assert normalize_key("evaM") == "eva"       # full cascade strips the final
    assert reverse_rxx("karma") == "karmma"
    assert reverse_rxx("karmma") is None        # already doubled
    assert reverse_rxx("eva") is None           # no rC site
    cands = ["eva", "evaM", "evaH"]
    bands = {"eva": 5, "evaM": 2, "evaH": 1}
    binary, two_tier = rank_candidates(cands, tier1_key("evaM"), bands)
    assert binary[0] == "eva"                   # band-5 variant outranks
    assert two_tier[0] == "evaM"                # tier-1 match boosted to rank 1
    rr, h1, h5, gr = metrics_for_query(binary, "evaM", cands)
    assert (rr, h1, h5) == (0.5, 0.0, 1.0) and gr == 1.0
    rr, h1, h5, gr = metrics_for_query(two_tier, "evaM", cands)
    assert (rr, h1, h5, gr) == (1.0, 1.0, 1.0, 1.0)
    print("selftest OK")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sanhw1", nargs="?", default="sanhw1/sanhw1.txt")
    parser.add_argument("--dcs", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "..", "csl-atlas", "data", "dcs", "dcs_lemma_summary.json"))
    parser.add_argument("--queries", default=None,
                        help="replay a frozen benchmark CSV instead of deriving")
    parser.add_argument("--freeze-csv", default="data/hwn_h8/ir_benchmark_1000.csv")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    entries = load_sanhw1_entries(args.sanhw1)
    bands = load_dcs_bands(args.dcs)

    if args.queries:
        queries = load_frozen_csv(args.queries)
        derivation = {"frozen_csv": args.queries}
    else:
        queries = derive_queries(entries, bands)
        if args.freeze_csv:
            freeze_csv(queries, args.freeze_csv)
        derivation = {
            "seed": SEED,
            "strata": {"A_citation_form": STRAUM_A_N,
                       "B_stage5_reversed_typing": STRATUM_B_N,
                       "C_post_r_gemination_typing": STRATUM_C_N},
            "frozen_csv": args.freeze_csv,
            "dcs_lemmas_loaded": len(bands),
        }

    result = {
        "hypothesis": "HWN-H8",
        "design": ("binary collapse vs two-tier soft lookup (stages 2-4 exact, "
                   "stage-5 fallback); shared candidate universe G5(Q) and "
                   "DCS-2021 freqBand signal; systems differ only in the "
                   "tier-provenance boost (k24(hw) == k24(Q))"),
        "derivation": derivation,
        "denominators": {
            "sanhw1_entries": len(entries),
            "queries": len(queries),
        },
        "metrics": run_benchmark(queries, entries, bands),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        for scope, m in result["metrics"].items():
            if m.get("n"):
                print(f"{scope}: n={m['n']} "
                      f"binary MRR={m['binary']['mrr']} "
                      f"two-tier MRR={m['two_tier']['mrr']} "
                      f"delta={m['delta_mrr']} "
                      f"changed_top5={m['changed_top5_rankings']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
