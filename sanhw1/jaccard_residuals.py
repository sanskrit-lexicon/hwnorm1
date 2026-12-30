"""HWN-H6 — hwnorm1c Jaccard gain vs csl-atlas distance-matrix residuals.

Agenda item under /acl-uplift (queue Rank 5, 24-12-2026): correlate the
pre- vs post-`hwnorm1c` pairwise Jaccard gain (delta_J_ij) of dictionary pairs
against the residual of the csl-atlas sanhw1 distance matrix, using Spearman
rho.  All inputs are committed, read-only research inputs (two-gates H825):

  sanhw1/sanhw1.txt                       raw (headword, dict codes) corpus
  sanhw1/hwnorm1c.txt                     committed normalized corpus (parity-checked)
  csl-atlas/data/sanhw1_distance_matrix.csv   41x41 Jaccard distance matrix
  csl-atlas/data/sanhw1_jaccard.csv           41x41 raw Jaccard table (snapshot)
  csl-atlas/data/L0/content_convention_scatter.csv   committed L0 residual
  csl-atlas/data/dictionary_inventory.csv      (not needed here)

Residual operationalisations (reported side by side):

  1. convention_residual (primary) -- the csl-atlas committed L0 residual
     `gap = content_similarity - convention_similarity` from
     data/L0/content_convention_scatter.csv (s4_residual.py): the residual of
     the content (sanhw1 distance-matrix) axis against the convention-
     fingerprint axis (Patel-2016-style orthographic/editorial conventions,
     incl. anusvara, post-r duplication, -at/-ant).  Joins 30 of the 41 dicts
     (435 pairs) -- csl-atlas owns the convention matrix coverage.
  2. upgma_tree_residual -- phylogenetic residual: observed distance minus
     UPGMA cophenetic distance on the same 41x41 matrix (deterministic UPGMA
     mirroring csl-atlas scripts/lex_l2_cladogram.py; topology verified equal
     to the committed data/sanhw1_cladogram.newick).  NOTE: cophenetic
     distances are recomputed from the matrix because until 26-12-2026 the
     committed Newick's branch lengths over-summed depths (each merge wrote
     d_ij/2 on its children); csl-atlas PR #754 fixed them to UPGMA height
     differences (topology byte-identical), and the matrix recomputation here
     stays the authority either way.
  3. size_null_residual -- observed distance minus the independence expected
     distance from dictionary sizes: J_exp = |A||B| / (N(|A|+|B|) - |A||B|)
     with N = distinct raw headwords in sanhw1.txt.
  4. raw_distance -- D_obs itself (mechanical reference).

Conventions:

  - Raw sets: per-dict set of headwords from sanhw1.txt (dict codes stripped;
    the two leading-space keys in sanhw1.txt belong to NMMB, outside the
    41-dict matrix).
  - Norm sets: per-dict set of normalize_key(hw) -- the committed cascade;
    verified 1:1 against the committed hwnorm1c.txt grouping (407,034 lines,
    0 dict-set mismatches).
  - delta_J = J_norm - J_raw >= 0 (a function collapses keys, so Jaccard
    cannot decrease).
  - Spearman rho uses average ranks for ties; permutation two-sided p and
    percentile bootstrap CI are seeded (deterministic).
  - snapshot drift: csl-atlas's sanhw1_jaccard.csv is an older 41-dict
    snapshot (25-08-2026 file); pairs whose recomputed raw Jaccard differs
    from it by > 1e-4 are reported and a drift-clean sensitivity set is run.

Reproduce:

    python3 sanhw1/jaccard_residuals.py sanhw1/sanhw1.txt \
        --atlas-dir ../csl-atlas/data --json

  --freeze-csv [PATH]   write frozen pair table (data/hwn_h6/...)
  --heatmap [PATH]      write 41x41 delta_J heatmap HTML
  --selftest            deterministic unit checks (no corpus read)
"""
import argparse
import csv
import json
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from hwnorm1c import normalize_key

