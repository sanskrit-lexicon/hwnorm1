_Created: 24-12-2026 · Last updated: 24-12-2026_
_Model: GLM-5.3-Flash (`zai-coding-plan/glm-5.3-flash`) — deterministic statistics only; no LLM judged any data row._

# HWN-H6 — Cross-Dictionary Jaccard Gain vs `csl-atlas` Distance-Matrix Residuals (results)

Uplift item under `/acl-uplift` (agenda queue Rank 5, 24-12-2026 re-ranked queue). Design ancestor: the `HWN-H6` hypothesis row in [`docs/HWNORM1_RESEARCH_AGENDA.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWNORM1_RESEARCH_AGENDA.md). Fence honoured (two-gates, H825): `sanhw1/hwnorm1c.py`, committed `sanhw1/hwnorm1c.txt`, its invariant tests, and every shipping gate are read-only inputs — descriptive correlation only, no rule promoted. Every number below is recomputable from one committed command.

## Design (one committed script, four residual operationalisations)

[`sanhw1/jaccard_residuals.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/jaccard_residuals.py) rebuilds per-dictionary raw and normalized headword sets from `sanhw1/sanhw1.txt` using the committed `normalize_key()`, computes the pairwise Jaccard gain

$$\Delta J_{ij} = J_{\mathrm{norm}}(i,j) - J_{\mathrm{raw}}(i,j) \ge 0$$

