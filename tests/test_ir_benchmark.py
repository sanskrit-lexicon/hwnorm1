# -*- coding: utf-8 -*-
"""Tests for HWN-H8 two-tier IR benchmark (sanhw1/ir_benchmark.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sanhw1"))

from hwnorm1c import normalize_key  # noqa: E402
from ir_benchmark import (  # noqa: E402
    metrics_for_query,
    rank_candidates,
    reverse_rxx,
    run_benchmark,
    tier1_key,
)
from norm_prototypes import load_sanhw1_entries  # noqa: E402


def _write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def _fixture(tmp_path):
    sanhw1 = _write(tmp_path, "sanhw1.txt", "\n".join([
        "eva:MW",
        "evaM:PW",
        "evaH:PW",
        "karma:MW",
        "karmma:PW",
        "zama:AP",
        "pitu:MW",
    ]) + "\n")
    bands = _write(tmp_path, "bands.json", "\n".join([
        "{",
        ' "lemmas": {',
        '  "eva": {"freqBand": 5, "attested": true},',
        '  "evaM": {"freqBand": 2, "attested": true},',
        '  "evaH": {"freqBand": 1, "attested": true},',
        '  "karma": {"freqBand": 5, "attested": true},',
        '  "karmma": {"freqBand": 2, "attested": true},',
        '  "pitu": {"freqBand": 4, "attested": true}',
        " }",
        "}",
    ]) + "\n")
    return sanhw1, bands


def test_tier1_key_stage_split():
    # the stage-5 family (final aM/aH/uH/iH) SURVIVES tier 1 ...
    assert tier1_key("evaM") == "evaM"
    assert tier1_key("evaH") == "evaH"
    assert tier1_key("pituH") == "pituH"
    # ... while the low-harm stages 2-4 still collapse under tier 1
    assert tier1_key("karmma") == "karma"       # rxx (post-r gemination)
    assert tier1_key("evaManta") == "evaManta"  # non-final M untouched
    # and the full committed cascade strips the finals
    assert normalize_key("evaM") == "eva"
    assert normalize_key("pituH") == "pitu"


def test_reverse_rxx():
    assert reverse_rxx("karma") == "karmma"
    assert reverse_rxx("karmma") is None        # already doubled — rxx output
    assert reverse_rxx("eva") is None           # no post-r consonant
    assert reverse_rxx("kArta") == "kArtta"


def test_rank_candidates_tier_signal_only():
    cands = ["eva", "evaM", "evaH"]             # one G5 group, three k24 keys
    bands = {"eva": 5, "evaM": 2, "evaH": 1}
    binary, two_tier = rank_candidates(cands, tier1_key("evaM"), bands)
    # binary: pure frequency — the band-5 citation outranks everything
    assert binary == ["eva", "evaM", "evaH"]
    # two-tier: the tier-1 match (k24 == k24 of the typed form) jumps rank 1,
    # the rest still band-ordered below — the ONLY difference is provenance
    assert two_tier == ["evaM", "eva", "evaH"]
    # a stage-5-only query whose tier-1 group is a singleton: same boost
    _, two_tier_h = rank_candidates(cands, tier1_key("evaH"), bands)
    assert two_tier_h[0] == "evaH"
    # a query whose tier-1 key matches NO candidate: identical to binary
    binary2, two_tier2 = rank_candidates(cands, "zzz", bands)
    assert binary2 == two_tier2


def test_metrics_for_query():
    cands = ["eva", "evaM", "evaH"]
    rr, h1, h5, gr = metrics_for_query(["eva", "evaM", "evaH"], "evaM", cands)
    assert (rr, h1, h5, gr) == (0.5, 0.0, 1.0, 1.0)
    rr, h1, h5, gr = metrics_for_query(["evaM", "eva", "evaH"], "evaM", cands)
    assert (rr, h1, h5, gr) == (1.0, 1.0, 1.0, 1.0)
    # gold absent from top-5 -> RR 0; group recall only counts present members
    rr, h1, h5, gr = metrics_for_query(["eva"], "evaH", cands)
    assert (rr, h1, h5, gr) == (0.0, 0.0, 0.0, 1.0 / 3)


def test_run_benchmark_two_tier_wins_fixture(tmp_path):
    sanhw1, bands_path = _fixture(tmp_path)
    entries = load_sanhw1_entries(sanhw1)
    import json
    with open(bands_path, encoding="utf-8") as f:
        raw = json.load(f)
    bands = {k: v["freqBand"] for k, v in raw["lemmas"].items()}
    queries = [{
        "query_id": 1, "stratum": "A", "query_form": "evaM",
        "source_hw": "evaM", "source_freq_band": 2, "gold_form": "evaM",
        "source_k5": normalize_key("evaM"), "source_k24": tier1_key("evaM"),
        "source_group_size5": 3,
    }]
    res = run_benchmark(queries, entries, bands)
    # binary ranks eva first (band 5) -> gold evaM at rank 2 -> RR 0.5
    assert res["overall"]["binary"]["mrr"] == 0.5
    # two-tier boosts the k24-exact evaM to rank 1 -> RR 1.0
    assert res["overall"]["two_tier"]["mrr"] == 1.0
    assert res["overall"]["delta_mrr"] == 0.5
    # fallback utility: both systems surface the whole group in top-5
    assert res["overall"]["binary"]["group_recall5"] == \
        res["overall"]["two_tier"]["group_recall5"] == 1.0
    assert res["overall"]["changed_top5_rankings"] == 1


def test_run_benchmark_stratum_b_typed_form_gold(tmp_path):
    sanhw1, bands_path = _fixture(tmp_path)
    entries = load_sanhw1_entries(sanhw1)
    bands = {"eva": 5, "evaM": 2, "evaH": 1, "karma": 5, "karmma": 2}
    # stratum B, case 1: typed form NOT a headword -> gold falls back to the
    # source (derivation contract: Q if Q exists else S); single-member group
    # -> both systems hit rank 1
    queries = [{
        "query_id": 1, "stratum": "B", "query_form": "pituH",
        "source_hw": "pitu", "source_freq_band": 4, "gold_form": "pitu",
        "source_k5": normalize_key("pitu"), "source_k24": tier1_key("pitu"),
        "source_group_size5": 1,
    }]
    res = run_benchmark(queries, entries, bands)
    assert res["overall"]["binary"]["mrr"] == 1.0
    assert res["overall"]["two_tier"]["mrr"] == 1.0

    # stratum B, case 2: typed form EXISTS as a low-band headword ('evaH')
    # -> gold is the typed form; binary band-ranks eva (band 5) first and
    # evaH (band 1) last -> RR 1/3; two-tier boosts the typed form's k24
    # group to rank 1 -> RR 1.0. This is the stage-5 collision made extrinsic.
    queries2 = [{
        "query_id": 1, "stratum": "B", "query_form": "evaH",
        "source_hw": "evaH", "source_freq_band": 1, "gold_form": "evaH",
        "source_k5": normalize_key("evaH"), "source_k24": tier1_key("evaH"),
        "source_group_size5": 3,
    }]
    res2 = run_benchmark(queries2, entries, bands)
    assert res2["overall"]["binary"]["mrr"] == round(1.0 / 3, 4)
    assert res2["overall"]["two_tier"]["mrr"] == 1.0
    assert res2["overall"]["changed_top5_rankings"] == 1
    # fallback utility unchanged: the whole group still surfaces top-5
    assert res2["overall"]["two_tier"]["group_recall5"] == 1.0
