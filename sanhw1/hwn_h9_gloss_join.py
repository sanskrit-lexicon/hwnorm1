"""HWN-H9 gloss-join ETL (handoff H9027, agenda item HWN-H9).

Measures the homograph-collision question over the cross_dict_only stratum of
docs/gold_400_sample.csv: for each (form_a, form_b) pair merged under one normkey,
extract the entry bodies of both forms from the csl-orig v02 sibling checkout
(k1-keyed, one pass per needed dictionary) and score token overlap:

  * lemma-token Jaccard  -- tokens inside <s>...</s> spans (the Sanskrit lemma
    strings; language-independent witness),
  * body-token Jaccard   -- all markup-stripped body tokens (<ls> citation spans
    removed so shared literature references cannot inflate the score).

Deterministic verdict per pair (heuristic, NOT silver truth):
  SAME_WITNESS       lemma Jaccard >= 0.30
  HOMOGRAPH_SUSPECT  lemma Jaccard == 0 and body Jaccard < 0.05
  NEUTRAL            everything else
Pairs with no extracted tokens on either side are UNRESOLVED_* (explicit, never
silent zeros) -- the kosha.db route is empty on this box (0 bytes), so csl-orig
v02 is the only universal gloss source; per-dictionary miss rates are reported.

The LLM channel (docs/gold_400_sample.csv rows labelled blind, BEFORE this ETL
ran) lives in data/hwn_h9/llm_prescreen_glm.csv and is joined here for the
channel-agreement table in docs/HWN_H9_HOMOGRAPH_RESULTS.md.

No csl-orig body text is emitted -- only derived token-set sizes and scores.

Usage:
  python3 sanhw1/hwn_h9_gloss_join.py --gold docs/gold_400_sample.csv \
      --labels data/hwn_h9/llm_prescreen_glm.csv --csl-orig ../csl-orig \
      --outdir data/hwn_h9 --stratum cross_dict_only
  python3 sanhw1/hwn_h9_gloss_join.py --selftest
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys
import tempfile
import time
from collections import defaultdict

K1_RE = re.compile(r"<k1>([^<\n]+)")
INFO_RE = re.compile(r"<info[^>]*/?>")
TAG_RE = re.compile(r"<[^>]+>")
TOKEN_RE = re.compile(r"[A-Za-z]{2,}")
S_SPAN_RE = re.compile(r"<s>([^<]*)</s>")


def iter_entries(path):
    """Yield (k1, body_lines) per Cologne v02 entry.

    An entry starts at a '^<L>' header line and ends at the next '^<L>' or at
    '^<LEND>'.  Entries without a <k1> field yield k1=None.
    """
    cur_k1 = None
    buf = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("<L>"):
                if cur_k1 is not None:
                    yield cur_k1, buf
                m = K1_RE.search(line)
                cur_k1 = m.group(1) if m else None
                buf = []
            elif line.startswith("<LEND>"):
                if cur_k1 is not None:
                    yield cur_k1, buf
                cur_k1 = None
                buf = []
            elif cur_k1 is not None:
                buf.append(line)
    if cur_k1 is not None:
        yield cur_k1, buf


def strip_ls(text):
    """Remove <ls>...</ls> citation spans across lines: once a span opens, all
    content is dropped until the closing </ls> (or end of text), so shared
    literary references do not inflate overlap."""
    out_lines = []
    in_ls = False
    for raw_line in text.split("\n"):
        line = raw_line
        if in_ls:
            if "</ls>" in line:
                line = line[line.index("</ls>") + len("</ls>") :]
                in_ls = False
            else:
                continue
        while "<ls>" in line:
            start = line.index("<ls>")
            end = line.find("</ls>", start)
            if end == -1:
                line = line[:start]
                in_ls = True
                break
            line = line[:start] + " " + line[end + len("</ls>") :]
        out_lines.append(line)
    return "\n".join(out_lines)


def lemma_tokens(body_lines):
    """Tokens from <s>...</s> spans (Sanskrit lemma strings), accent marks
    stripped."""
    text = strip_ls("".join(body_lines))
    out = set()
    for m in S_SPAN_RE.finditer(text):
        cleaned = m.group(1).replace("/", " ").replace("\\", " ")
        out.update(TOKEN_RE.findall(cleaned))
    return out


def body_tokens(body_lines):
    """All markup-stripped body tokens (citations removed), accent marks
    stripped."""
    text = strip_ls("".join(body_lines))
    text = INFO_RE.sub(" ", text)
    text = TAG_RE.sub(" ", text)
    text = text.replace("/", " ").replace("\\", " ")
    return set(TOKEN_RE.findall(text))


def jaccard(a, b):
    if not a or not b:
        return None
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else None


def collect_dict(dict_code, wanted, csl_orig_dir):
    """One pass over v02/<dict>/<dict>.txt collecting token sets for the wanted
    k1 forms.  Returns {form: (lemma_set, body_set)} (unions over multiple
    entries sharing a k1)."""
    path = os.path.join(csl_orig_dir, "v02", dict_code.lower(), f"{dict_code.lower()}.txt")
    if not os.path.exists(path):
        return None  # dictionary not present locally
    lemma_acc = defaultdict(set)
    body_acc = defaultdict(set)
    for k1, body in iter_entries(path):
        if k1 in wanted:
            lemma_acc[k1].update(lemma_tokens(body))
            body_acc[k1].update(body_tokens(body))
    return {f: (lemma_acc.get(f, set()), body_acc.get(f, set())) for f in wanted}


def det_verdict(j_lemma, j_body, have_a, have_b):
    if not have_a and not have_b:
        return "UNRESOLVED_MISSING_BOTH"
    if not have_a:
        return "UNRESOLVED_MISSING_A"
    if not have_b:
        return "UNRESOLVED_MISSING_B"
    if j_lemma is not None and j_lemma >= 0.30:
        return "SAME_WITNESS"
    if (j_lemma is None or j_lemma == 0.0) and (j_body is None or j_body < 0.05):
        return "HOMOGRAPH_SUSPECT"
    return "NEUTRAL"


def rule_of_three_upper(n_fail, n):
    """Upper 95% bound for a ZERO-numerator rate (rule of three): 3/n.
    Returns None when the numerator is nonzero (an observed rate needs no
    zero-numerator bound)."""
    if n_fail or not n:
        return None
    return 3.0 / n


def run(args):
    os.makedirs(args.outdir, exist_ok=True)
    with open(args.gold, encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["stratum"] == args.stratum]
    labels = {}
    if args.labels and os.path.exists(args.labels):
        with open(args.labels, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                labels[r["sample_id"]] = r

    needed = defaultdict(set)  # dict_code -> {forms}
    for r in rows:
        for raw_code in r["dicts_a"].split(","):
            code = raw_code.strip().strip('"')
            if code:
                needed[code].add(r["form_a"])
        for raw_code in r["dicts_b"].split(","):
            code = raw_code.strip().strip('"')
            if code:
                needed[code].add(r["form_b"])

    extracted = {}  # dict_code -> {form: (lemma, body)} or None when file absent
    dict_missing_file = []
    for code in sorted(needed):
        t0 = time.time()
        res = collect_dict(code, needed[code], args.csl_orig)
        if res is None:
            dict_missing_file.append(code)
            print(f"  [missing file] {code}", file=sys.stderr)
            continue
        extracted[code] = res
        print(f"  {code}: {len(res)} forms, {time.time()-t0:.1f}s", file=sys.stderr)

    score_rows = []
    for r in rows:
        lem_a, bod_a, hit_a = set(), set(), 0
        for raw_code in r["dicts_a"].split(","):
            code = raw_code.strip().strip('"')
            res = extracted.get(code)
            if res and r["form_a"] in res:
                le, bo = res[r["form_a"]]
                if le or bo:
                    hit_a += 1
                lem_a |= le
                bod_a |= bo
        lem_b, bod_b, hit_b = set(), set(), 0
        for raw_code in r["dicts_b"].split(","):
            code = raw_code.strip().strip('"')
            res = extracted.get(code)
            if res and r["form_b"] in res:
                le, bo = res[r["form_b"]]
                if le or bo:
                    hit_b += 1
                lem_b |= le
                bod_b |= bo
        j_lemma = jaccard(lem_a, lem_b)
        j_body = jaccard(bod_a, bod_b)
        have_a, have_b = bool(lem_a or bod_a), bool(lem_b or bod_b)
        score_rows.append(
            {
                "sample_id": r["sample_id"],
                "form_a": r["form_a"],
                "form_b": r["form_b"],
                "normkey": r["normkey"],
                "dict_hits_a": hit_a,
                "dict_hits_b": hit_b,
                "n_lemma_a": len(lem_a),
                "n_lemma_b": len(lem_b),
                "n_body_a": len(bod_a),
                "n_body_b": len(bod_b),
                "jaccard_lemma": "" if j_lemma is None else f"{j_lemma:.4f}",
                "jaccard_body": "" if j_body is None else f"{j_body:.4f}",
                "det_verdict": det_verdict(j_lemma, j_body, have_a, have_b),
                "llm_label": labels.get(r["sample_id"], {}).get("llm_label", ""),
                "llm_channel": labels.get(r["sample_id"], {}).get("channel", ""),
            }
        )

    scores_path = os.path.join(args.outdir, "gloss_join_scores.csv")
    with open(scores_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(score_rows[0].keys()))
        w.writeheader()
        w.writerows(score_rows)

    # ---- summary ----
    n = len(score_rows)
    llm_counter = defaultdict(int)
    det_counter = defaultdict(int)
    agree_matrix = defaultdict(int)
    for s in score_rows:
        llm_counter[s["llm_label"] or "UNLABELED"] += 1
        det_counter[s["det_verdict"]] += 1
        agree_matrix[(s["det_verdict"], s["llm_label"] or "UNLABELED")] += 1
    llm_hom = llm_counter.get("HOMOGRAPH_COLLISION", 0)
    llm_unc = llm_counter.get("UNCERTAIN", 0)
    summary = {
        "stratum": args.stratum,
        "n_pairs": n,
        "channel_llm": {
            "label": "blind cross-family pre-screen, executor GLM 5.3 Flash (zai-coding-plan/glm-5.3-flash); labels fixed BEFORE the ETL ran",
            "counts": dict(llm_counter),
            "homograph_collision_rate": f"{llm_hom}/{n} = {llm_hom/n:.4f}",
            "uncertain_rate": f"{llm_unc}/{n} = {llm_unc/n:.4f}",
            "zero_num_upper95_rule_of_three": f"{llm_hom}/{n} -> <= {rule_of_three_upper(llm_hom, n):.4f}",
            "human_channel": "NOT run -- human-only per estate rules (MG); no fabricated labels",
        },
        "channel_deterministic": {
            "source": "csl-orig v02 sibling checkout (kosha.db empty locally: 0 bytes; csl-sqlite cache only mw/ap90/pwg)",
            "counts": dict(det_counter),
            "agreement_with_llm": {
                f"det={d} x llm={llm}": c for (d, llm), c in sorted(agree_matrix.items())
            },
        },
        "coverage": {
            "dicts_needed": len(needed),
            "dict_files_missing": sorted(dict_missing_file),
            "pairs_unresolved": det_counter.get("UNRESOLVED_MISSING_BOTH", 0)
            + det_counter.get("UNRESOLVED_MISSING_A", 0)
            + det_counter.get("UNRESOLVED_MISSING_B", 0),
        },
        "notes": "deterministic verdicts are heuristic witnesses, not silver truth; thresholds documented in the module docstring",
    }
    summary_path = os.path.join(args.outdir, "gloss_join_summary.json")
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0


def selftest():
    """Synthetic v02 tree: same-lexeme pair shares <s> lemma tokens; a
    different-lexeme pair scores as HOMOGRAPH_SUSPECT; <ls> spans never
    inflate overlap; k1 matching is exact-field."""
    tmp = tempfile.mkdtemp(prefix="hwn_h9_selftest_")
    try:
        d1 = os.path.join(tmp, "v02", "mw")
        d2 = os.path.join(tmp, "v02", "pw")
        os.makedirs(d1)
        os.makedirs(d2)
        with open(os.path.join(d1, "mw.txt"), "w", encoding="utf-8") as fh:
            fh.write(
                "<L>1<pc>1,1<k1>xA<k2>xA\n"
                "<s>xA/</s> ¦ <lex>mfn.</lex> a lover, cherisher, <ls>RV.</ls>;<ls>Śāṅkh.</ls>\n"
                "<LEND>\n"
                "<L>2<pc>1,2<k1>xAbarH<k2>xAbarH\n"
                "<s>xAbarH/</s> a different lexeme entirely\n"
                "<LEND>\n"
            )
        with open(os.path.join(d2, "pw.txt"), "w", encoding="utf-8") as fh:
            fh.write(
                "<L>9<pc>2,1<k1>xA<k2>xA\n"
                "<s>xA/</s> ¦ ein Liebhaber, Beschützer, <ls>Nalop.</ls>\n"
                "<LEND>\n"
            )
        got = collect_dict("mw", {"xA", "xAbarH", "absent"}, tmp)
        assert got is not None
        lem_xa, bod_xa = got["xA"]
        lem_xab, bod_xab = got["xAbarH"]
        assert lem_xa == {"xA"}, lem_xa
        assert "RV" not in bod_xa and "cherisher" in bod_xa, bod_xa  # ls stripped
        assert got["absent"] == (set(), set())
        assert lem_xab == {"xAbarH"}
        # same-lexeme witness across dicts
        j_same_lemma = jaccard(lem_xa, {"xA"})
        assert j_same_lemma == 1.0
        # cross-lexeme: zero lemma overlap, near-zero body overlap -> SUSPECT
        j_lemma = jaccard(lem_xa, lem_xab)
        j_body = jaccard(bod_xa, bod_xab)
        assert j_lemma == 0.0
        assert det_verdict(j_lemma, j_body, True, True) == "HOMOGRAPH_SUSPECT"
        # missing side is explicit
        assert det_verdict(None, None, False, True) == "UNRESOLVED_MISSING_A"
        # missing dict file is reported, not silently empty
        assert collect_dict("zz", {"xA"}, tmp) is None
        # rule of three
        assert abs(rule_of_three_upper(0, 200) - 0.015) < 1e-9
        print("selftest: 8/8 assertions PASS")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gold", default="docs/gold_400_sample.csv")
    ap.add_argument("--labels", default="data/hwn_h9/llm_prescreen_glm.csv")
    ap.add_argument("--csl-orig", dest="csl_orig", default=os.path.join("..", "csl-orig"))
    ap.add_argument("--outdir", default="data/hwn_h9")
    ap.add_argument("--stratum", default="cross_dict_only")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
