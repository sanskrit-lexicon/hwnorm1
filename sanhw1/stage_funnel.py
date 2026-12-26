"""Stage-funnel attrition & harm analysis (HWN-H2) and V1 HTML visualization."""
import json
import os
import sys
from collections import defaultdict

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.dirname(os.path.abspath(__file__))
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

from hwnorm1c import (
    aH,
    aM,
    ant_at,
    homorganic_nasal,
    iH,
    normalize_key_C,
    rxX_rX,
    rxx_rx,
    ttr_tr,
    uH,
)
from norm_prototypes import load_sanhw1_entries


def count_lines(path):
    with open(path, "r", encoding="utf-8") as f:
        return sum(1 for _ in f)


def compute_stage_metrics(entries):
    """Measure cumulative normkey reduction and same-dict collision harm across hwnorm1c stages."""
    stages = [
        ("Stage 1: Raw sanhw1", lambda k: k),
        ("Stage 2: Homorganic nasal (M -> N/Y/R/n/m)", homorganic_nasal),
        ("Stage 3: Post-r dup & ttr (rxx/rxX/ttr)", lambda k: ttr_tr(rxX_rX(rxx_rx(k)))),
        ("Stage 4: Terminal -ant -> -at", ant_at),
        ("Stage 5: Terminal -aM/-aH/-uH/-iH & cC", lambda k: normalize_key_C(iH(uH(aH(aM(k)))))),
    ]

    current_keys = [hw for hw, _ in entries]
    dict_sets = [dicts for _, dicts in entries]

    prev_buckets = defaultdict(list)
    for idx, k in enumerate(current_keys):
        prev_buckets[k].append(idx)

    results = []
    for name, fn in stages:
        next_keys = [fn(k) for k in current_keys]
        buckets = defaultdict(set)
        changed = 0
        for old_k, new_k in zip(current_keys, next_keys, strict=True):
            if new_k != old_k:
                changed += 1
            buckets[new_k].add(old_k)

        # New merges in this stage that have >=2 distinct old_k in the same dict
        key_to_idxs = defaultdict(list)
        for idx, new_k in enumerate(next_keys):
            key_to_idxs[new_k].append(idx)

        new_merges = 0
        same_dict_collisions = 0
        for new_k, old_set in buckets.items():
            if len(old_set) <= 1:
                continue
            new_merges += 1
            dict_to_old = defaultdict(set)
            for idx in key_to_idxs[new_k]:
                ok = current_keys[idx]
                for d in dict_sets[idx]:
                    dict_to_old[d].add(ok)
            if any(len(oks) > 1 for oks in dict_to_old.values()):
                same_dict_collisions += 1

        harm_rate = (same_dict_collisions / new_merges) if new_merges else 0.0
        results.append({
            "stage": name,
            "unique_keys": len(buckets),
            "keys_changed": changed,
            "new_merges": new_merges,
            "same_dict_collisions": same_dict_collisions,
            "harm_rate": round(harm_rate, 4),
        })
        current_keys = next_keys

    return results


def read_legacy_funnel(norm_dir):
    files = [
        ("hw1.txt", "hw1minushw2.txt"),
        ("hw2.txt", "hw2minushw3.txt"),
        ("hw3.txt", "hw3minushw4.txt"),
        ("hw4.txt", "hw4minushw5.txt"),
        ("hw5.txt", None),
    ]
    out = []
    for hw_file, diff_file in files:
        hw_path = os.path.join(norm_dir, hw_file)
        diff_path = os.path.join(norm_dir, diff_file) if diff_file else None
        out.append({
            "file": hw_file,
            "lines": count_lines(hw_path) if os.path.exists(hw_path) else 0,
            "diff_file": diff_file or "-",
            "diff_lines": count_lines(diff_path) if (diff_path and os.path.exists(diff_path)) else 0,
        })
    return out