DEFAULT_SANHW1 = os.path.join(REPO_ROOT, "sanhw1", "sanhw1.txt")
DEFAULT_HWNORM1C = os.path.join(REPO_ROOT, "sanhw1", "hwnorm1c.txt")
DEFAULT_ATLAS = os.path.normpath(os.path.join(REPO_ROOT, "..", "csl-atlas", "data"))
DEFAULT_CSV = os.path.join(REPO_ROOT, "data", "hwn_h6", "jaccard_residuals_pairs.csv")
DEFAULT_HTML = os.path.join(REPO_ROOT, "docs", "viz", "jaccard_residuals_heatmap.html")

DRIFT_TOL = 1e-4
SEED = 20261224
PERMUTATIONS = 10000
BOOTSTRAP = 1000


# ---------------------------------------------------------------- I/O ----

def load_entries(path):
    """Load (headword, frozenset(dict codes)) from sanhw1.txt.

    Matches the committed hwnorm1c.py convention: the headword is the raw
    text before the first ':' (not stripped); dict codes are stripped.
    """
    entries = []
    with open(path, encoding="utf-8") as f:
        for lineno, raw_line in enumerate(f, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                continue
            hw, sep, dictstr = line.partition(":")
            if not sep or not hw or not dictstr:
                raise ValueError(
                    f"{path}:{lineno}: expected 'word:dicts' line, got {line!r}"
                )
            dicts = frozenset(d.strip() for d in dictstr.split(",") if d.strip())
            entries.append((hw, dicts))
    return entries


def build_dict_sets(entries):
    """Return (raw_sets, norm_sets, groups): per-dict raw/norm sets + groups."""
    raw = defaultdict(set)
    norm = defaultdict(set)
    groups = defaultdict(dict)  # normkey -> {raw_hw: frozenset(dicts)}
    for hw, ds in entries:
        nk = normalize_key(hw)
        groups[nk][hw] = ds
        for d in ds:
            raw[d].add(hw)
            norm[d].add(nk)
    return raw, norm, groups


def verify_hwnorm1c_parity(path, groups):
    """Check that the committed hwnorm1c.txt grouping equals fresh normalize."""
    lines = 0
    mismatches = 0
    with open(path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.rstrip("\r\n")
            lines += 1
            nk, _sep, rest = line.partition(":")
            ds = set()
            for seg in rest.split(";"):
                if ":" in seg:
                    _, d = seg.split(":", 1)
                    ds.update(x.strip() for x in d.split(",") if x.strip())
            g = groups.get(nk)
            if g is None:
                mismatches += 1
                continue
            gd = set()
            for member_ds in g.values():
                gd |= member_ds
            if gd != ds:
                mismatches += 1
    return {
        "hwnorm1c_lines": lines,
        "groups_fresh": len(groups),
        "mismatched_groups": mismatches,
        "parity": lines == len(groups) and mismatches == 0,
    }


def load_matrix(path):
    """Symmetric distance matrix CSV -> (list of dict codes, {pair: distance})."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    dicts = rows[0][1:]
    dist = {}
    for r in rows[1:]:
        a = r[0]
        for b, v in zip(dicts, r[1:], strict=True):
            if a != b and v not in ("", "n/a"):
                dist[frozenset((a, b))] = float(v)
    return dicts, dist


def load_jaccard_snapshot(path):
    """csl-atlas sanhw1_jaccard.csv -> {pair: {jaccard, size_a, size_b,...}}."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            out[frozenset((r["dict_a"], r["dict_b"]))] = {
                "jaccard": float(r["jaccard"]),
                "size_a": int(r["size_a"]),
                "size_b": int(r["size_b"]),
                "intersection": int(r["intersection"]),
                "union": int(r["union"]),
            }
    return out


def load_convention_scatter(path):
    """csl-atlas L0 content<->convention residual (s4_residual.py output)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            out[frozenset((r["a"], r["b"]))] = {
                "content_similarity": float(r["content_similarity"]),
                "convention_similarity": float(r["convention_similarity"]),
                "gap": float(r["gap"]),
            }
    return out


# ---------------------------------------------------------- statistics ----

def _ranks(values):
    """Average ranks (1-based) for ties."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def pearson(x, y):
    n = len(x)
    if n < 2:
        return 0.0
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0.0 or syy == 0.0:
        return 0.0
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True))
    return sxy / math.sqrt(sxx * syy)


