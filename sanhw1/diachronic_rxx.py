# -*- coding: utf-8 -*-
"""Diachronic post-r gemination (rCC vs rC) analysis (HWN-H3) and V2 timeline generator."""
import json
import math
import os
import re
import sys
from collections import defaultdict

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.dirname(os.path.abspath(__file__))
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

from norm_prototypes import load_sanhw1_entries

_CONSONANTS = "kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh"
_RE_RXX = re.compile(rf"r([{_CONSONANTS}])\1")
_RE_RX = re.compile(rf"r([{_CONSONANTS}])(?![{_CONSONANTS}])")

# Verified publication years and traditions from csl-atlas/data/dictionary_inventory.csv
DICT_METADATA = {
    "WIL": (1832, "European", "Wilson (1832)"),
    "YAT": (1846, "European", "Yates (1846)"),
    "BOP": (1847, "European", "Bopp (1847)"),
    "PWG": (1855, "European", "Böhtlingk & Roth PWG (1855)"),
    "GST": (1856, "European", "Goldstücker (1856)"),
    "ARMH": (1861, "Indian", "Abhidhānaratnamālā (1861)"),
    "BUR": (1866, "European", "Burnouf (1866)"),
    "BEN": (1866, "European", "Benfey (1866)"),
    "MW72": (1872, "European", "Monier-Williams (1872)"),
    "GRA": (1873, "European", "Grassmann (1873)"),
    "VCP": (1873, "Indian", "Vācaspatyam (1873)"),
    "PW": (1879, "European", "Böhtlingk PW (1879)"),
    "LAN": (1884, "European", "Lanman (1884)"),
    "SKD": (1886, "Indian", "Śabdakalpadruma (1886)"),
    "CCS": (1887, "European", "Cappeller CCS (1887)"),
    "LRV": (1889, "Indian", "Vaidya LRV (1889)"),
    "AP90": (1890, "Indian", "Apte (1890)"),
    "CAE": (1891, "European", "Cappeller CAE (1891)"),
    "MD": (1893, "European", "Macdonell (1893)"),
    "MW": (1899, "European", "Monier-Williams (1899)"),
    "SHS": (1900, "Indian", "Śabda-Sāgara (1900)"),
    "SCH": (1928, "European", "Schmidt (1928)"),
    "STC": (1932, "European", "Stchoupak (1932)"),
    "AP": (1957, "Indian", "Apte rev. (1957)"),
    "PD": (1976, "Indian", "Deccan College PD (1976)"),
}


def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def compute_diachronic_rxx(entries):
    """Compute per-dictionary rCC vs rC counts and correlation with dictyear."""
    total = defaultdict(int)
    rxx = defaultdict(int)
    rx = defaultdict(int)

    for hw, dicts in entries:
        has_rxx = bool(_RE_RXX.search(hw))
        has_rx = bool(_RE_RX.search(hw))
        for d in dicts:
            total[d] += 1
            if has_rxx:
                rxx[d] += 1
            elif has_rx:
                rx[d] += 1

    rows = []
    for d, (year, tradition, label) in sorted(DICT_METADATA.items(), key=lambda kv: kv[1][0]):
        n_rxx = rxx[d]
        n_rx = rx[d]
        denom = n_rxx + n_rx
        rate = (n_rxx / denom) if denom else 0.0
        rows.append({
            "dict": d,
            "label": label,
            "year": year,
            "tradition": tradition,
            "total_hw": total[d],
            "rxx_count": n_rxx,
            "rx_count": n_rx,
            "rxx_rate": round(rate, 4),
        })

    years = [r["year"] for r in rows if (r["rxx_count"] + r["rx_count"]) > 0]
    rates = [r["rxx_rate"] for r in rows if (r["rxx_count"] + r["rx_count"]) > 0]
    r_val = pearson_r(years, rates)

    pre_1900 = [r["rxx_rate"] for r in rows if r["year"] <= 1900]
    post_1900 = [r["rxx_rate"] for r in rows if r["year"] > 1900]
    euro = [r["rxx_rate"] for r in rows if r["tradition"] == "European"]
    ind = [r["rxx_rate"] for r in rows if r["tradition"] == "Indian"]

    return {
        "rows": rows,
        "pearson_r_year_vs_rxx_rate": round(r_val, 4),
        "mean_rxx_rate_le_1900": round(sum(pre_1900) / len(pre_1900), 4) if pre_1900 else 0.0,
        "mean_rxx_rate_gt_1900": round(sum(post_1900) / len(post_1900), 4) if post_1900 else 0.0,
        "mean_rxx_rate_european": round(sum(euro) / len(euro), 4) if euro else 0.0,
        "mean_rxx_rate_indian": round(sum(ind) / len(ind), 4) if ind else 0.0,
    }


