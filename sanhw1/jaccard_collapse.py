# -*- coding: utf-8 -*-
"""Cross-dictionary Jaccard collapse delta (HWN-H6) and V5 heatmap generator."""
import json
import os
import sys
from collections import defaultdict

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.dirname(os.path.abspath(__file__))
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

from hwnorm1c import normalize_key
from norm_prototypes import load_sanhw1_entries

# Core general dictionaries ordered chronologically/by size for readable heatmap
CORE_DICTS = ["MW", "PW", "PWG", "PD", "AP", "MW72", "VCP", "LRV", "SHS", "YAT", "WIL", "SKD", "CAE", "AP90"]


def compute_jaccard_deltas(entries, target_dicts=CORE_DICTS):
    """Compute raw vs normalized pairwise Jaccard similarity across target dictionaries."""
    raw_sets = defaultdict(set)
    norm_sets = defaultdict(set)
    target_set = set(target_dicts)

    for hw, dicts in entries:
        nk = normalize_key(hw)
        for d in dicts:
            if d in target_set:
                raw_sets[d].add(hw)
                norm_sets[d].add(nk)

    pairs = []
    matrix = {}
    for i, da in enumerate(target_dicts):
        matrix[da] = {}
        for j, db in enumerate(target_dicts):
            if i == j:
                matrix[da][db] = 0.0
                continue
            ra, rb = raw_sets[da], raw_sets[db]
            na, nb = norm_sets[da], norm_sets[db]
            j_raw = len(ra & rb) / len(ra | rb) if (ra | rb) else 0.0
            j_norm = len(na & nb) / len(na | nb) if (na | nb) else 0.0
            delta = j_norm - j_raw
            matrix[da][db] = round(delta, 5)
            if i < j:
                pairs.append({
                    "dict_a": da,
                    "dict_b": db,
                    "j_raw": round(j_raw, 4),
                    "j_norm": round(j_norm, 4),
                    "delta_j": round(delta, 4),
                })

    pairs.sort(key=lambda r: r["delta_j"], reverse=True)
    return {"dicts": target_dicts, "matrix": matrix, "top_pairs": pairs[:20]}


def write_heatmap_html(data, out_path):
    dicts = data["dicts"]
    matrix = data["matrix"]
    max_delta = max(
        (abs(matrix[a][b]) for a in dicts for b in dicts if a != b),
        default=0.01,
    )

    header = "".join(f"<th>{d}</th>" for d in dicts)
    rows_html = []
    for i, da in enumerate(dicts):
        cells = [f"<th>{da}</th>"]
        for j, db in enumerate(dicts):
            if i == j:
                cells.append('<td style="background:#f3f4f6;color:#9ca3af">—</td>')
            else:
                val = matrix[da][db]
                alpha = min(0.85, max(0.08, abs(val) / max_delta * 0.85))
                bg = f"rgba(37, 99, 235, {alpha:.2f})" if val >= 0 else f"rgba(220, 38, 38, {alpha:.2f})"
                fg = "#fff" if alpha > 0.45 else "#111827"
                cells.append(f'<td style="background:{bg};color:{fg}">{val*100:+.2f}%</td>')
        rows_html.append("<tr>" + "".join(cells) + "</tr>")

    top_trs = "\n".join(
        f"<tr><td>{p['dict_a']} – {p['dict_b']}</td><td>{p['j_raw']:.4f}</td>"
        f"<td>{p['j_norm']:.4f}</td><td>{p['delta_j']*100:+.2f}%</td></tr>"
        for p in data["top_pairs"]
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>V5 — Cross-Dictionary Jaccard Collapse Heatmap (hwnorm1)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 1080px; margin: 2rem auto; padding: 0 1rem; color: #111827; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; }}
  table {{ border-collapse: collapse; margin: 1.25rem 0; font-size: 0.78rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 0.35rem 0.45rem; text-align: right; }}
  th {{ background: #f3f4f6; text-align: center; }}
</style>
</head>
<body>
<h1>V5: Cross-Dictionary Pairwise Jaccard Gain (&Delta;J = J<sub>norm</sub> &minus; J<sub>raw</sub>)</h1>
<p class="meta">HWN-H6 · Computed from <code>sanhw1/sanhw1.txt</code> before and after <code>hwnorm1c.normalize_key()</code></p>
<table>
  <thead><tr><th></th>{header}</tr></thead>
  <tbody>{"".join(rows_html)}</tbody>
</table>
<h2>Top 20 Dictionary Pairs by Orthographic Collapse Gain (&Delta;J)</h2>
<table>
  <thead><tr><th style="text-align:left">Pair</th><th>J<sub>raw</sub></th><th>J<sub>norm</sub></th><th>&Delta;J</th></tr></thead>
  <tbody>{top_trs}</tbody>
</table>
</body>
</html>
"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    sanhw1_path = os.path.join(SANHW1_DIR, "sanhw1.txt")
    out_html = os.path.join(ROOT_DIR, "docs", "viz", "collapse_heatmap.html")
    entries = load_sanhw1_entries(sanhw1_path)
    data = compute_jaccard_deltas(entries)
    write_heatmap_html(data, out_html)
    print(json.dumps(data["top_pairs"][:10], indent=2))
    print(f"Wrote {out_html}")