def spearman(x, y):
    if len(x) < 2:
        return 0.0
    return pearson(_ranks(x), _ranks(y))


def partial_spearman(x, y, z):
    """Rank partial correlation of x and y controlling z."""
    rx, ry, rz = _ranks(x), _ranks(y), _ranks(z)
    mz = sum(rz) / len(rz)
    sxx = sum((v - mz) ** 2 for v in rz)
    if sxx == 0.0:
        return 0.0
    bx = sum((a - sum(rx) / len(rx)) * (c - mz) for a, c in zip(rx, rz, strict=True)) / sxx
    by = sum((b - sum(ry) / len(ry)) * (c - mz) for b, c in zip(ry, rz, strict=True)) / sxx
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    ex = [a - (mx + bx * (c - mz)) for a, c in zip(rx, rz, strict=True)]
    ey = [b - (my + by * (c - mz)) for b, c in zip(ry, rz, strict=True)]
    return pearson(ex, ey)


def spearman_stats(x, y, permutations=PERMUTATIONS, bootstrap=BOOTSTRAP, seed=SEED):
    """Spearman rho + seeded permutation p + seeded percentile bootstrap CI."""
    n = len(x)
    rho = spearman(x, y)
    out = {"n": n, "rho": round(rho, 6)}

    # permutation null: shuffle the y-rank vector (ties preserved)
    rx = _ranks(x)
    ry = _ranks(y)
    rng = random.Random(seed)
    ge = 0
    for _ in range(permutations):
        shuffled = list(ry)
        rng.shuffle(shuffled)
        if abs(pearson(rx, shuffled)) >= abs(rho) - 1e-15:
            ge += 1
    out["permutations"] = permutations
    out["permutation_p_two_sided"] = round((ge + 1) / (permutations + 1), 6)

    # percentile bootstrap over pairs
    if bootstrap:
        rng = random.Random(seed + 1)
        vals = []
        for _ in range(bootstrap):
            idx = [rng.randrange(n) for _ in range(n)]
            vals.append(spearman([x[i] for i in idx], [y[i] for i in idx]))
        vals.sort()
        lo = vals[int(0.025 * (len(vals) - 1))]
        hi = vals[int(0.975 * (len(vals) - 1))]
        out["bootstrap_n"] = bootstrap
        out["bootstrap_ci95"] = [round(lo, 6), round(hi, 6)]
    return out


# ---------------------------------------------------------------- UPGMA ----

def upgma_cophenetic(dicts, dist):
    """Deterministic UPGMA cophenetic distances (mirrors csl-atlas L2 loop).

    Returns {frozenset((a,b)): cophenetic_distance} for every leaf pair.
    Ties resolve by dictionary insertion order, matching
    csl-atlas scripts/lex_l2_cladogram.py so the topology equals the
    committed data/sanhw1_cladogram.newick.
    """
    labels = sorted(dicts)
    n = len(labels)
    clusters = {i: (labels[i], 1) for i in range(n)}
    dm = {}
    for i in range(n):
        for j in range(i + 1, n):
            dm[(i, j)] = dist[frozenset((labels[i], labels[j]))]
    members = {i: [labels[i]] for i in range(n)}
    coph = {}
    next_id = n
    while len(clusters) > 1:
        active_keys = [k for k in dm if k[0] in clusters and k[1] in clusters]
        if not active_keys:
            break
        i, j = min(active_keys, key=lambda k: dm[k])
        d_ij = dm[(i, j)]
        for a in members[i]:
            for b in members[j]:
                coph[frozenset((a, b))] = d_ij
        ni = clusters[i][1]
        nj = clusters[j][1]
        new_size = ni + nj
        for k in list(clusters.keys()):
            if k in (i, j, next_id):
                continue
            d_ik = dm.get((min(i, k), max(i, k)), 0.0)
            d_jk = dm.get((min(j, k), max(j, k)), 0.0)
            dm[(min(next_id, k), max(next_id, k))] = (d_ik * ni + d_jk * nj) / new_size
        members[next_id] = members[i] + members[j]
        clusters[next_id] = (str(next_id), new_size)
        del clusters[i]
        del clusters[j]
        next_id += 1
    return coph


