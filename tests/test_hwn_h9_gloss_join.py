"""Tests for the HWN-H9 gloss-join ETL (handoff H9027, agenda HWN-H9)."""
import csv
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SVCDIR = os.path.join(os.path.dirname(_HERE), "sanhw1")
if _SVCDIR not in sys.path:
    sys.path.insert(0, _SVCDIR)

import hwn_h9_gloss_join as gj  # noqa: E402

det_verdict = gj.det_verdict
jaccard = gj.jaccard
lemma_tokens = gj.lemma_tokens
body_tokens = gj.body_tokens
strip_ls = gj.strip_ls
rule_of_three_upper = gj.rule_of_three_upper
selftest = gj.selftest

MW_BODY = [
    "<s>xA/</s> ¦ <lex>mfn.</lex> a lover, cherisher, <ls>RV.</ls>;<ls>ŚāṅkhŚr.</ls><info lex=\"m:f:n\"/>\n",
]
PW_BODY_DE = [
    "<s>xA/</s> ¦ {%Wohltäter, Liebhaber, Pfleger%}.\n",
]


def test_strip_ls_removes_same_line_and_open_spans():
    text = "keep <ls>RV.</ls> this <ls>Nal.\nnext line junk"
    out = strip_ls(text)
    assert "RV." not in out
    assert "Nal." not in out
    assert "next line" not in out  # open span eats to EOL
    assert "keep" in out


def test_lemma_tokens_from_s_spans_only():
    toks = lemma_tokens(MW_BODY)
    assert toks == {"xA"}
    # ls spans inside <s>? -- none here, but tags outside must not leak
    toks2 = lemma_tokens(["<s>yA/</s> <b>gone</b>\n"])
    assert toks2 == {"yA"}


def test_body_tokens_strip_tags_and_accents():
    toks = body_tokens(MW_BODY)
    assert "cherisher" in toks
    assert "RV" not in toks  # citation stripped
    assert "xA" in toks and "/" not in " ".join(toks)
    de = body_tokens(PW_BODY_DE)
    assert "Wohlt" in de or "Liebhaber" in de


def test_jaccard_none_on_empty_side():
    assert jaccard(set(), {"a"}) is None
    assert jaccard({"a"}, {"a"}) == 1.0
    assert jaccard({"a"}, {"b"}) == 0.0


def test_det_verdict_ladder():
    assert det_verdict(0.5, 0.2, True, True) == "SAME_WITNESS"
    assert det_verdict(0.0, 0.01, True, True) == "HOMOGRAPH_SUSPECT"
    assert det_verdict(None, 0.5, True, True) == "NEUTRAL"
    assert det_verdict(None, None, False, True) == "UNRESOLVED_MISSING_A"
    assert det_verdict(None, None, False, False) == "UNRESOLVED_MISSING_BOTH"


def test_rule_of_three():
    assert abs(rule_of_three_upper(0, 200) - 0.015) < 1e-9
    assert rule_of_three_upper(5, 200) is None


def test_selftest_fixture_passes():
    assert selftest() == 0


def test_labels_file_covers_all_200_cross_dict_rows():
    gold = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "docs",
        "gold_400_sample.csv",
    )
    labels = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "hwn_h9",
        "llm_prescreen_glm.csv",
    )
    with open(gold, encoding="utf-8") as fh:
        ids = {
            r["sample_id"]
            for r in csv.DictReader(fh)
            if r["stratum"] == "cross_dict_only"
        }
    assert len(ids) == 200
    with open(labels, encoding="utf-8") as fh:
        lab = {r["sample_id"]: r["llm_label"] for r in csv.DictReader(fh)}
    missing = ids - set(lab)
    assert not missing, f"unlabeled sample_ids: {sorted(missing)[:5]}"
    allowed = {"SAME_LEXEME", "HOMOGRAPH_COLLISION", "UNCERTAIN"}
    assert set(lab.values()) <= allowed
