_Created: 23-12-2026 · Last updated: 23-12-2026_
_Model: GLM-5.3-Flash (`zai-coding-plan/glm-5.3-flash`) — deterministic string operations only; no LLM judged any data row._

# HWN-H8 — Two-Tier Soft Lookup: 1,000-Query IR Benchmark (results)

Uplift item under `/acl-uplift` (agenda queue Rank 5, 23-12-2026 re-ranked queue). Design ancestor: the H8 hypothesis row in [`docs/HWNORM1_RESEARCH_AGENDA.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWNORM1_RESEARCH_AGENDA.md); the tier split is derived from the committed `stage_funnel.py` V1 measurement (stage-5 family = 12.61% collision harm, 93.6% of all `hwnorm1c` collisions). Fence honoured: ranking-only research benchmark — `sanhw1/hwnorm1c.py`, its invariant tests, and every shipping gate are read-only inputs (two-gates, H825).

## Design (one committed script, shared candidate universe)

`sanhw1/ir_benchmark.py` derives a frozen, deterministic extrinsic IR testbed and compares:

- **Binary collapse lookup:** candidates = the full `hwnorm1c` normkey group `G5(Q)`; ranked by (DCS-2021 `freqBand` desc, headword asc).
- **Two-tier soft lookup:** same candidate universe, same frequency signal; ranked by (tier-1 match desc [`tier1_key(hw) == tier1_key(Q)`], `freqBand` desc, headword asc) — where **`tier1_key` is the committed `normalize_key` cascade minus the stage-5 family** (`aM`/`aH`/`uH`/`iH` final-vowel stripping), i.e. stages 2–4 (homorganic nasal, post-r gemination/aspiration, `ttr`, `-ant`, candrata C) still collapse, the high-harm final stripping demotes a variant to tier 2.

The systems differ **only** in the tier-provenance signal that pure collapse discards — no surface-exactness shortcut is given to either side, so the measured delta is exactly the value of stage provenance.

**Query derivation (seed 20261223, frozen artifact [`data/hwn_h8/ir_benchmark_1000.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/data/hwn_h8/ir_benchmark_1000.csv)):**

| Stratum | n | Construction | What it probes |
|---|---:|---|---|
| A — citation-form queries | 600 | surface headwords from non-trivial collapse groups (`|G5| ≥ 2`), band-weighted | typed citation forms whose group holds higher-band variants (the `eva`/`evaM`/`evaH` family shape) |
| B — inflected typing queries | 300 | stage-5-REVERSED forms of a/u/i-final sources (`S → S+'H'`/`S+'M'`, the committed stripping rules' exact reverse) | learners typing inflected forms; gold falls back to the source lemma when the typed form is not a headword (345/1000) |
| C — post-r gemination typing | 100 | `rC → rCC` reversal (the `rxx` rule's reverse) | the designed near-no-op stratum: `rxx` is tier-1, so both keys unify |

**Gold contract** (the learner read of the hypothesis, operationalized): gold form = the typed query string **if it exists as a headword**, else the source lemma. Relevant entries = entries whose headword equals the gold form.

## Denominators (H800 rule)

| Quantity | Value |
|---|---:|
| `sanhw1.txt` entries | 470,843 |
| queries | 1,000 (600 A + 300 B + 100 C) |
| DCS-2021 lemma bands loaded | 83,239 |
| collapse groups with ≥2 members | 52,710 |
| groups split by tier-1 keys (ranking signal exists) | 52,707 |
| headwords ending `-H`/`-M` (stage-5-final citations) | 50,471 |
| frozen CSV replay determinism | verified (byte-identical metrics) |

## Results (MRR@5 / Recall@1 / Recall@5 / GroupRecall@5)

| Scope | n | binary MRR | two-tier MRR | ΔMRR | binary R@1 | two-tier R@1 | R@5 (both) | GroupRecall@5 (both) | top-5 rankings changed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Overall** | 1,000 | 0.8520 | **0.9548** | **+0.1028** | 0.7240 | 0.9110 | 1.0000 | 0.9997 | 241 |
| A citation-form | 600 | 0.8183 | 0.9439 | +0.1256 | 0.6583 | 0.8883 | 1.0000 | 0.9994 | 176 |
| B inflected typing | 300 | 0.8959 | 0.9733 | +0.0774 | 0.8067 | 0.9500 | 1.0000 | 1.0000 | 54 |
| C post-r gemination | 100 | 0.9225 | 0.9650 | +0.0425 | 0.8700 | 0.9300 | 1.0000 | 1.0000 | 11 |

**Miss decomposition (rank-1 misses):** binary misses the gold form at rank 1 on **276/1000** queries; two-tier on **89/1000**. The 89 residuals decompose into 13 queries where the typed form is absent AND the source lemma is not tier-1-boostable (the honest cost class — stage-1 preserving the typed `-H`/`-M` final means the source lemma loses its boost) and 76 cases of legitimate intra-tier competition (a sibling tier-1 variant with a higher frequency band outranks the gold — both are equally stage-2–4-exact, frequency breaks the tie).

## Verdict

1. **Hypothesis CONFIRMED on the deterministic proxy benchmark:** two-tier soft lookup improves MRR@5 by **+0.1028** (0.8520 → 0.9548) and Recall@1 by **+18.7 pp** (0.7240 → 0.9110), concentrated exactly where the hypothesis predicted — the stage-5-family strata (A: +0.1256, B: +0.0774; the family carrying 93.6% of all `hwnorm1c` collisions).
2. **Non-degradation axes are clean:** Recall@5 = 1.0000 for BOTH systems on every stratum and GroupRecall@5 is identical (0.9997 overall) — the stage-5 fallback still surfaces the full collapse group within top-5. The tier boost reorders; it does not hide variants.
3. **Stratum C confirms the mechanism boundary:** the near-no-op delta (+0.0425, 11 rankings) shows the tier signal is vacuous where stages 2–4 already unify — the value concentrates in stage-5-family groups, matching the V1 funnel's collision attribution.
4. **Deployment implication (design, not code):** the measured value of stage provenance is a ranking signal — surfacing tier-1 (stages 2–4) matches above stage-5-only matches within one collapse group costs nothing in group coverage and recovers most of the frequency-ranker's exact-form misses. Any runtime change stays boundary-routed to `csl-apidev` (agenda §7); nothing in `hwnorm1` ships.

## Caveats (unvalidated-instrument rule)

- **The baseline ranking convention is not the deployed ranking.** Cologne simple-search's real ranking is unknown to this repo; `freqBand` desc is a benchmark convention. The delta is defined relative to this convention; a deployed-ranking baseline would need the `csl-apidev` side.
- **Gold is a deterministic proxy, not human judgment.** The typed-form-if-exists-else-source contract operationalizes the learner read; a human-judged relevance pass (400-pair-style, κ-annotated) would upgrade the headline numbers. No human annotation is claimed here.
- **DCS-2021 `freqBand` is a corpus-frequency proxy** (Oliver Hellwig DCS ~2021 snapshot, CC BY; bandingRule: 5=very-common(1000+) … 1=hapax) — dictionary-domain query frequencies may differ.
- **Ranking-only design:** no entry set changes, no production gate touched; `hwnorm1c.py`/`hwnorm1c.txt` are read-only inputs.
- The frozen CSV + seed make every number recomputable: `python3 sanhw1/ir_benchmark.py sanhw1/sanhw1.txt --dcs …/dcs_lemma_summary.json --queries data/hwn_h8/ir_benchmark_1000.csv --json` (replay verified byte-identical; fresh derivation with `--json` alone re-derives the same sample from the seed).

_Dr. Mārcis Gasūns_