def jaccard(a, b):
    union = len(a | b)
    return len(a & b) / union if union else 0.0


# ------------------------------------------------------------- analysis ----

def analyse(sanhw1_path, hwnorm1c_path, atlas_dir):
    """Compute delta_J, residuals and all correlations; return a JSON-able dict."""
    entries = load_entries(sanhw1_path)
    raw, norm, groups = build_dict_sets(entries)
    parity = verify_hwnorm1c_parity(hwnorm1c_path, groups)

    matrix_path = os.path.join(atlas_dir, "sanhw1_distance_matrix.csv")
    jaccard_path = os.path.join(atlas_dir, "sanhw1_jaccard.csv")
    conv_path = os.path.join(atlas_dir, "L0", "content_convention_scatter.csv")
    dicts, dist = load_matrix(matrix_path)
    snapshot = load_jaccard_snapshot(jaccard_path)
    conv = load_convention_scatter(conv_path)

    missing = [d for d in dicts if d not in raw]
    if missing:
        raise ValueError(f"matrix dict codes absent from sanhw1: {missing}")

    universe_n = len({hw for hw, _ in entries})
    coph = upgma_cophenetic(dicts, dist)

    rows = []
    for i, a in enumerate(sorted(dicts)):
        for b in sorted(dicts)[i + 1:]:
            k = frozenset((a, b))
            if k not in dist:
                continue
            j_raw = jaccard(raw[a], raw[b])
            j_norm = jaccard(norm[a], norm[b])
            d_obs = dist[k]
            tree_res = d_obs - coph[k]
            sa, sb = len(raw[a]), len(raw[b])
            inter_exp = sa * sb / universe_n
            denom_exp = sa + sb - inter_exp
            j_exp = inter_exp / denom_exp if denom_exp else 0.0
            size_null_res = d_obs - (1.0 - j_exp)
            snap = snapshot.get(k, {})
            snap_j = snap.get("jaccard")
            cv = conv.get(k)
            row = {
                "dict_a": a,
                "dict_b": b,
                "j_raw_snapshot": snap_j,
                "j_raw": round(j_raw, 6),
                "j_norm": round(j_norm, 6),
                "delta_j": round(j_norm - j_raw, 6),
                "d_obs": d_obs,
                "cophenetic": round(coph[k], 6),
                "tree_residual": round(tree_res, 6),
                "size_null_residual": round(size_null_res, 6),
                "convention_gap": cv["gap"] if cv else None,
                "content_similarity": cv["content_similarity"] if cv else None,
                "convention_similarity": cv["convention_similarity"] if cv else None,
            }
            rows.append(row)

    def pick(field, subset=None):
        src = rows if subset is None else subset
        return [r[field] for r in src]

    # drift vs the csl-atlas snapshot
    drift_rows = [r for r in rows if r["j_raw_snapshot"] is not None]
    drifted = [r for r in drift_rows if abs(r["j_raw"] - r["j_raw_snapshot"]) > DRIFT_TOL]
    max_diff = max((abs(r["j_raw"] - r["j_raw_snapshot"]) for r in drift_rows), default=0.0)
    clean_rows = [r for r in rows if r["j_raw_snapshot"] is not None
                  and abs(r["j_raw"] - r["j_raw_snapshot"]) <= DRIFT_TOL]
    drifted_dicts = sorted({d for r in drifted for d in (r["dict_a"], r["dict_b"])})
    size_drift = []
    size_cur = {d: len(raw[d]) for d in dicts}
    snap_size = _snapshot_sizes(jaccard_path)
    for d in sorted(dicts):
        if d in snap_size and snap_size[d] != size_cur[d]:
            size_drift.append({
                "dict": d, "snapshot_size": snap_size[d], "current_size": size_cur[d],
                "diff": size_cur[d] - snap_size[d],
            })

    # convention-axis subset (committed L0 residual)
    conv_rows = [r for r in rows if r["convention_gap"] is not None]
    conv_clean = [r for r in clean_rows if r["convention_gap"] is not None]

    result = {
        "item": "HWN-H6",
        "seed": SEED,
        "denominators": {
            "sanhw1_entries": len(entries),
            "distinct_raw_headwords": universe_n,
            "distinct_normkeys": len(groups),
            "hwnorm1c_groups": parity["hwnorm1c_lines"],
            "matrix_dicts": len(dicts),
            "matrix_pairs": len(rows),
            "convention_pairs": len(conv_rows),
            "snapshot_pairs": len(drift_rows),
            "drift_clean_pairs": len(clean_rows),
            "drift_clean_convention_pairs": len(conv_clean),
        },
        "parity": parity,
        "drift": {
            "tolerance": DRIFT_TOL,
            "pairs_drifted": len(drifted),
            "max_abs_diff": round(max_diff, 6),
            "drifted_dicts": drifted_dicts,
            "size_drift": size_drift,
        },
        "correlations": {
            "convention_residual_primary": {
                "rho": spearman_stats(pick("delta_j", conv_rows), pick("convention_gap", conv_rows)),
                "rho_delta_vs_content_similarity": round(spearman(
                    pick("delta_j", conv_rows), pick("content_similarity", conv_rows)), 6),
                "rho_delta_vs_convention_similarity": round(spearman(
                    pick("delta_j", conv_rows), pick("convention_similarity", conv_rows)), 6),
                "partial_rho_gap_given_content_similarity": round(partial_spearman(
                    pick("delta_j", conv_rows), pick("convention_gap", conv_rows),
                    pick("content_similarity", conv_rows)), 6),
                "partial_rho_convention_similarity_given_content_similarity": round(partial_spearman(
                    pick("delta_j", conv_rows), pick("convention_similarity", conv_rows),
                    pick("content_similarity", conv_rows)), 6),
            },
            "phylogenetic_tree_residual": {
                "rho": spearman_stats(pick("delta_j"), pick("tree_residual")),
                "partial_rho_given_d_obs": round(partial_spearman(
                    pick("delta_j"), pick("tree_residual"), pick("d_obs")), 6),
            },
            "size_null_residual": {
                "rho": spearman_stats(pick("delta_j"), pick("size_null_residual")),
            },
            "raw_distance": {
                "rho": spearman_stats(pick("delta_j"), pick("d_obs")),
            },
            "drift_clean_sensitivity": {
                "raw_distance": spearman_stats(pick("delta_j", clean_rows), pick("d_obs", clean_rows)),
                "phylogenetic_tree_residual": spearman_stats(
                    pick("delta_j", clean_rows), pick("tree_residual", clean_rows)),
                "convention_residual_primary": spearman_stats(
                    pick("delta_j", conv_clean), pick("convention_gap", conv_clean)),
            },
        },
        "top_pairs": sorted(
            rows, key=lambda r: (-r["delta_j"], r["dict_a"], r["dict_b"])
        )[:15],
        "rows": rows,
        "dicts": sorted(dicts),
    }
    result["pair_examples"] = _pair_examples(
        groups, [(r["dict_a"], r["dict_b"]) for r in result["top_pairs"][:5]]
    )
    return result


