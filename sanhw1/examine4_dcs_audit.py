# -*- coding: utf-8 -*-
"""Audit normalization/examine4.txt against DCS-2021 lemmas and hwnorm1c edit-1 neighbors (HWN-H7)."""
import json
import os
import random
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.dirname(os.path.abspath(__file__))
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

from hwnorm1c import normalize_key

SLP1_CHARS = "aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh"
SEED = 20261203


def edit1_neighbor_count(word, vocab_set):
    """Count distinct words in vocab_set at Levenshtein distance 1 from word."""
    neighbors = set()
    n = len(word)
    # Deletions
    for i in range(n):
        cand = word[:i] + word[i + 1:]
        if cand in vocab_set and cand != word:
            neighbors.add(cand)
    # Substitutions
    for i in range(n):
        orig = word[i]
        for c in SLP1_CHARS:
            if c != orig:
                cand = word[:i] + c + word[i + 1:]
                if cand in vocab_set:
                    neighbors.add(cand)
    # Insertions
    for i in range(n + 1):
        for c in SLP1_CHARS:
            cand = word[:i] + c + word[i:]
            if cand in vocab_set:
                neighbors.add(cand)
    return len(neighbors)


def load_word_list(path):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def load_hwnorm1c_keys(path):
    keys = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line and ":" in line:
                keys.add(line.split(":", 1)[0])
    return keys


def audit_examine4(examine_words, hw4_words, normkey_set, dcs_lemmas=None, seed=SEED):
    """Compare examine4.txt against length-matched hw4.txt controls."""
    rng = random.Random(seed)
    by_len = {}
    examine_set = set(examine_words)
    for w in hw4_words:
        if w not in examine_set:
            by_len.setdefault(len(w), []).append(w)

    controls = []
    for w in examine_words:
        pool = by_len.get(len(w))
        if pool:
            controls.append(rng.choice(pool))

    def _summarize(words):
        n = len(words)
        edit1_counts = [edit1_neighbor_count(normalize_key(w), normkey_set) for w in words]
        has_edit1 = sum(1 for c in edit1_counts if c > 0)
        mean_edit1 = sum(edit1_counts) / n if n else 0.0
        res = {
            "n": n,
            "with_edit1_neighbor": has_edit1,
            "edit1_neighbor_rate": round(has_edit1 / n, 4) if n else 0.0,
            "mean_edit1_neighbors": round(mean_edit1, 3),
        }
        if dcs_lemmas is not None:
            dcs_hits = sum(
                1 for w in words
                if (w in dcs_lemmas) or (normalize_key(w) in dcs_lemmas)
            )
            res["dcs_attested"] = dcs_hits
            res["dcs_attestation_rate"] = round(dcs_hits / n, 4) if n else 0.0
        return res

    return {
        "examine4": _summarize(examine_words),
        "hw4_length_matched_control": _summarize(controls),
    }


if __name__ == "__main__":
    examine_path = os.path.join(ROOT_DIR, "normalization", "examine4.txt")
    hw4_path = os.path.join(ROOT_DIR, "normalization", "hw4.txt")
    norm_path = os.path.join(SANHW1_DIR, "hwnorm1c.txt")
    dcs_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(ROOT_DIR), "csl-atlas", "data", "dcs", "dcs_lemma_summary.json"
    )

    dcs_lemmas = None
    if os.path.exists(dcs_path):
        with open(dcs_path, "r", encoding="utf-8") as f:
            dcs_lemmas = set(json.load(f).get("lemmas", {}).keys())

    res = audit_examine4(
        load_word_list(examine_path),
        load_word_list(hw4_path),
        load_hwnorm1c_keys(norm_path),
        dcs_lemmas=dcs_lemmas,
    )
    print(json.dumps(res, indent=2))
