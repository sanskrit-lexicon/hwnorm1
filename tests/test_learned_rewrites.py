# -*- coding: utf-8 -*-
"""Tests for HWN-H10 learned rewrites (sanhw1/learned_rewrites.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sanhw1"))

from learned_rewrites import (  # noqa: E402
    _edit_script,
    build_rule_fn,
    learn_ops,
    load_hwnorm1c_groups,
    op_from_edit,
)
from norm_prototypes import evaluate_key_rule, load_sanhw1_entries  # noqa: E402


def _write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def _fixture(tmp_path):
    sanhw1 = _write(tmp_path, "sanhw1.txt", "\n".join([
        "karma:MW",
        "karmma:PW",
        "kamma:PW,MW",
        "zamma:MW",      # base key the committed pipeline never merged
        "zama:AP",
        "antar:MW",
        "eva:MW",
        "evam:PW",
        "drumm:MW",      # 'mm$' survives base normalize_key (stage 5 is [aA][mH]$)
        "drum:MW",
    ]) + "\n")
    hwnorm1c = _write(tmp_path, "hwnorm1c.txt", "\n".join([
        "karma:karma:MW;karmma:PW;kamma:PW,MW",
        "zamma:zamma:MW",
        "zama:zama:AP",
        "antar:antar:MW",
        "eva:eva:MW;evam:PW",
        "drumm:drumm:MW",
        "drum:drum:MW",
        "malformedline",
        "x:x:MW;nocolon",
    ]) + "\n")
    return sanhw1, hwnorm1c


def test_edit_script_unit_edits():
    # karmma -> karma deletes one 'm'; the DP tie-break deterministically
    # picks the LEFTMOST deletion (position 3, not 4)
    edits = _edit_script("karmma", "karma")
    assert edits == [(3, "m", "")]


def test_op_from_edit_contexts_and_boundaries():
    assert op_from_edit("karmma", 3, "m", "") == ("r", "m", "m", "")
    # deletion at string start
    assert op_from_edit("xa", 0, "x", "") == ("^", "x", "a", "")
    # deletion at string end
    assert op_from_edit("ax", 1, "x", "") == ("a", "x", "$", "")


def test_learn_ops_support_and_malformed_count(tmp_path):
    _, hwnorm1c = _fixture(tmp_path)
    groups, stats = load_hwnorm1c_groups(hwnorm1c)
    assert stats["lines_skipped_malformed"] == 1
    assert stats["segments_skipped_malformed"] == 1
    ranked, op_example, learn_stats = learn_ops(groups)
    support = dict(ranked)
    # karmma -> karma deletes the leftmost m between 'r' and 'm'
    assert ("r", "m", "m", "") in support
    # kamma -> karma substitutes m -> r between 'a' and 'm'
    assert ("a", "m", "m", "r") in support
    # evam -> eva deletes the final m preceded by 'a'
    assert ("a", "m", "$", "") in support
    assert support[("r", "m", "m", "")] == 1  # one group yielded it
    assert stats["lines_total"] == 9
    assert op_example[("r", "m", "m", "")] == ("karmma", "karma")


def test_vacuous_ops_produce_no_new_merges(tmp_path):
    # a group whose keys are already identical never yields ops
    groups, _ = load_hwnorm1c_groups(_write(
        tmp_path, "h.txt", "karma:karma:MW\nkarma:karma:AP\n"))
    ranked, _, _ = learn_ops(groups)
    assert ranked == []


def test_learned_rule_generalizes_to_new_keys_and_scores(tmp_path):
    sanhw1, hwnorm1c = _fixture(tmp_path)
    groups, _ = load_hwnorm1c_groups(hwnorm1c)
    ranked, _, _ = learn_ops(groups)
    rule_fn = build_rule_fn(ranked)
    # Context-enforced generalization: each op fires only inside its learned
    # left/right context, on base keys the committed pipeline never merged.
    assert rule_fn("kamma") == "karma"      # op ('a','m','m','r'): sub m->r
    assert rule_fn("evam") == "eva"         # op ('a','m','$',''): delete final m
    assert rule_fn("drumm") == "drumm"      # left context must be 'r' — 'u' doesn't match
    assert rule_fn("qma") == "qma"          # no op context matches -> unchanged
    # harness integration with exact denominators: rule_fn applied to base
    # keys of the fixture yields exactly two new merges, one of which is a
    # same-dictionary collision ('kamma' and 'karma' both in MW, and in PW).
    entries = load_sanhw1_entries(sanhw1)
    res = evaluate_key_rule(entries, rule_fn)
    assert res["new_merges_count"] == 2
    assert res["same_dict_collision_groups"] == 1
    assert res["silver_precision"] == 0.5
    assert res["harm_rate"] == 0.5
    # deterministic: same input, same proto key
    assert rule_fn("kamma") == rule_fn("kamma")


def test_main_json_smoke(tmp_path, capsys):
    sanhw1, hwnorm1c = _fixture(tmp_path)
    import learned_rewrites
    rc = learned_rewrites.main([sanhw1, hwnorm1c, "--top-k", "5",
                                "--min-support", "1", "--json"])
    assert rc == 0
    import json
    payload = json.loads(capsys.readouterr().out)
    assert payload["hypothesis"] == "HWN-H10"
    assert payload["denominators"]["lines_skipped_malformed"] == 1
    assert "issue7_ar_to_f" in payload["hand_rules_metrics"]