def _pair_examples(groups, pairs, limit=3):
    """Deterministic raw-form mismatch examples for each requested dict pair.

    For a pair (a, b), scan normkey groups in sorted order and keep the first
    `limit` shared normkeys where both dictionaries are attested but the set
    of raw headwords differs — the surface evidence of what normalization
    collapsed.
    """
    out = {f"{a}-{b}": [] for a, b in pairs}
    need = {f"{a}-{b}": limit for a, b in pairs}
    keys = sorted(groups)
    for nk in keys:
        g = groups[nk]
        if len(g) < 2:
            continue
        for a, b in pairs:
            tag = f"{a}-{b}"
            if need[tag] <= 0:
                continue
            fa = sorted(hw for hw, ds in g.items() if a in ds)
            if not fa:
                continue
            fb = sorted(hw for hw, ds in g.items() if b in ds)
            if not fb or fa == fb:
                continue
            out[tag].append({"normkey": nk, f"{a}_forms": fa, f"{b}_forms": fb,
                             "diff": sorted(set(fa) ^ set(fb))})
            need[tag] -= 1
        if all(v <= 0 for v in need.values()):
            break
    return out


def _snapshot_sizes(path):
    sizes = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            sizes[r["dict_a"]] = int(r["size_a"])
            sizes[r["dict_b"]] = int(r["size_b"])
    return sizes


