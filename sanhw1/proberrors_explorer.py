# -*- coding: utf-8 -*-
"""Filterable convention-violation browser generator (V4) over proberrors/."""
import glob
import json
import os
import sys
from collections import Counter, defaultdict

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_violation_files(proberrors_dir):
    """Parse both `dict:hw:norm:status:` and `hw:DICT` files under proberrors/."""
    records = []
    conv_counts = Counter()
    dict_counts = Counter()

    for path in sorted(glob.glob(os.path.join(proberrors_dir, "*.txt"))):
        fname = os.path.basename(path)
        if fname.endswith("submission.txt"):
            continue
        conv = fname.replace(".txt", "")
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(":")
                if len(parts) >= 4:
                    d_code = parts[0].upper()
                    hw = parts[1]
                    norm = parts[2]
                    status = parts[3]
                elif len(parts) == 2:
                    hw = parts[0]
                    d_code = parts[1].upper()
                    norm = ""
                    status = ""
                else:
                    continue
                conv_counts[conv] += 1
                dict_counts[d_code] += 1
                records.append({
                    "conv": conv,
                    "dict": d_code,
                    "hw": hw,
                    "norm": norm,
                    "status": status,
                })
    return {
        "total_records": len(records),
        "conv_counts": dict(conv_counts.most_common()),
        "dict_counts": dict(dict_counts.most_common()),
        "records": records,
    }


def write_explorer_html(data, out_path, sample_limit=1500):
    conv_trs = "\n".join(
        f"<tr><td>{c}</td><td>{n:,}</td></tr>"
        for c, n in data["conv_counts"].items()
    )
    dict_opts = "\n".join(
        f'<option value="{d}">{d} ({n:,})</option>'
        for d, n in data["dict_counts"].items()
    )
    conv_opts = "\n".join(
        f'<option value="{c}">{c} ({n:,})</option>'
        for c, n in data["conv_counts"].items()
    )
    # Stratified sample across conventions so every convention is represented in client-side explorer
    by_conv = defaultdict(list)
    for r in data["records"]:
        by_conv[r["conv"]].append(r)
    per_conv = max(50, sample_limit // max(1, len(by_conv)))
    sample_rows = []
    for c in sorted(by_conv):
        sample_rows.extend(by_conv[c][:per_conv])

    payload = json.dumps(sample_rows, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>V4 — proberrors/ Convention Violation Explorer (hwnorm1)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 1020px; margin: 2rem auto; padding: 0 1rem; color: #111827; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; }}
  .controls {{ display: flex; gap: 0.75rem; flex-wrap: wrap; margin: 1rem 0; }}
  select, input {{ padding: 0.45rem 0.65rem; border: 1px solid #d1d5db; border-radius: 6px; font-size: 0.9rem; }}
  table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: 0.86rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 0.4rem 0.6rem; text-align: left; }}
  th {{ background: #f3f4f6; }}
</style>
</head>
<body>
<h1>V4: <code>proberrors/</code> Convention Violation Explorer</h1>
<p class="meta">Total parsed records: {data['total_records']:,} · Interactive sample loaded: {len(sample_rows):,} rows across {len(by_conv)} files</p>
<div class="controls">
  <select id="convFilter"><option value="">All conventions</option>{conv_opts}</select>
  <select id="dictFilter"><option value="">All dictionaries</option>{dict_opts}</select>
  <input id="searchBox" type="search" placeholder="Search headword (SLP1)..." />
</div>
<table>
  <thead><tr><th>Convention</th><th>Dict</th><th>Headword</th><th>Normalized / Candidate</th><th>Status</th></tr></thead>
  <tbody id="tbody"></tbody>
</table>
<h2>Per-File Counts (Full Dataset)</h2>
<table style="max-width:420px">
  <thead><tr><th>File</th><th style="text-align:right">Rows</th></tr></thead>
  <tbody>{conv_trs}</tbody>
</table>
<script>
const ROWS = {payload};
const convEl = document.getElementById('convFilter');
const dictEl = document.getElementById('dictFilter');
const searchEl = document.getElementById('searchBox');
const tbody = document.getElementById('tbody');

function render() {{
  const c = convEl.value;
  const d = dictEl.value;
  const q = searchEl.value.trim().toLowerCase();
  const filtered = ROWS.filter(r =>
    (!c || r.conv === c) &&
    (!d || r.dict === d) &&
    (!q || r.hw.toLowerCase().includes(q))
  ).slice(0, 250);
  tbody.innerHTML = filtered.map(r =>
    `<tr><td>${{r.conv}}</td><td>${{r.dict}}</td><td><code>${{r.hw}}</code></td><td><code>${{r.norm}}</code></td><td>${{r.status}}</td></tr>`
  ).join('');
}}
convEl.addEventListener('change', render);
dictEl.addEventListener('change', render);
searchEl.addEventListener('input', render);
render();
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    proberrors_dir = os.path.join(ROOT_DIR, "proberrors")
    out_html = os.path.join(ROOT_DIR, "docs", "viz", "proberrors_explorer.html")
    data = parse_violation_files(proberrors_dir)
    write_explorer_html(data, out_html)
    print(json.dumps({"total_records": data["total_records"], "conv_counts": data["conv_counts"]}, indent=2))
    print(f"Wrote {out_html}")