def write_funnel_html(stage_rows, legacy_rows, out_path):
    max_keys = max((r["unique_keys"] for r in stage_rows), default=1)
    bars = []
    for i, r in enumerate(stage_rows):
        y = 30 + i * 58
        bar_w = (r["unique_keys"] / max_keys) * 520
        harm_pct = r["harm_rate"] * 100
        color = "#16a34a" if harm_pct < 5 else ("#d97706" if harm_pct < 25 else "#dc2626")
        bars.append(
            f'<text x="10" y="{y + 16}" font-size="12" fill="#111827">{r["stage"]}</text>'
            f'<rect x="300" y="{y}" width="{bar_w:.1f}" height="24" rx="4" fill="{color}" fill-opacity="0.82"/>'
            f'<text x="{308 + bar_w:.1f}" y="{y + 16}" font-size="11" fill="#374151">'
            f'{r["unique_keys"]:,} keys · harm {harm_pct:.1f}% ({r["same_dict_collisions"]}/{r["new_merges"]})</text>'
        )

    stage_trs = "\n".join(
        f"<tr><td>{r['stage']}</td><td>{r['unique_keys']:,}</td><td>{r['keys_changed']:,}</td>"
        f"<td>{r['new_merges']:,}</td><td>{r['same_dict_collisions']:,}</td><td>{r['harm_rate']*100:.2f}%</td></tr>"
        for r in stage_rows
    )
    legacy_trs = "\n".join(
        f"<tr><td>{r['file']}</td><td>{r['lines']:,}</td><td>{r['diff_file']}</td><td>{r['diff_lines']:,}</td></tr>"
        for r in legacy_rows
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>V1 — Staged Normalization Funnel &amp; Harm Waterfall (hwnorm1)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 980px; margin: 2rem auto; padding: 0 1rem; color: #111827; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; }}
  table {{ border-collapse: collapse; width: 100%; margin: 1.5rem 0; font-size: 0.88rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 0.45rem 0.65rem; text-align: right; }}
  th:first-child, td:first-child {{ text-align: left; }}
  th {{ background: #f3f4f6; }}
</style>
</head>
<body>
<h1>V1: Staged Normalization Funnel &amp; Same-Dict Collision Harm</h1>
<p class="meta">HWN-H2 · Live stages from <code>sanhw1/hwnorm1c.py</code> over <code>sanhw1/sanhw1.txt</code> + legacy <code>normalization/hw1..hw5</code> attrition</p>
<svg viewBox="0 0 980 330" width="100%" style="border:1px solid #e5e7eb;border-radius:8px;background:#fff">
  {"".join(bars)}
</svg>
<h2>Live <code>hwnorm1c</code> Stage Metrics</h2>
<table>
  <thead><tr><th>Stage</th><th>Unique Keys</th><th>Changed</th><th>New Merges</th><th>Same-Dict Collisions</th><th>Harm Rate</th></tr></thead>
  <tbody>{stage_trs}</tbody>
</table>
<h2>Committed Legacy <code>normalization/hw1</code>–<code>hw5</code> Funnel</h2>
<table>
  <thead><tr><th>Stage File</th><th>Lines</th><th>Diff File</th><th>Diff Lines</th></tr></thead>
  <tbody>{legacy_trs}</tbody>
</table>
</body>
</html>
"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    sanhw1_path = os.path.join(SANHW1_DIR, "sanhw1.txt")
    norm_dir = os.path.join(ROOT_DIR, "normalization")
    out_html = os.path.join(ROOT_DIR, "docs", "viz", "normalization_funnel.html")
    entries = load_sanhw1_entries(sanhw1_path)
    stage_rows = compute_stage_metrics(entries)
    legacy_rows = read_legacy_funnel(norm_dir)
    write_funnel_html(stage_rows, legacy_rows, out_html)
    print(json.dumps({"stages": stage_rows, "legacy": legacy_rows}, indent=2))
    print(f"Wrote {out_html}")