(the hypothesis title's `n_variants / n_headwords` density is operationalized, per the agenda Method line, as this pairwise Jaccard gain $\Delta J$); the script computes it for all 820 dictionary pairs of the 41-dict `csl-atlas` distance matrix, and correlates it (Spearman $\rho$, average ranks for ties) against four residual axes reported side by side:

1. **Convention residual (primary, pre-registered by the agenda):** the `csl-atlas` committed L0 residual `gap = content_similarity − convention_similarity` from [`data/L0/content_convention_scatter.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/L0/content_convention_scatter.csv) (`scripts/L0/s4_residual.py`; 435 pairs over the 30 dictionaries that carry a convention fingerprint). `content_similarity` is the raw Jaccard similarity; `convention_similarity = 1 − convention_distance` on the Patel-2016-style orthographic-convention axis (`B_whamming`: anusvāra, post-`r` duplication, `-at`/`-ant`, etc.). `csl-atlas` owns the convention matrix (30/41 dicts coverage).
2. **UPGMA phylogenetic tree residual:** $D_{\mathrm{obs}} - \text{cophenetic}_{\mathrm{UPGMA}}$. Cophenetic distances are deterministically recomputed from the committed [`sanhw1_distance_matrix.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/sanhw1_distance_matrix.csv) mirroring `csl-atlas` `scripts/lex_l2_cladogram.py`; the topology equals the committed `sanhw1_cladogram.newick` (verified equal after stripping lengths). The committed Newick's branch lengths are **not used** by this analysis: until 26-12-2026 they wrote $d_{ij}/2$ on each child at every merge and over-summed depths; [`csl-atlas` PR #754](https://github.com/sanskrit-lexicon/csl-atlas/pull/754) fixed them to UPGMA height differences (path sums now equal the merge distance, LAN–MW 0.8738), with the topology byte-identical — the script's cophenetic distances remain the authority.
3. **Size-null residual:** $D_{\mathrm{obs}} - (1 - J_{\mathrm{exp}})$, where $J_{\mathrm{exp}} = \frac{|A||B|}{N(|A|+|B|) - |A||B|}$ is the independence-expected Jaccard of the raw headword sets against the whole `sanhw1.txt` universe ($N = 470{,}843$).
4. **Raw distance** $D_{\mathrm{obs}} = 1 - J_{\mathrm{raw}}$ (mechanical reference).

**Inference:** seeded (seed `20261224`) two-sided permutation $p$ (10,000 shuffles of the response ranks, $+1$ floor) and 1,000-resample percentile bootstrap 95% CI. **Parity fence:** fresh normalization is verified against the committed `sanhw1/hwnorm1c.txt` grouping (407,034 lines, 0 mismatched dictionary-set unions).

**Snapshot-drift layer:** the committed `csl-atlas/data/sanhw1_jaccard.csv` is an older snapshot than the current `sanhw1.txt`. Pairs whose recomputed raw Jaccard differs from that snapshot by more than `1e-4` are counted, and every headline correlation is repeated on the drift-clean subset.

**Frozen outputs:** pair table [`data/hwn_h6/jaccard_residuals_pairs.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/data/hwn_h6/jaccard_residuals_pairs.csv) (820 rows) and heatmap [`docs/viz/jaccard_residuals_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/jaccard_residuals_heatmap.html) (41×41 $\Delta J$ grid + top-20 table).

## Denominators (H800 rule)

| Quantity | Value |
|---|---:|
| `sanhw1.txt` entries / distinct raw headwords | 470,843 / 470,843 |
| distinct `normalize_key()` normkeys | 407,034 |
| committed `hwnorm1c.txt` lines / mismatched groups | 407,034 / 0 (parity true) |
| matrix dictionaries / dictionary pairs | 41 / 820 |
| convention-axis dictionaries / pairs | 30 / 435 |
| snapshot pairs with drift > 1e-4 | 64 (max abs diff 0.064107) |
| drift-clean pairs / drift-clean convention pairs | 756 / 385 |
| pairs with $\Delta J > 0$ | 799 / 820 (min 0.0, max 0.397364, mean 0.0150) |
| permutation shuffles / bootstrap resamples | 10,000 / 1,000 |

Snapshot drift is concentrated in dictionary size changes: 9 dictionaries move size — BEN 17,036 → 24,657 (+7,621), AP 88,667 → 88,880 (+213), ACC 32,576 → 32,585 (+9), SHS 46,730 → 46,733 (+3), IEG 7,575 → 7,568 (−7), LRV 48,259 → 48,258 (−1), MW 194,084 → 194,083 (−1), PWG 106,083 → 106,082 (−1), WIL 43,939 → 43,938 (−1).

## Results — Spearman $\rho(\Delta J, \text{residual})$

| Residual axis | n | $\rho$ | permutation p | bootstrap 95% CI |
|---|---:|---:|---:|---|
| **Convention residual `gap` (primary)** | 435 | **+0.4721** | 0.0001 | [+0.3970, +0.5406] |
| UPGMA tree residual | 820 | −0.0603 | 0.0865 | [−0.1353, +0.0133] |
| Size-null residual | 820 | −0.4920 | 0.0001 | [−0.5552, −0.4280] |
| Raw distance $D_{\mathrm{obs}}$ | 820 | −0.6347 | 0.0001 | [−0.6811, −0.5838] |

**Drift-clean sensitivity (756 pairs, 385 on the convention axis):**

| Residual axis | n | $\rho$ | permutation p | bootstrap 95% CI |
|---|---:|---:|---:|---|
| **Convention residual `gap` (primary)** | 385 | **+0.4791** | 0.0001 | [+0.3991, +0.5520] |
| UPGMA tree residual | 756 | −0.0047 | 0.8963 | [−0.0901, +0.0690] |
| Raw distance $D_{\mathrm{obs}}$ | 756 | −0.6196 | 0.0001 | [−0.6698, −0.5652] |

**Primary-axis decomposition (n = 435, the honest split of the +0.4721):**

| Component | $\rho$ |
|---|---:|
| $\rho(\Delta J,\ \text{content\_similarity} = J_{\mathrm{raw}})$ | +0.4873 |
| $\rho(\Delta J,\ \text{convention\_similarity})$ | −0.2308 |
| partial $\rho(\Delta J,\ \text{gap} \mid \text{content\_similarity})$ | +0.3561 |
| partial $\rho(\Delta J,\ \text{convention\_similarity} \mid \text{content\_similarity})$ | −0.3654 |
| partial $\rho(\Delta J,\ \text{tree residual} \mid D_{\mathrm{obs}})$ (n = 820) | +0.2307 |

The composite `gap = content_similarity − convention_similarity` is positively driven by raw content overlap (+0.4873); holding that overlap fixed, the independent convention-axis contribution is **−0.3654** — at equal raw Jaccard, larger $\Delta J$ goes with *lower* convention similarity (larger orthographic divergence between the two dictionaries).

## Top pairs by $\Delta J$

| # | Pair | $J_{\mathrm{raw}} \to J_{\mathrm{norm}}$ | $\Delta J$ | $D_{\mathrm{obs}}$ | tree residual | convention gap |
|---:|---|---:|---:|---:|---:|---:|
| 1 | SKD–WIL | 0.0698 → 0.4672 | +0.3974 | 0.9302 | +0.0137 | −0.2782 |
| 2 | SKD–YAT | 0.0612 → 0.4407 | +0.3795 | 0.9388 | +0.0223 | −0.2419 |
| 3 | SHS–SKD | 0.0636 → 0.4417 | +0.3781 | 0.9364 | +0.0199 | −0.1580 |
| 4 | SKD–VCP | 0.0841 → 0.4453 | +0.3612 | 0.9159 | −0.0006 | −0.5905 |
| 5 | LRV–SKD | 0.0507 → 0.3386 | +0.2879 | 0.9493 | +0.0328 | −0.1954 |
| 6 | AP90–MW72 | 0.2127 → 0.4982 | +0.2855 | 0.7873 | −0.1292 | −0.0848 |
| 7 | AP–LRV | 0.1543 → 0.3656 | +0.2114 | 0.8457 | −0.0708 | +0.0317 |
| 8 | PWG–SKD | 0.0390 → 0.2382 | +0.1992 | 0.9610 | +0.0445 | −0.0964 |
| 9 | AP90–SHS | 0.1310 → 0.3270 | +0.1959 | 0.8690 | −0.0475 | −0.3431 |
| 10 | AP90–WIL | 0.1222 → 0.3109 | +0.1887 | 0.8778 | −0.0387 | −0.2738 |
| 11 | ABCH–SKD | 0.0410 → 0.2296 | +0.1886 | 0.9590 | +0.0425 | — |
| 12 | AP90–YAT | 0.1316 → 0.3199 | +0.1883 | 0.8684 | −0.0481 | −0.1505 |
| 13 | BUR–SKD | 0.0364 → 0.2238 | +0.1874 | 0.9636 | +0.0471 | −0.1410 |
| 14 | AP90–LRV | 0.1566 → 0.3396 | +0.1831 | 0.8434 | −0.0731 | −0.2233 |
| 15 | MW72–SKD | 0.0320 → 0.2119 | +0.1798 | 0.9680 | +0.0515 | −0.1345 |

**Collapse mechanism (recomputable `pair_examples` output):** the top pairs are dominated by the committed stage-5 family (citation-final `-H`/`-M` stripping). Representative deterministic samples from the script: SKD–WIL normkey `ABAsa` — SKD `ABAsaH` vs WIL `ABAsa`; SKD–YAT normkey `ABAsvara` — SKD `ABAsvaraH` vs YAT `ABAsvara`; LRV–SKD normkey `ABAzaRa` — SKD `ABAzaRaM` vs LRV `ABAzaRa`. `hwnorm1c.normalize_key()` unifies both sides of each pair, so a raw Jaccard near zero (0.03–0.08) jumps to 0.34–0.47 against WIL/YAT/SHS/VCP/LRV and 0.21–0.24 against the remaining SKD partners in the top 15.

## Verdict

1. **H6 is supported on its pre-registered residual axis:** $\rho(\Delta J, \text{convention gap}) = +0.4721$ (n = 435, permutation p = 0.0001, bootstrap 95% CI [+0.3970, +0.5406]); drift-clean it is +0.4791 (n = 385). Pairs with more convention divergence relative to content gain systematically more Jaccard when normalized.
2. **The independent convention component is real but smaller than the raw composite suggests:** the composite `gap` is itself positively tied to raw content overlap ($\rho(\Delta J, J_{\mathrm{raw}}) = +0.4873$); holding raw overlap fixed, $\Delta J$ still rises as convention similarity falls (partial $\rho = -0.3654$; equivalently partial $\rho(\Delta J, \text{gap} \mid J_{\mathrm{raw}}) = +0.3561$). The H6 mechanism — orthographic house-style divergence produces Jaccard gain — survives the decomposition at a moderate effect size.
3. **The phylogenetic branch residual is null:** $\rho(\Delta J, \text{UPGMA tree residual}) = -0.0603$ (p = 0.0865) and drift-clean −0.0047 (p = 0.8963). $\Delta J$ does not track where the committed `csl-atlas` cladogram topology misfits the distance matrix.
4. **Size-null and raw-distance axes reflect overlap geometry, not convention:** $\rho(\Delta J, \text{size-null residual}) = -0.4920$ and $\rho(\Delta J, D_{\mathrm{obs}}) = -0.6347$; pairs that already share more raw headwords have more opportunity to collapse keys. This is the expected mechanical baseline, not a convention signal.
5. **Research / learner read:** the $\Delta J$ heatmap ([`docs/viz/jaccard_residuals_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/jaccard_residuals_heatmap.html)) localizes where apparent lexical distance between Cologne dictionaries is most inflated by orthographic convention — the SKD row (vs WIL/YAT/SHS/VCP/LRV) and the AP90–MW72/AP–LRV cells. Those are dictionary pairs whose raw agreement is substantially understated until `hwnorm1c` normalization is applied.

## Caveats (unvalidated-instrument rule)

- **Convention axis owned by `csl-atlas`, coverage 30/41 dictionaries.** The primary residual comes from the committed `B_whamming` convention matrix and covers 435/820 pairs; the remaining 11 dictionaries are represented only on the tree/size/raw axes. No convention fingerprint is recomputed here.
- **Snapshot drift.** The committed `csl-atlas/data/sanhw1_jaccard.csv` predates the current `sanhw1.txt`: 64/820 pairs differ by more than 1e-4 (max 0.0641), driven by dictionary size changes (BEN +7,621; AP +213; ACC +9; SHS +3; four −1; IEG −7). Every headline correlation is repeated drift-clean (756 pairs, 385 convention pairs) and direction/significance are unchanged.
- **Committed Newick branch lengths were defective until the 26-12-2026 fix.** `sanhw1_cladogram.newick` wrote $d_{ij}/2$ at each merge and over-summed depths for internal branches (LAN–MW 2.7222 vs 0.8738); [`csl-atlas` PR #754](https://github.com/sanskrit-lexicon/csl-atlas/pull/754) re-emitted it with UPGMA height-difference lengths (topology byte-identical), so path sums now equal the cophenetic distances. The tree residuals here were and remain recomputed from the matrix by the script's deterministic UPGMA cophenetic, so every number above is independent of the Newick file.
- **Deterministic proxies, no human annotation.** $\Delta J$ is a mechanical Jaccard delta under the committed `normalize_key()`; the convention gap is a cross-dictionary fingerprint distance. No gold-standard annotation or human judgment backs the association, and no causal or rule-promotion claim is made. `hwnorm1c.py`, `hwnorm1c.txt` and shipping gates are untouched (two-gates, H825).
- **Multiple residual axes are descriptive.** The primary axis (`gap`) is the one named in the agenda hypothesis; tree/size/raw axes are sensitivity diagnostics. Permutation p-values are 10,000-shuffle estimates with floor 0.0001; the primary stays significant drift-clean.

## Reproduce

```bash
python3 sanhw1/jaccard_residuals.py sanhw1/sanhw1.txt \
    --atlas-dir ../csl-atlas/data --freeze-csv --heatmap --json
python3 sanhw1/jaccard_residuals.py --selftest
python3 -m pytest tests/test_jaccard_residuals.py -q
```

The script's default `--atlas-dir` is the sibling `../csl-atlas/data`; pass an explicit `--atlas-dir` when running from a worktree. The frozen CSV replay and the seeded permutation/bootstrap make every number deterministic.

_Dr. Mārcis Gasūns_
