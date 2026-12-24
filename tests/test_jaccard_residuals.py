# -*- coding: utf-8 -*-
"""Tests for HWN-H6 hwnorm1c Jaccard gain vs csl-atlas residuals."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sanhw1"))

from hwnorm1c import normalize_key  # noqa: E402
from jaccard_residuals import (  # noqa: E402
    analyse,
    build_dict_sets,
    format_summary,
    jaccard,
    load_entries,
    partial_spearman,
    selftest,
    spearman,
    spearman_stats,
    upgma_cophenetic,
    verify_hwnorm1c_parity,
    write_frozen_csv,
    write_heatmap,
)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)


def _hwnorm1c_text(entries):
    """Render the committed hwnorm1c.txt line format from raw entries."""
    groups = {}
    for hw, ds in entries:
        nk = normalize_key(hw)
        groups.setdefault(nk, []).append((hw, ds))
    lines = []
    for nk in sorted(groups):
        segs = []
        for hw, ds in groups[nk]:
            segs.append(f"{hw}:{','.join(sorted(ds))}")
        lines.append(f"{nk}: " + ";".join(segs))
    return "\n".join(lines) + "\n"


def _fixture(tmp_path):
    """Three-dictionary mini-corpus with hand-computable residuals."""
    raw_entries = [
        ("karma", {"MW", "PW"}),
        ("karmma", {"MW", "AP"}),
        ("rAma", {"MW", "PW"}),
        ("rAmaH", {"PW"}),
        ("Bava", {"PW", "AP"}),
        ("rAmaM", {"AP"}),
    ]
    lines = [f"{hw}:{','.join(sorted(ds))}" for hw, ds in raw_entries]
    sanhw1 = _write(tmp_path / "sanhw1.txt", "\n".join(lines) + "\n")
    hwnorm1c = _write(tmp_path / "hwnorm1c.txt", _hwnorm1c_text(raw_entries))

    atlas = tmp_path / "atlas"
    # raw Jaccards: AP-MW 0.20, AP-PW 1/6, MW-PW 0.40
    matrix = _write(
        atlas / "sanhw1_distance_matrix.csv",
        "dict,AP,MW,PW\n"
        "AP,0.0000,0.8000,0.833333\n"
        "MW,0.8000,0.0000,0.6000\n"
        "PW,0.833333,0.6000,0.0000\n",
    )
    # snapshot drifts on AP-MW only (0.20 -> 0.50); the two convention
    # pairs stay clean
    snap_rows = [
        ("AP", "MW", 0.50, 3, 3),
        ("AP", "PW", 0.166667, 3, 4),
        ("MW", "PW", 0.40, 3, 4),
    ]
    with open(atlas / "sanhw1_jaccard.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dict_a", "dict_b", "intersection", "union", "jaccard",
                    "a_in_b", "b_in_a", "size_a", "size_b"])
        for a, b, j, sa, sb in snap_rows:
            w.writerow([a, b, 1, 2, j, 0.1, 0.1, sa, sb])
    conv = _write(
        atlas / "L0" / "content_convention_scatter.csv",
        "a,b,content_similarity,convention_similarity,gap\n"
        "MW,PW,0.4,0.3,0.1\n"
        "PW,AP,0.2,0.5,-0.3\n",
    )
    return sanhw1, hwnorm1c, str(atlas)


def test_spearman_values_and_ties():
    assert abs(spearman([1, 2, 3, 4], [2, 1, 4, 3]) - 0.6) < 1e-12
    assert abs(spearman([1, 1, 2], [1, 2, 3]) - 0.8660254037844387) < 1e-9
    assert abs(spearman([1, 2, 3], [5, 6, 7]) - 1.0) < 1e-12
    assert abs(spearman([1, 2, 3], [7, 6, 5]) + 1.0) < 1e-12
    # partial correlation with constant control is undefined -> 0.0
    assert abs(partial_spearman([1, 2, 3, 4], [1, 3, 2, 4], [5, 5, 5, 5])) < 1e-12


def test_spearman_stats_determinism_and_floor():
    a = [1, 2, 3, 4, 5, 6]
    b = [2, 4, 3, 6, 5, 7]
    s1 = spearman_stats(a, b, permutations=199, bootstrap=0, seed=7)
    s2 = spearman_stats(a, b, permutations=199, bootstrap=0, seed=7)
    assert s1 == s2
    assert s1["rho"] == round(spearman(a, b), 6)
    # perfect monotone ordering over large n: no shuffle beats |rho|=1
    # -> permutation p hits its +1 floor 1/(perms+1)
    big = list(range(30))
    perfect = spearman_stats(big, [10 * v for v in big], permutations=99,
                             bootstrap=0, seed=1)
    assert abs(perfect["rho"] - 1.0) < 1e-12
    assert perfect["permutation_p_two_sided"] == round(1 / 100, 6)
    # bootstrap returns an ordered 2-element CI
    s3 = spearman_stats(a, b, permutations=99, bootstrap=99, seed=3)
    lo, hi = s3["bootstrap_ci95"]
    assert lo <= hi


def test_upgma_cophenetic_recovers_ultrametric_matrix():
    labels = ["A", "B", "C", "D"]
    ut = {}
    close = {("A", "B"): 0.2, ("C", "D"): 0.6}
    for i, x in enumerate(labels):
        for y in labels[i + 1:]:
            ut[frozenset((x, y))] = close.get((x, y), 1.0)
    coph = upgma_cophenetic(labels, ut)
    assert len(coph) == 6
    for k, v in ut.items():
        assert abs(coph[k] - v) < 1e-12, (k, coph[k], v)


def test_jaccard_monotone_under_key_collapse():
    assert jaccard({"karmma"}, {"karma"}) == 0.0
    assert jaccard({"karma"}, {"karma"}) == 1.0


def test_parity_check_detects_corruption(tmp_path):
    entries = [("karma", frozenset({"MW"})), ("karmma", frozenset({"PW"}))]
    good = _write(tmp_path / "good.txt", _hwnorm1c_text(entries))
    raw, norm, groups = build_dict_sets(entries)
    assert verify_hwnorm1c_parity(good, groups)["parity"] is True
    bad = _write(tmp_path / "bad.txt", "karma: karma:MW;karmma:WRONG\n")
    res = verify_hwnorm1c_parity(bad, groups)
    assert res["parity"] is False
    assert res["mismatched_groups"] == 1


def test_selftest_runs():
    selftest()


def test_analyse_end_to_end_fixture(tmp_path):
    sanhw1, hwnorm1c, atlas = _fixture(tmp_path)
    res = analyse(sanhw1, hwnorm1c, atlas)

    assert res["parity"]["parity"] is True
    assert res["denominators"]["matrix_dicts"] == 3
    assert res["denominators"]["matrix_pairs"] == 3
    assert res["denominators"]["convention_pairs"] == 2
    assert res["denominators"]["drift_clean_pairs"] == 2
    assert res["denominators"]["drift_clean_convention_pairs"] == 2

    rows = {(r["dict_a"], r["dict_b"]): r for r in res["rows"]}
    assert abs(rows[("MW", "PW")]["delta_j"] - 0.266667) < 1e-6
    assert abs(rows[("AP", "MW")]["delta_j"] - 0.466667) < 1e-6
    assert abs(rows[("AP", "PW")]["delta_j"] - 0.833333) < 1e-6
    # UPGMA: MW-PW merge at 0.6; AP joins at mean(0.8, 0.833333) = 0.816667
    assert abs(rows[("MW", "PW")]["tree_residual"]) < 1e-9
    assert abs(rows[("AP", "MW")]["tree_residual"] + 0.016667) < 1e-4
    assert abs(rows[("AP", "PW")]["tree_residual"] - 0.016667) < 1e-4

    corr = res["correlations"]
    assert corr["raw_distance"]["rho"]["n"] == 3
    assert abs(corr["raw_distance"]["rho"]["rho"] - 1.0) < 1e-6
    assert corr["convention_residual_primary"]["rho"]["n"] == 2
    assert abs(corr["convention_residual_primary"]["rho"]["rho"] + 1.0) < 1e-6
    # drift detected on AP-MW only (snapshot 0.50 vs raw 0.25)
    assert res["drift"]["pairs_drifted"] == 1
    assert res["drift"]["drifted_dicts"] == ["AP", "MW"]
    # pair examples expose the raw forms collapsed per pair
    ex = res["pair_examples"]
    assert "AP-MW" in ex and "MW-PW" in ex
    assert any("karmma" in e["AP_forms"] for e in ex["AP-MW"])


def test_outputs_and_summary(tmp_path):
    sanhw1, hwnorm1c, atlas = _fixture(tmp_path)
    res = analyse(sanhw1, hwnorm1c, atlas)
    csv_path = tmp_path / "out" / "pairs.csv"
    html_path = tmp_path / "out" / "heatmap.html"
    write_frozen_csv(res, str(csv_path))
    write_heatmap(res, str(html_path))
    with open(csv_path, encoding="utf-8") as f:
        header = f.readline().strip().split(",")
    assert header[0] == "dict_a" and "delta_j" in header
    with open(csv_path, encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 3
    html = html_path.read_text(encoding="utf-8")
    assert "HWN-H6" in html and "AP" in html
    summary = format_summary(res)
    assert "HWN-H6" in summary and "convention_residual_primary" in summary
    # JSON-serializable
    json.dumps(res)