# --------------------------------------------------------------- output ----

CSV_FIELDS = [
    "dict_a", "dict_b", "j_raw_snapshot", "j_raw", "j_norm", "delta_j",
    "d_obs", "cophenetic", "tree_residual", "size_null_residual",
    "convention_gap", "content_similarity", "convention_similarity",
]


def write_frozen_csv(result, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, lineterminator="\n")
        w.writeheader()
        for r in result["rows"]:
            w.writerow({k: ("" if r[k] is None else r[k]) for k in CSV_FIELDS})


def write_heatmap(result, path):
    dicts = result["dicts"]
    cell = {(r["dict_a"], r["dict_b"]): r["delta_j"] for r in result["rows"]}
    max_d = max(cell.values()) if cell else 0.01
    header = "".join(f"<th>{d}</th>" for d in dicts)
    body = []
    for i, da in enumerate(dicts):
        cells = [f"<th>{da}</th>"]
        for j, db in enumerate(dicts):
            if i == j:
                cells.append('<td style="background:#f3f4f6;color:#9ca3af">—</td>')
                continue
            val = cell.get((da, db), cell.get((db, da)))
            if val is None:
                cells.append('<td style="background:#f3f4f6;color:#9ca3af"></td>')
                continue
            alpha = min(0.85, max(0.05, val / max_d * 0.85))
            fg = "#fff" if alpha > 0.45 else "#111827"
            cells.append(f'<td style="background:rgba(37,99,235,{alpha:.2f});color:{fg}">{val*100:+.2f}%</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    top = result["top_pairs"][:20]

    def gap_cell(r):
        return "" if r["convention_gap"] is None else f"{r['convention_gap']:+.4f}"

    top_rows = "\n".join(
        f"<tr><td>{r['dict_a']}–{r['dict_b']}</td><td>{r['j_raw']:.4f}</td>"
        f"<td>{r['j_norm']:.4f}</td><td>{r['delta_j']*100:+.2f}%</td>"
        f"<td>{r['d_obs']:.4f}</td><td>{r['tree_residual']:+.4f}</td>"
        f"<td>{gap_cell(r)}</td></tr>"
        for r in top
    )
    conv = result["correlations"]["convention_residual_primary"]["rho"]
    tree = result["correlations"]["phylogenetic_tree_residual"]["rho"]
    raw = result["correlations"]["raw_distance"]["rho"]
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>HWN-H6 — hwnorm1c Jaccard gain vs csl-atlas distance-matrix residuals</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 1180px; margin: 2rem auto; padding: 0 1rem; color: #111827; }}
  .meta {{ color: #4b5563; font-size: 0.9rem; }}
  table {{ border-collapse: collapse; margin: 1.25rem 0; font-size: 0.68rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 0.28rem 0.38rem; text-align: right; }}
  th {{ background: #f3f4f6; text-align: center; }}
  td:first-child, th:first-child {{ text-align: left; }}
</style>
</head>
<body>
<h1>HWN-H6: Cross-Dictionary Pairwise Jaccard Gain (&Delta;J = J<sub>norm</sub> &minus; J<sub>raw</sub>)</h1>
<p class="meta">41 csl-atlas dictionaries · 820 pairs · computed from <code>sanhw1/sanhw1.txt</code> before and after <code>hwnorm1c.normalize_key()</code> (parity-checked against committed <code>sanhw1/hwnorm1c.txt</code>).</p>
<p class="meta">Spearman &rho;(&Delta;J, convention residual) = <b>{conv['rho']:+.4f}</b> (n={conv['n']}, permutation p={conv['permutation_p_two_sided']}) · &rho;(&Delta;J, UPGMA tree residual) = {tree['rho']:+.4f} (n={tree['n']}) · &rho;(&Delta;J, D<sub>obs</sub>) = {raw['rho']:+.4f} (n={raw['n']}).</p>
<table>
  <thead><tr><th></th>{header}</tr></thead>
  <tbody>{"".join(body)}</tbody>
</table>
<h2>Top 20 pairs by &Delta;J</h2>
<table>
  <thead><tr><th>Pair</th><th>J<sub>raw</sub></th><th>J<sub>norm</sub></th><th>&Delta;J</th><th>D<sub>obs</sub></th><th>tree residual</th><th>convention gap</th></tr></thead>
  <tbody>{top_rows}</tbody>
</table>
</body>
</html>
"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)


def format_summary(result):
    lines = []
    lines.append("HWN-H6 — hwnorm1c Jaccard gain vs csl-atlas distance-matrix residuals")
    d = result["denominators"]
    lines.append(
        f"entries={d['sanhw1_entries']} dicts={d['matrix_dicts']} pairs={d['matrix_pairs']} "
        f"convention_pairs={d['convention_pairs']} drift_clean={d['drift_clean_pairs']}"
    )
    lines.append(f"hwnorm1c parity: {result['parity']}")
    dr = result["drift"]
    lines.append(
        f"snapshot drift: {dr['pairs_drifted']} pairs > {dr['tolerance']} (max {dr['max_abs_diff']}); "
        f"dicts={dr['drifted_dicts']}"
    )
    for name, block in result["correlations"].items():
        if name == "drift_clean_sensitivity":
            continue
        if "rho" in block and isinstance(block["rho"], dict):
            r = block["rho"]
            lines.append(f"{name}: rho={r['rho']:+.4f} n={r['n']} p={r['permutation_p_two_sided']} ci={r.get('bootstrap_ci95')}")
        else:
            lines.append(f"{name}: {block}")
    for name in ("raw_distance", "phylogenetic_tree_residual", "convention_residual_primary"):
        r = result["correlations"]["drift_clean_sensitivity"][name]
        lines.append(f"drift-clean {name}: rho={r['rho']:+.4f} n={r['n']} p={r['permutation_p_two_sided']}")
    lines.append("top pairs by delta_J:")
    for r in result["top_pairs"][:10]:
        gap = "" if r["convention_gap"] is None else f" gap={r['convention_gap']:+.4f}"
        lines.append(
            f"  {r['dict_a']}-{r['dict_b']}: dJ={r['delta_j']:.4f} "
            f"(J {r['j_raw']:.4f}->{r['j_norm']:.4f}) D={r['d_obs']:.4f} tree_res={r['tree_residual']:+.4f}{gap}"
        )
    lines.append("raw-form collapse examples (top 5 pairs):")
    for tag, exs in result.get("pair_examples", {}).items():
        for ex in exs:
            lines.append(
                f"  {tag} nk={ex['normkey']}: {ex['diff']} ({ex[tag.split('-')[0] + '_forms']} vs "
                f"{ex[tag.split('-')[1] + '_forms']})"
            )
    return "\n".join(lines)


# ------------------------------------------------------------- selftest ----

def selftest():
    """Deterministic checks on synthetic inputs (no corpus read)."""
    # Spearman known value (no ties)
    assert abs(spearman([1, 2, 3, 4], [2, 1, 4, 3]) - 0.6) < 1e-12
    # Spearman with ties by average ranks
    assert abs(spearman([1, 1, 2], [1, 2, 3]) - 0.8660254037844387) < 1e-9
    # Spearman perfect +/- 1
    assert abs(spearman([1, 2, 3], [5, 6, 7]) - 1.0) < 1e-12
    assert abs(spearman([1, 2, 3], [7, 6, 5]) + 1.0) < 1e-12
    # partial correlation reduces to ordinary when z is independent noise? sanity: constant z -> 0
    assert abs(partial_spearman([1, 2, 3, 4], [1, 3, 2, 4], [1, 1, 1, 1])) < 1e-12
    # permutation determinism + floor for perfect correlation
    a = [1, 2, 3, 4, 5, 6]
    b = [2, 4, 3, 6, 5, 7]
    s1 = spearman_stats(a, b, permutations=199, bootstrap=0, seed=7)
    s2 = spearman_stats(a, b, permutations=199, bootstrap=0, seed=7)
    assert s1["rho"] == s2["rho"] and s1["permutation_p_two_sided"] == s2["permutation_p_two_sided"]
    # for large n a random shuffle never matches a perfect monotone ordering,
    # so the permutation p collapses to the +1 floor 1/(perms+1)
    big_x = list(range(30))
    perfect = spearman_stats(big_x, [10 * v for v in big_x], permutations=99, bootstrap=0, seed=1)
    assert abs(perfect["rho"] - 1.0) < 1e-12
    assert perfect["permutation_p_two_sided"] == round(1 / 100, 6)
    # UPGMA cophenetic recovers an ultrametric matrix exactly
    labels = ["A", "B", "C", "D"]
    ut = {}
    pairs = {("A", "B"): 0.2, ("C", "D"): 0.6}
    for i, x in enumerate(labels):
        for y in labels[i + 1:]:
            ut[frozenset((x, y))] = pairs.get((x, y), 1.0)
    coph = upgma_cophenetic(labels, ut)
    assert len(coph) == 6
    for k, v in ut.items():
        assert abs(coph[k] - v) < 1e-12, (k, coph[k], v)
    # Jaccard monotonicity under key collapse
    raw = [{"karmma"}, {"karma"}]
    norm = [{"karma"}, {"karma"}]
    assert jaccard(*raw) == 0.0
    assert jaccard(*norm) == 1.0
    assert jaccard(*norm) >= jaccard(*raw)
    print("selftest OK")


# ------------------------------------------------------------------ CLI ----

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("sanhw1", nargs="?", default=DEFAULT_SANHW1)
    p.add_argument("--hwnorm1c", default=DEFAULT_HWNORM1C)
    p.add_argument("--atlas-dir", default=DEFAULT_ATLAS)
    p.add_argument("--json", action="store_true")
    p.add_argument("--freeze-csv", nargs="?", const=DEFAULT_CSV, default=None)
    p.add_argument("--heatmap", nargs="?", const=DEFAULT_HTML, default=None)
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args(argv)

    if args.selftest:
        selftest()
        return 0

    result = analyse(args.sanhw1, args.hwnorm1c, args.atlas_dir)
    if args.freeze_csv:
        write_frozen_csv(result, args.freeze_csv)
    if args.heatmap:
        write_heatmap(result, args.heatmap)

    if args.json:
        slim = dict(result)
        slim["rows"] = result["rows"]
        print(json.dumps(slim, indent=2, ensure_ascii=False, sort_keys=False))
    else:
        print(format_summary(result))
        if args.freeze_csv:
            print(f"wrote {args.freeze_csv}")
        if args.heatmap:
            print(f"wrote {args.heatmap}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