def write_timeline_html(stats, out_path):
    """Render self-contained V2 SVG scatter timeline HTML."""
    rows = stats["rows"]
    max_rate = max((r["rxx_rate"] for r in rows), default=0.5)
    y_max = max(0.35, math.ceil(max_rate * 20) / 20.0)
    w, h = 880, 420
    pad_l, pad_r, pad_t, pad_b = 70, 40, 40, 60
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    def x_pos(yr):
        return pad_l + ((yr - 1825) / (1985 - 1825)) * plot_w

    def y_pos(rate):
        return pad_t + plot_h - (rate / y_max) * plot_h

    points = []
    for r in rows:
        cx = x_pos(r["year"])
        cy = y_pos(r["rxx_rate"])
        rad = max(4.0, min(14.0, math.sqrt(r["total_hw"] / 1500.0)))
        color = "#1d4ed8" if r["tradition"] == "European" else "#b45309"
        pct = f"{r['rxx_rate'] * 100:.1f}%"
        points.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{color}" fill-opacity="0.78" '
            f'stroke="#111827" stroke-width="1"><title>{r["label"]}: {pct} '
            f'({r["rxx_count"]}/{r["rxx_count"] + r["rx_count"]})</title></circle>'
            f'<text x="{cx:.1f}" y="{cy - rad - 3:.1f}" font-size="10" text-anchor="middle" fill="#374151">{r["dict"]}</text>'
        )

    grid_lines = []
    for i in range(6):
        val = (y_max / 5.0) * i
        gy = y_pos(val)
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="#e5e7eb" />'
            f'<text x="{pad_l - 8}" y="{gy + 4:.1f}" font-size="11" text-anchor="end" fill="#4b5563">{val*100:.0f}%</text>'
        )
    for yr in range(1830, 1990, 20):
        gx = x_pos(yr)
        grid_lines.append(
            f'<line x1="{gx:.1f}" y1="{pad_t}" x2="{gx:.1f}" y2="{h - pad_b}" stroke="#f3f4f6" />'
            f'<text x="{gx:.1f}" y="{h - pad_b + 18}" font-size="11" text-anchor="middle" fill="#4b5563">{yr}</text>'
        )

    table_rows = "\n".join(
        f"<tr><td>{r['dict']}</td><td>{r['year']}</td><td>{r['tradition']}</td>"
        f"<td>{r['total_hw']:,}</td><td>{r['rxx_count']:,}</td><td>{r['rx_count']:,}</td>"
        f"<td>{r['rxx_rate']*100:.2f}%</td></tr>"
        for r in rows
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>V2 — Diachronic Post-r Gemination Timeline (hwnorm1)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #111827; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; margin-bottom: 1rem; }}
  .kpi {{ display: flex; gap: 1rem; flex-wrap: wrap; margin: 1rem 0; }}
  .card {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 0.75rem 1rem; background: #f9fafb; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 1.5rem; font-size: 0.88rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 0.4rem 0.6rem; text-align: right; }}
  th:first-child, td:first-child, th:nth-child(3), td:nth-child(3) {{ text-align: left; }}
  th {{ background: #f3f4f6; }}
</style>
</head>
<body>
<h1>V2: Diachronic Post-<code>r</code> Gemination Rate (<code>rCC / (rCC + rC)</code>)</h1>
<p class="meta">HWN-H3 · Source: <code>sanhw1/sanhw1.txt</code> joined with publication years · Blue = European tradition, Amber = Indian tradition</p>
<div class="kpi">
  <div class="card"><strong>Pearson r (year vs rate):</strong> {stats['pearson_r_year_vs_rxx_rate']}</div>
  <div class="card"><strong>Mean &le; 1900:</strong> {stats['mean_rxx_rate_le_1900']*100:.2f}%</div>
  <div class="card"><strong>Mean &gt; 1900:</strong> {stats['mean_rxx_rate_gt_1900']*100:.2f}%</div>
  <div class="card"><strong>European mean:</strong> {stats['mean_rxx_rate_european']*100:.2f}%</div>
  <div class="card"><strong>Indian mean:</strong> {stats['mean_rxx_rate_indian']*100:.2f}%</div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" style="border:1px solid #e5e7eb;border-radius:8px;background:#fff">
  {"".join(grid_lines)}
  <line x1="{pad_l}" y1="{h - pad_b}" x2="{w - pad_r}" y2="{h - pad_b}" stroke="#374151" />
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h - pad_b}" stroke="#374151" />
  {"".join(points)}
</svg>
<table>
  <thead><tr><th>Dict</th><th>Year</th><th>Tradition</th><th>Headwords</th><th>rCC</th><th>rC</th><th>rCC Rate</th></tr></thead>
  <tbody>{table_rows}</tbody>
</table>
</body>
</html>
"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    args = sys.argv[1:]
    sanhw1_path = args[0] if args else os.path.join(SANHW1_DIR, "sanhw1.txt")
    out_html = args[1] if len(args) > 1 else os.path.join(ROOT_DIR, "docs", "viz", "convention_timeline.html")
    entries = load_sanhw1_entries(sanhw1_path)
    stats = compute_diachronic_rxx(entries)
    write_timeline_html(stats, out_html)
    print(json.dumps({k: v for k, v in stats.items() if k != "rows"}, indent=2))
    print(f"Wrote {out_html} ({len(stats['rows'])} dictionaries)")
