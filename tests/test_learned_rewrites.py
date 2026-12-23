# -*- coding: utf-8 -*-
"""Tests for HWN-H10 learned rewrites (sanhw1/learned_rewrites.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sanhw1"))

from learned_rewrites import (  # noqa: E402
    _edit_script,
    build_conditioned_rule_fn,
    build_rule_fn,
    compute_base_key_dicts,
    learn_ops,
    load_hwnorm1c_groups,
    load_hwnorm1c_groups_full,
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
    ranked, op_example, learn_stats, op_dictsets = learn_ops(
        groups, group_dicts=None)
    assert op_dictsets == {}  # no group_dicts passed -> no support dicts collected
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
    ranked, _, _, op_dictsets = learn_ops(groups)
    assert ranked == []
    assert op_dictsets == {}


def test_learned_rule_generalizes_to_new_keys_and_scores(tmp_path):
    sanhw1, hwnorm1c = _fixture(tmp_path)
    groups, _ = load_hwnorm1c_groups(hwnorm1c)
    ranked, _, _, _ = learn_ops(groups)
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


def test_load_groups_with_dicts(tmp_path):
    _, hwnorm1c = _fixture(tmp_path)
    groups, group_dicts, stats = load_hwnorm1c_groups_full(hwnorm1c)
    assert stats["lines_skipped_malformed"] == 1
    assert stats["segments_skipped_malformed"] == 1
    # union over all segments of the line (karma:MW, karmma:PW, kamma:PW,MW)
    assert group_dicts["karma"] == {"MW", "PW"}
    # malformed segments still contribute the surviving keys' dicts
    assert group_dicts["x"] == {"MW"}
    assert group_dicts["antar"] == {"MW"}


def test_learn_ops_collects_op_support_dicts(tmp_path):
    _, hwnorm1c = _fixture(tmp_path)
    groups, group_dicts, _ = load_hwnorm1c_groups_full(hwnorm1c)
    ranked, _, _, op_dictsets = learn_ops(groups, group_dicts=group_dicts)
    # the post-r gemination op is yielded only by the karma group -> {MW, PW}
    assert op_dictsets[("r", "m", "m", "")] == frozenset({"MW", "PW"})
    # final-m deletion op comes from the eva group -> {MW, PW}
    assert op_dictsets[("a", "m", "$", "")] == frozenset({"MW", "PW"})


def test_compute_base_key_dicts_unions(tmp_path):
    # two headwords with the same spelling across dicts union their dict codes
    # (normalize_key does NOT collapse evam -> eva — stage 5 is not in
    # normalize_key — so eva and evam stay distinct base keys)
    sanhw1 = _write(tmp_path, "s.txt", "\n".join([
        "eva:MW",
        "eva:AP90",
        "evam:PW",
    ]) + "\n")
    entries = load_sanhw1_entries(sanhw1)
    base_key_dicts = compute_base_key_dicts(entries)
    assert base_key_dicts["eva"] == frozenset({"MW", "AP90"})
    assert base_key_dicts["evam"] == frozenset({"PW"})


def test_conditioned_rule_gates_by_support_dicts(tmp_path):
    # the karma group's ops are attested ONLY in MW; the identical op shape
    # attested only in AP must NOT fire under conditioning
    sanhw1 = _write(tmp_path, "s.txt", "\n".join([
        "karma:MW",
        "karmma:MW",     # support group -> ops support {MW}
        "kamma:MW",      # MW-attested: gate opens -> rewritten
        "zamma:AP",
        "zarma:AP",      # AP-only support-shaped pair: gate stays shut
    ]) + "\n")
    hwnorm1c = _write(tmp_path, "h.txt", "\n".join([
        "karma:karma:MW;karmma:MW;kamma:MW",
        "zarma:zarma:AP",
        "zamma:zamma:AP",
    ]) + "\n")
    entries = load_sanhw1_entries(sanhw1)
    groups, group_dicts, _ = load_hwnorm1c_groups_full(hwnorm1c)
    ranked, _, _, op_dictsets = learn_ops(groups, group_dicts=group_dicts)
    assert op_dictsets[("r", "m", "m", "")] == frozenset({"MW"})
    assert op_dictsets[("a", "m", "m", "r")] == frozenset({"MW"})

    base_key_dicts = compute_base_key_dicts(entries)
    cond_fn = build_conditioned_rule_fn(ranked, op_dictsets, base_key_dicts)
    uncond_fn = build_rule_fn(ranked)

    # MW-attested base key 'kamma': conditioned fires (support dict intersects)
    assert cond_fn("kamma") == "karma"
    # AP-only base key 'zamma': same op shape would apply, but the gate is shut
    assert uncond_fn("zamma") == "zarma"     # unconditioned generalizes
    assert cond_fn("zamma") == "zamma"       # conditioned withholds
    # a base key attested nowhere in entries is left untouched
    assert cond_fn("qma") == "qma"


def test_conditioned_evaluator_harness_integration(tmp_path):
    # end-to-end: conditioned ruleset through the UNCHANGED evaluate_key_rule
    sanhw1, hwnorm1c = _fixture(tmp_path)
    entries = load_sanhw1_entries(sanhw1)
    groups, group_dicts, _ = load_hwnorm1c_groups_full(hwnorm1c)
    ranked, _, _, op_dictsets = learn_ops(groups, group_dicts=group_dicts)
    base_key_dicts = compute_base_key_dicts(entries)
    rule_fn = build_conditioned_rule_fn(ranked, op_dictsets, base_key_dicts)
    res = evaluate_key_rule(entries, rule_fn)
    # fixture conditioning: every fixture op's support dicts already cover the
    # colliding dictionaries, so the conditioned cascade reproduces the
    # unconditioned fixture numbers (2 merges, 1 same-dict collision)
    assert res["new_merges_count"] == 2
    assert res["same_dict_collision_groups"] == 1


def test_main_conditioned_json_smoke(tmp_path, capsys):
    sanhw1, hwnorm1c = _fixture(tmp_path)
    import learned_rewrites
    rc = learned_rewrites.main([sanhw1, hwnorm1c, "--top-k", "5",
                                "--min-support", "1", "--condition", "--json"])
    assert rc == 0
    import json
    payload = json.loads(capsys.readouterr().out)
    cm = payload["conditioned_metrics"]
    for label in ("learned_topk_conditioned", "learned_top2k_conditioned",
                  "learned_all_minsupport_conditioned"):
        assert label in cm
        assert {"ops", "new_merges_count", "silver_precision",
                "harm_rate"} <= set(cm[label])
    assert payload["top_op_support_dicts"]
    assert set(payload["naive_ruleset_metrics"]) == {
        "learned_topk_naive", "learned_top2k_naive",
        "learned_all_minsupport_naive"}
    # every conditioned ruleset reports the same merge outcome as the naive
    # top-k on this fixture (support dicts cover the fixture dictionaries)
    naive = payload["learned_topk_metrics"]
    assert cm["learned_topk_conditioned"]["new_merges_count"] == \
        naive["new_merges_count"]
