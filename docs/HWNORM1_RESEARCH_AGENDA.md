_Created: 02-12-2026 · Last updated: 26-12-2026_
_Provenance: `/dh-memo hwnorm1` · Memo-only (no pipeline runs, no data mutations) · Model: Gemini 4 Hydrogen (Medium)_
_Status refresh 23-12-2026: roadmap reconciliation (GLM-5.3-Flash, zai-coding-plan) against `.ai_state.md`, [CHANGELOG.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/CHANGELOG.md) v0.1.1, and the Uprava GTD rollup — backlog Ranks 1–8 executed, live queue rebuilt; no data mutations. Re-refresh 26-12-2026 (same lane, DeepSeek V4.1 Flash, opencode-go): all residual agent `@DO` rows resolved — ZR53 (FRI non-SLP1 key class filed, triage note corrected/refuted; GTD ZR53 closed; [CORRECTIONS#463](https://github.com/sanskrit-lexicon/CORRECTIONS/pull/463)); ZR2G (csl-atlas cladogram branch-length fix via PR #754, diffed into cophenetic; hwnorm1 PR #54); GTD ZR2G resolved. Item #21 closed COMPLETED [#21](https://github.com/sanskrit-lexicon/hwnorm1/issues/21) (26-12-2026, csl-observatory Phase L0 per-dict assignments completed); Scope counts live-probed and pinned by [tests/test_doc_counts.py](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/tests/test_doc_counts.py); `hwnorm1c.py` and `norm_prototypes.py` unchanged (ruff-only since 23-12)._

# `hwnorm1` ACL/DH Research-Agenda Memo

> **Scope & Ground Truth.** This memo anchors the `hwnorm1` repository ([`sanskrit-lexicon/hwnorm1`](https://github.com/sanskrit-lexicon/hwnorm1)) to ACL Anthology and digital-humanities standards. All file counts and asset paths below were verified on disk (`sanhw1/sanhw1.txt`: 470,843 lines; `sanhw1/hwnorm1c.txt`: 407,034 lines; `normalization/hw1.txt`–`hw5.txt`: 470,842 → 397,657 lines; `proberrors/*violation.txt`; `conv2/rxstats.txt` & `rxxstats.txt`); counts live-probed 25-12-2026 and pinned against disk by [tests/test_doc_counts.py](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/tests/test_doc_counts.py). Nearest existing org-level hypothesis IDs are cited from [`Uprava/QUESTIONS_LOG.md`](https://github.com/gasyoun/Uprava/blob/main/QUESTIONS_LOG.md).

---

## 1. Executive Summary

1. **[P0 — Evaluation & Harm Gate]** Replace raw merge counts with a frozen 400-pair human-adjudicated gold set (Cohen's $\kappa$, $P/R/F_{0.5}$, harm rate) to separate true cross-dictionary spelling variants from false lemma collapses (`HWN-H1`, `HWN-H2`). **Status 23-12-2026:** sample frozen 02-12-2026 ([`docs/gold_400_sample.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/gold_400_sample.csv), [`docs/GOLD_400_PROTOCOL.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/GOLD_400_PROTOCOL.md)); the 400-pair human annotation (κ, P/R/F0.5) is the open gate.
2. **[P0 — Orthographic Stratigraphy]** Mine the committed-but-unsurfaced `normalization/hw1.txt`–`hw5.txt` funnel and `conv2/rxxstats.txt` by dictionary publication year (`dictyear`) to test whether post-`r` consonant gemination and *anusvāra* conventions track 19th-century European vs. Indian print houses (`HWN-H3`, `V1`, `V2`). **Status 23-12-2026:** measured 02-12-2026 — gemination ≤1900 **10.42%** vs >1900 **0.37%**, Indian 14.94% vs European 5.93% ([`sanhw1/diachronic_rxx.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/diachronic_rxx.py), [`V2`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/convention_timeline.html)); V1/V3 built same day.
3. **[P1 — Morphologically Scoped Rules]** Condition Issue #7 (`ar$ -> f`), Issue #10 (`yaro dve`), and Issue #12 (`am$ -> a`) on stem-class/morpheme-boundary filters and Brill–Moore noisy-channel weights rather than unconditioned regexes that currently incur 12.5%–96.1% harm rates (`HWN-H4`, `HWN-H5`). **Status 23-12-2026:** conditioned rules measured 02/03-12-2026 (`ar$ -> f` F0.5 `0.7231`); **promotion into `sanhw1/hwnorm1c.py` is gated on the MG human spot-check** of `same_dict_collision_sample` (#10/#12) and the indeclinable exclusions (#7) — the repo's standing Next Step.
4. **[P1 — Non-Cologne & Cross-Repo Reuse]** Join `hwnorm1c.txt` (key: SLP1 `normkey`) with `csl-atlas` phylogeny/DCS layers and `kosha` cross-dictionary concordances to quantify how much of the 63,804-entry collapse gap is genuine orthographic variation vs. unattested ghost stems (`HWN-H6`, `HWN-H7`). **Status 23-12-2026:** `HWN-H7` measured 03-12-2026 (2.93% vs 16.27% control); `HWN-H9` measured 15-12-2026 — **not supported** on this sample (0/200 homographs, [`docs/HWN_H9_HOMOGRAPH_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H9_HOMOGRAPH_RESULTS.md)); `HWN-H10` measured 13-12-2026 — **naive support-ranked promotion refuted** (harm `0.6748`, [`docs/HWN_H10_LEARNED_REWRITES_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md)); `HWN-H6` measured 24-12-2026 — convention residual $\rho(\Delta J, \text{gap}) = +0.4721$ (p = 0.0001, n = 435), supported on the `csl-atlas` convention axis, phylogenetic tree residual null ([`docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md)).
5. **[P2 — Corpus-Grounded Fuzzy Lookup]** Pair `hwnorm1c.py` with Oflazer error-tolerant finite-state traversal and Bender & Friedman data statements so `csl-apidev` simple-search exposes graded confidence rather than binary key equality. **Status 23-12-2026:** deferred unchanged, pending the P0/P1 precision gate; key-grammar side shipped — `docs/DATA_STATEMENT.md` gains the non-SLP1 pass-through ruling (H9339, executed + archived; merged as [PR #48](https://github.com/sanskrit-lexicon/hwnorm1/pull/48)) and [`sanhw1/hwnorm1c.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.py) is invariant-guarded (H9338, v0.1.1). `HWN-H8` two-tier ranking value **measured** 23-12-2026 (+0.1028 MRR@5, non-degrading group coverage, [`docs/HWN_H8_IR_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H8_IR_RESULTS.md)) — the ranking-signal case for graded lookup is now on the table for `csl-apidev`.

---

## 2. New Testable Hypotheses

Nearest existing org-level hypotheses in [`Uprava/QUESTIONS_LOG.md`](https://github.com/gasyoun/Uprava/blob/main/QUESTIONS_LOG.md):
- `T2607-02` (*SLP1 alphabet/normalization can be unified across repos via `sanskrit-util`*, confirmed on 432,988/432,989 headwords).
- `Q2607-166` (*How do different Sanskrit dictionaries mark compound words with the circle diacritic*).
- `T2606-01` (*DCS `<L>` lemma-ids drifted 2014→2026; join only recoverable via stable headword key*).
- `T2607-01` (*Body/reverse headword-mining would materially improve broad-headword coverage*, refuted at 38.6% precision).

Every hypothesis below is genuinely new relative to those IDs.

### `HWN-H1` — Same-dictionary collision rate is a high-precision proxy for over-normalization harm
- **Claim:** Across candidate normalization rules (`norm_prototypes.py`), merge groups where a single dictionary attests $\ge 2$ distinct base normkeys (`same_dict_collision_groups`) predict human-judged false merges with precision $\ge 0.85$.
- **Committed dataset(s) & join key:** [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt) and [`sanhw1/hwnorm1c.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.txt); join key = SLP1 `normkey`.
- **Method:** Draw a frozen stratified sample of 400 new merge pairs (200 same-dict-collision, 200 cross-dict-only across Issues #7, #10, #12); two annotators independently label `true_variant` vs `false_merge`; report Cohen's $\kappa$ (target $\ge 0.80$), $P$, $R$, $F_1$, and $F_{0.5}$.
- **Expected output:** Confusion matrix + calibrated threshold for promoting rules from `norm_prototypes.py` to `hwnorm1c.py`.
- **Research read:** Establishes a zero-annotation silver-standard harm gate for rule-based historical dictionary normalization, comparable to GEC harm-rate evaluation.
- **Learner read:** Prevents students searching a Sanskrit word (e.g., `evam` vs `eva`, `antar` vs `antf`) from receiving unrelated dictionary entries under the same lookup key.
- **Nearest existing ID + delta:** `T2607-02` verified *syntactic* SLP1 parity (`sanskrit-util` vs `normalize_lemma`); `HWN-H1` tests *semantic* lemma-identity preservation under candidate normalization rules.
- **Data-readiness:** Ready for sampling (`sanhw1.txt` committed; requires 400-row human annotation).

### `HWN-H2` — Staged `hw1`→`hw5` reduction exhibits non-monotonic precision loss at Stage 5 (`[aA][mH]$ -> [aA]$`)
- **Claim:** Stage 5 (`hw4minushw5.txt`, 33,591 entries) accounts for $>75\%$ of all false-merge collisions introduced across the five-stage `hwnorm1.py` pipeline, whereas Stages 2–3 (`hw1minushw2.txt`, `hw2minushw3.txt`) remain $>95\%$ precision.
- **Committed dataset(s) & join key:** [`normalization/hw1minushw2.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw1minushw2.txt), [`normalization/hw2minushw3.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw2minushw3.txt), [`normalization/hw3minushw4.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw3minushw4.txt), [`normalization/hw4minushw5.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw4minushw5.txt), [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt); join key = SLP1 headword.
- **Method:** Compute per-stage same-dict collision rate + stratified 100-row-per-stage human audit (400 rows total, Cohen's $\kappa$, $P/R/F_{0.5}$).
- **Expected output:** Per-stage precision/harm curve across Stages 2–5.
- **Research read:** Quantifies the precision–compression trade-off in cascaded rule-based normalization (Bollmann 2019).
- **Learner read:** Explains to learners why `rAmaH` and `rAma` safely unify, whereas stripping `-am` conflates neuter nominatives with distinct indeclinables (`param`/`para`, `evam`/`eva`).
- **Nearest existing ID + delta:** `T2607-01` measured precision of *headword mining* (38.6%); `HWN-H2` measures per-stage precision of *headword collapse* inside the committed `hw1`–`hw5` funnel.
- **Data-readiness:** Ready (all diff files committed in `normalization/`).

### `HWN-H3` — Post-`r` consonant gemination (`rCC -> rC`) exhibits a pre/post-1900 regime shift and Indian vs. European tradition split
- **Claim:** Post-`r` gemination rate (`rCC / (rCC + rC)`) drops sharply after 1900 (measured: **10.42%** for $\le 1900$ vs **0.37%** for $> 1900$; linear Pearson $r = -0.2928$) and is higher in Indian-tradition lexica (**14.94%**) than European editions (**5.93%**).
- **Committed dataset(s) & join key:** [`sanhw1/diachronic_rxx.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/diachronic_rxx.py), [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt), and [`docs/viz/convention_timeline.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/convention_timeline.html); join key = dictionary siglum.
- **Method:** Regime-split comparison ($\le 1900$ vs $> 1900$, European vs Indian) + $\chi^2$ / Mann–Whitney test across all 25 dated dictionaries.
- **Expected output:** Timeline scatter ([`V2`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/convention_timeline.html)) and regime-shift summary.
- **Research read:** Turns orthographic normalization logs into quantitative book-history / print-convention evidence for Sanskrit lexicography.
- **Learner read:** Teaches students why older dictionaries write *karmma* / *arddha* while post-1900 editions write *karma* / *ardha*, removing confusion when reading classical apparatus.
- **Nearest existing ID + delta:** `Q2607-166` examines *compound-circle* conventions across dictionaries; `HWN-H3` tests *orthographic gemination* conventions diachronically.
- **Data-readiness:** Measured in [`sanhw1/diachronic_rxx.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/diachronic_rxx.py).

### `HWN-H4` — Morphological/stem filtering (`-(t|k|h|d)ar` minus indeclinables) reduces Issue #7 (`ar$ -> f`) harm rate while retaining `-kṛ` compounds
- **Claim:** Filtering `OPT_6_1_DICTS` `-ar` candidates to `-(t|k|h|d)ar` agentive/kinship stems while excluding indeclinables (`antar`, `punar`, `prAtar`, `svar`, `ahar`) reduces `ar$ -> f` unattested harm rate (`0.1252 -> 0.1181`) and preserves `-kṛ` compounds (`aMSIkar -> aMSIkf`), outperforming a `-tar`-only filter (`recall 0.4203` vs `0.3372`, $F_{0.5}$ `0.7231` vs `0.6696`).
- **Committed dataset(s) & join key:** [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt), [`sanhw1/norm_prototypes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/norm_prototypes.py); join key = SLP1 headword.
- **Method:** Extend indeclinable/non-`-f` stoplist (`-bhar`, `-sar`, etc.) + frozen 218-item audit (Cohen's $\kappa$, $P/R/F_{0.5}$).
- **Expected output:** Before/after precision, harm rate, and $F_{0.5}$ table for conditioned vs unconditioned `ar$ -> f`.
- **Research read:** Demonstrates that Pāṇinian morphological constraints outperform blind string-rewrite rules in Sanskrit historical normalization.
- **Learner read:** Unifies *kartar* and *-kar* compounds with *-kṛ* in search without falsely turning *antar* ("between") into a non-existent *antṛ*.
- **Nearest existing ID + delta:** `T2607-02` covers SLP1 character-level normalization; `HWN-H4` introduces *morphological-class-conditioned* stem normalization.
- **Data-readiness:** Baseline measured in [`sanhw1/norm_prototypes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/norm_prototypes.py).

### `HWN-H5` — Sandhi/compound-boundary segmentation (`yaro dve`) is required beyond nasal/stop guards to cut Issue #10 collisions below 10%
- **Claim:** Guarding nasals and `d/D/j/J` alone only reduces Issue #10 same-dict collisions from `70` to `46` (`harm_rate 0.3763 -> 0.3594`); separating true orthographic doublets (`sattva`/`satva`) from compound-boundary geminates (`tt`, `cc`, `kk`) requires sandhi/compound segmentation.
- **Committed dataset(s) & join key:** [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt), [`sanhw1/norm_prototypes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/norm_prototypes.py); join key = SLP1 `normkey`.
- **Method:** Audit all 186 Issue #10 merge groups (70 colliding + 116 cross-dict-only) with two annotators ($\kappa$, $P/R/F_{0.5}$) and test sandhi-boundary segmentation.
- **Expected output:** Error breakdown of the 46 remaining colliding groups (sandhi boundary vs lexical contrast vs true variant).
- **Research read:** Isolates the exact failure mode of Pāṇini 8.4.47 (*anaci ca*) when applied naively without sandhi/morpheme segmentation.
- **Learner read:** Clarifies the difference between optional orthographic doubling (*tattva*/*tatva*) and meaningful sandhi doubling (*akarmasannyāsin* from *sam-nyāsin*).
- **Nearest existing ID + delta:** `T2607-02` unified character-level SLP1 normalization; `HWN-H5` tests *phonotactic-vs-morphemic* geminate disambiguation.
- **Data-readiness:** Ready (all 186 merge groups are small enough for exhaustive audit).

### `HWN-H6` — Cross-dictionary variant density (`n_variants / n_headwords`) predicts `csl-atlas` phylogenetic distance residuals
- **Claim:** Dictionary pairs that share fewer normalized variants in `hwnorm1c.txt` than expected from their raw `sanhw1.txt` Jaccard overlap (`csl-atlas/data/sanhw1_jaccard.csv`) exhibit systematic convention divergence (e.g., *anusvāra* vs homorganic nasal, `-at` vs `-ant`).
- **Committed dataset(s) & join key:** [`sanhw1/hwnorm1c.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.txt) + [`csl-atlas/data/sanhw1_jaccard.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/sanhw1_jaccard.csv) & [`sanhw1_distance_matrix.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/sanhw1_distance_matrix.csv); join key = dictionary siglum $\times$ SLP1 `normkey`.
- **Method:** Compute pre- vs post-`hwnorm1c` pairwise Jaccard gain ($\Delta J_{ij}$) across all dictionary pairs; correlate with `sanhw1_distance_matrix.csv` residuals (Spearman $\rho$).
- **Expected output:** Heatmap of $\Delta J_{ij}$ showing which dictionary pairs benefit most from `hwnorm1` normalization.
- **Research read:** Quantifies how much apparent "lexical divergence" between Sanskrit dictionaries is purely orthographic convention noise.
- **Learner read:** Shows learners which dictionaries agree closely in vocabulary once spelling conventions are normalized.
- **Nearest existing ID + delta:** `T2606-01` diagnosed cross-repo lemma-id drift; `HWN-H6` measures *cross-dictionary orthographic vs lexical distance* using `csl-atlas` matrices.
- **Data-readiness:** **Measured (24-12-2026): SUPPORTED on the pre-registered convention residual** — $\rho(\Delta J, \text{convention gap}) = +0.4721$ (n = 435, 10,000-permutation p = 0.0001, bootstrap 95% CI [+0.3970, +0.5406]; drift-clean +0.4791, n = 385), with the independent convention component partial $\rho(\Delta J, \text{convention\_similarity} \mid J_{\mathrm{raw}}) = -0.3654$ and partial $\rho(\Delta J, \text{gap} \mid J_{\mathrm{raw}}) = +0.3561$ (the raw composite's +0.4721 is also carried by raw overlap, $\rho(\Delta J, J_{\mathrm{raw}}) = +0.4873$). UPGMA tree residual is null (−0.0603, p = 0.0865; drift-clean −0.0047); size-null −0.4920 and raw distance −0.6347 reflect overlap geometry. Top pairs SKD–WIL $\Delta J$ +0.3974, SKD–YAT +0.3795, SHS–SKD +0.3781 (stage-5 citation-final `-H`/`-M`). Frozen 820-pair table [`data/hwn_h6/jaccard_residuals_pairs.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/data/hwn_h6/jaccard_residuals_pairs.csv), 41×41 heatmap [`docs/viz/jaccard_residuals_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/jaccard_residuals_heatmap.html), script [`sanhw1/jaccard_residuals.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/jaccard_residuals.py); results + caveats in [`docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md); no rule promoted.

### `HWN-H7` — Corpus-unattested `examine4.txt` headwords (2,456 items) are 5.5× less attested in DCS-2021 than length-matched `hw4.txt` controls
- **Claim:** Headwords in [`normalization/examine4.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/examine4.txt) have a **2.93%** (`72/2,456`) DCS-2021 attestation rate vs **16.27%** (`399/2,453`) in length-matched `hw4.txt` controls, while edit-distance-1 neighbor density in `hwnorm1c.txt` is comparable (`48.09%` vs `46.43%`).
- **Committed dataset(s) & join key:** [`normalization/examine4.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/examine4.txt), [`sanhw1/hwnorm1c.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.txt), and [`csl-atlas/data/dcs/dcs_lemma_summary.json`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/dcs/dcs_lemma_summary.json); join key = SLP1 lemma.
- **Method:** Automated DCS + edit-1 audit ([`sanhw1/examine4_dcs_audit.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/examine4_dcs_audit.py)) plus 200-row human audit ($\kappa$, $P/R/F_1$) to separate digitization typos from rare/hapax Sanskrit stems.
- **Expected output:** Proportion of `examine4.txt` attributable to digitization typos vs rare/hapax Sanskrit stems.
- **Research read:** Connects `hwnorm1`'s orphaned `examine4.txt` heuristic to corpus-grounded OCR post-correction (Oflazer 1995).
- **Learner read:** Flags suspicious single-letter-off headwords so learners do not memorize digitization artifacts as real Sanskrit words.
- **Nearest existing ID + delta:** `T2606-05` separated OBS-T error location vs edit-type; `HWN-H7` tests whether `hwnorm1`'s structural anomaly list (`examine4.txt`) predicts real OCR/corpus errors.
- **Data-readiness:** Measured in [`sanhw1/examine4_dcs_audit.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/examine4_dcs_audit.py); 200-row human error-type audit pending.

### `HWN-H8` — Two-tier soft lookup (Stages 2–4 exact, Stage 5 fallback) improves MRR over binary `hwnorm1c` collapse
- **Claim:** Separating low-harm `Stages 2–4` (`<3%` collision harm) as Tier 1 exact lookup from `Stage 5` (`12.61%` collision harm, 93.6% of all `hwnorm1c` collisions) as Tier 2 ranked fallback improves extrinsic retrieval MRR@5 on inflected queries without degrading exact-lemma precision.
- **Committed dataset(s) & join key:** [`sanhw1/stage_funnel.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/stage_funnel.py), [`sanhw1/hwnorm1c.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.py), [`csl-atlas/data/dcs/dcs_lemma_summary.json`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/dcs/dcs_lemma_summary.json); join key = SLP1 `normkey`.
- **Method:** Build an extrinsic IR testbed of 1,000 inflected/orthographic query pairs and compare binary `hwnorm1c` vs two-tier ranked retrieval (Recall@1, Recall@5, MRR).
- **Expected output:** Extrinsic IR table complementing intrinsic key-level $F_{0.5}$ / harm metrics.
- **Research read:** Bridges intrinsic historical-normalization metrics with downstream lexicographical search utility.
- **Learner read:** Ensures exact headword searches rank exact matches first while still surfacing `-aH`/`-aM` citation variants below.
- **Nearest existing ID + delta:** `T2607-01` evaluated precision of *mining* headwords; `HWN-H8` evaluates extrinsic *retrieval ranking* of normalized headwords.
- **Data-readiness:** **Measured (23-12-2026): CONFIRMED on the deterministic proxy benchmark** — two-tier soft lookup (stages 2–4 exact, stage-5 fallback) improves MRR@5 `0.8520 → 0.9548` (ΔMRR `+0.1028`) and Recall@1 `0.7240 → 0.9110` over binary collapse ranking, with **zero degradation** in Recall@5 (both 1.0000) and GroupRecall@5 (both 0.9997); delta concentrates in the stage-5-family strata as predicted; frozen 1,000-query seed-derived artifact ([`data/hwn_h8/ir_benchmark_1000.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/data/hwn_h8/ir_benchmark_1000.csv)), replay-verified; results + caveats in [`docs/HWN_H8_IR_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H8_IR_RESULTS.md); ranking-only — runtime changes boundary-routed to `csl-apidev`.

### `HWN-H9` — Semantic homograph collisions account for a measurable share of cross-dictionary-only merges
- **Claim:** Joining `cross_dict_only` merge groups from `norm_prototypes.py` against `kosha` / `csl-atlas/data/mw_vs_pw/` gloss-similarity scores reveals accidental cross-dictionary homograph collapses missed by the `same_dict_collision` proxy.
- **Committed dataset(s) & join key:** [`docs/gold_400_sample.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/gold_400_sample.csv), `kosha` concordances; join key = dictionary siglum $\times$ SLP1 `normkey`.
- **Method:** Compute gloss-overlap / ISCLS-2024 alignment score (Patel & Kulkarni 2024) on the 200 `cross_dict_only` rows of `gold_400_sample.csv`, paired with blind cross-family LLM pre-screening (honest `model×human` channel labels).
- **Expected output:** Homograph collision rate among `cross_dict_only` merges — measured: [`docs/HWN_H9_HOMOGRAPH_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H9_HOMOGRAPH_RESULTS.md) (H9027).
- **Research read:** Closes the blind spot of surface-only collision proxies by incorporating lexical semantics. **Measured (15-12-2026):** blind LLM pre-screen found **0/200** confident homographs (upper-95 ≤ 1.5%, 3 UNCERTAIN) across the three sampled strata — the hypothesis is **not supported** on this sample; the deterministic entry-body-overlap witness flags 77/200 but all are a cross-metalanguage artifact (canary: `pretar` „Wohltäter, Liebhaber" ≈ `pretf` "one who loves or cherishes" — same pretṛ, disjoint gloss languages).
- **Learner read:** Prevents unrelated homographs from different dictionaries from being silently merged under one search key — on these strata the merge is semantically safe; the residual risk sits in the 1.5% uncertain nasal-cluster forms.
- **Nearest existing ID + delta:** `HWN-H1` tests *same-dictionary* collision as a harm proxy; `HWN-H9` tests *cross-dictionary semantic* divergence.
- **Data-readiness:** Measured (H9027, 15-12-2026): shipped as the csl-orig `v02` gloss-join (kosha.db 0 bytes locally); channel D limited to same-metalanguage pairs until an ISCLS-2024-style aligner lands; `model×human` matrix open — the human leg is MG-only.

### `HWN-H10` — Learned generic rewrites from committed collapse pairs recover the cascade op inventory, but naive support-ranked promotion is harm-dominated
- **Claim:** Brill–Moore-style context-bounded rewrites mined from `hwnorm1c.txt` collapse groups (63,809 aligned pairs → 239 distinct ops) recover the committed cascade's own op classes from data alone, while the naive top-25-by-support ruleset applied as promotion candidates on top of `normalize_key` incurs same-dict collision harm far above the 0.05 gate (measured: 0.6748, silver precision 0.3252 at 409 new merges).
- **Committed dataset(s) & join key:** [`sanhw1/hwnorm1c.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.txt), [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt), [`sanhw1/learned_rewrites.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/learned_rewrites.py); join key = SLP1 `normkey`.
- **Method:** group-per-line alignment to the normkey (unit-edit backtrace), generalize each edit to `(left, x, right, y)` with ±1 context and boundary anchors, rank by support (# distinct groups), first-match cascade, score with the same silver harness as the hand rules (`norm_prototypes.evaluate_key_rule`); conditioning on `OPT_6_*` dictionary sets is the measured next step.
- **Expected output:** learned-vs-hand comparison on one axis (new merges / silver precision / harm), persisted in [`docs/HWN_H10_LEARNED_REWRITES_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md); re-measured table after dictionary-set conditioning.
- **Research read:** Tests whether a noisy-channel rewrite inventory can be *learned* from committed normalization output rather than hand-crafted — and demonstrates empirically that support alone does not predict precision (hand rule #7's dictionary-set conditioning remains unmatched on the same axis).
- **Learner read:** Shows learners which spelling alternations the dictionaries themselves treat as variants (visarga/anusvāra, *karmma/karma*, *avant/avat*), ranked by how often they occur — while making visible that frequency ≠ safety.
- **Nearest existing ID + delta:** `HWN-H4`/`HWN-H5` evaluate *hand-crafted* candidate rules; `HWN-H10` learns the candidate inventory from committed pairs (ancestor: Brill & Moore 2000, P00-1037). Fence: mines committed collapse pairs, not unattested headwords (`T2607-01` refuted at 38.6%).
- **Data-readiness:** Measured (naive variant refuted at harm 0.6748; **dictionary-set-conditioned re-score also refuted 23-12-2026 — conditioned harm 0.6748–0.6803 at every ruleset size, because support-derived dict gates are circular: the committed pipeline collapsed those pairs corpus-wide (38–42/42 dict codes per top op), so the gate encodes no out-of-band evidence ([results](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md)); remaining levers are out-of-band filters (HWN-H4-style stem-class conditioning); 400-pair human annotation gate unchanged).**

---

## 3. Visualisation Proposals

`hwnorm1` currently has only static HTML tables generated by [`link.php`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/link.php) for `proberrors/`. Proposals below use static self-contained HTML/SVG or Chart.js/Observable-style JSON-backed views matching sibling CDSL static reports.

### `V1` — Staged Reduction Funnel & Harm Waterfall (`hw1` → `hw5`)
- **Path:** New [`docs/viz/normalization_funnel.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/normalization_funnel.html) (or Markdown + SVG in `docs/`).
- **Dataset + loader:** [`normalization/hw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw1.txt)–[`hw5.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/normalization/hw5.txt) + diff files (`hw1minushw2.txt`–`hw4minushw5.txt`).
- **Chart type:** Horizontal Sankey / stacked waterfall bar chart (total keys vs safe collapses vs same-dict collisions per stage).
- **Mockup:**
  ```
  hw1 (434,830) ──[-88,611 anusvara]──> hw2 (424,502) [harm: low]
  hw2 (424,502) ──[-5,886 post-r dup]─> hw3 (420,585) [harm: low]
  hw3 (420,585) ──[-2,675 -ant/-at]───> hw4 (418,301) [harm: med]
  hw4 (418,301) ──[-33,591 -m/-H]─────> hw5 (389,841) [harm: high]
  ```
- **Research read:** Visualizes where compression occurs vs where lemma-collapsing harm concentrates across the 5-stage cascade.
- **Learner read:** Shows beginners at a glance which spelling differences are harmlessly normalized (anusvāra, *visarga*) and which change word identity.
- **Effort:** S.

### `V2` — Diachronic Orthographic Convention Timeline (`dictyear` × Convention Violation Rate)
- **Path:** New [`docs/viz/convention_timeline.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/convention_timeline.html).
- **Dataset + loader:** [`conv2/rxstats.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/conv2/rxstats.txt), [`conv2/rxxstats.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/conv2/rxxstats.txt), [`proberrors/11violation.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/proberrors/11violation.txt)–[`62violation.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/proberrors/62violation.txt), joined with `dictyear` from [`sanhw1/sanhw1.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.py).
- **Chart type:** Multi-series scatter/timeline (x = `dictyear` 1819–2014, y = convention rate %, point size = headword count).
- **Mockup:**
  ```
  rCC % |  * WIL(1832)   * BOP(1847)
        |        * PWG(1855)      * MW(1899)
        |                            * AP(1957)   * SKD
        +------------------------------------------------> dictyear
         1820      1860       1900       1940      2000
  ```
- **Research read:** Tests `HWN-H3` visually, exposing editorial shifts in Sanskrit print orthography over two centuries.
- **Learner read:** Helps students pick dictionaries whose spelling matches modern textbooks vs. 19th-century editions.
- **Effort:** M.

### `V3` — Prototype Rule Precision–Harm Pareto Frontier (`norm_prototypes.py`)
- **Path:** New [`docs/viz/prototype_pareto.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/prototype_pareto.html).
- **Dataset + loader:** JSON output of `python3 sanhw1/norm_prototypes.py sanhw1/sanhw1.txt --json`.
- **Chart type:** Scatter / Pareto quadrant plot (x = harm rate, y = silver precision / $F_{0.5}$, bubble area = `new_merges_count`), with the promotion gate threshold line (`harm <= 0.05`).
- **Mockup:**
  ```
  Precision |  [ar$->f: 0.875]  |
            |                   |  [yaro dve: 0.624]  [am$->a: 0.639]
            |                   |                     [A$->f: 0.039]
            +-------------------+-------------------------------------> Harm
                               0.05 (gate)            0.38           0.96
  ```
- **Research read:** Replaces ad-hoc merge counts with a standard precision–harm decision surface for rule promotion.
- **Learner read:** Explains why certain search normalizations are enabled in Cologne simple-search while riskier ones are withheld.
- **Effort:** S.

### `V4` — Upgrade `proberrors/` Violation Browser (`link.php` → Filterable Convention Explorer)
- **Path:** Upgrade [`link.php`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/link.php) output templates under [`proberrors/`](https://github.com/sanskrit-lexicon/hwnorm1/tree/main/proberrors).
- **Dataset + loader:** [`proberrors/*violation.txt`](https://github.com/sanskrit-lexicon/hwnorm1/tree/main/proberrors) + `sanhw1/sanhw1.txt`.
- **Chart type:** Interactive filterable table + per-dictionary bar summary (replacing raw static `<a>` lists).
- **Mockup:**
  ```
  [Filter: Dict=MW v] [Convention=21violation (rCC) v] [Search: ____]
  Dict | Headword | Normalized | Other Dicts | Status
  MW   | karmma   | karma      | PW, AP, ... | [collapsed]
  ```
- **Research read:** Surfacing `proberrors/` with dictionary facets turns an orphaned QA dump into a browsable orthographic-variation corpus.
- **Learner read:** Lets learners look up any non-standard spelling and immediately see its canonical form and which dictionaries use it.
- **Effort:** M.

### `V5` — Cross-Dictionary Pairwise Collapse Heatmap (`hwnorm1c.txt` × `csl-atlas` Jaccard)
- **Path:** New [`docs/viz/collapse_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/collapse_heatmap.html).
- **Dataset + loader:** [`sanhw1/hwnorm1c.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.txt) + [`csl-atlas/data/sanhw1_jaccard.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/sanhw1_jaccard.csv).
- **Chart type:** Triangular 30×30 dictionary heatmap of $\Delta J_{ij}$ (post-`hwnorm1c` Jaccard minus raw `sanhw1` Jaccard).
- **Mockup:**
  ```
       MW   PW   PWG  AP   SKD
  MW   -   +2%  +3%  +4%  +5%
  PW       -    +1%  +3%  +4%
  ```
- **Research read:** Directly visualizes `HWN-H6`, separating true vocabulary overlap from orthographic convention drift.
- **Learner read:** Shows which pairs of dictionaries become mutually searchable once normalization is applied.
- **Effort:** M.

---

## 4. ACL-Anthology Method Crosswalk

All citations below are live-verified against `aclanthology.org`:

| ACL / NLP Method | Linked ACL Paper | Committed Dataset in `hwnorm1` | Enables | Nearest Thing `hwnorm1` Already Does (Gap Delta) | Readiness |
|---|---|---|---|---|---|
| Rule-based vs neural historical text normalization benchmark | Bollmann (2019), *A Large-Scale Comparison of Historical Text Normalization Systems*, NAACL 2019 ([N19-1389](https://aclanthology.org/N19-1389/)) | `sanhw1/sanhw1.txt`, `sanhw1/hwnorm1c.txt`, `normalization/hw1`–`hw5` | `HWN-H2`, `V1`, `V3` | `hwnorm1c.py` + `norm_prototypes.py` run rule cascades, but had no word-accuracy / over-normalization benchmark framing | **Applies now** |
| Precision-weighted $F_{0.5}$ & harm-rate evaluation | Ng et al. (2014), *The CoNLL-2014 Shared Task on Grammatical Error Correction*, CoNLL 2014 ([W14-1701](https://aclanthology.org/W14-1701/)) | `sanhw1/sanhw1.txt`, `sanhw1/norm_prototypes.py` | `HWN-H1`, `HWN-H4`, `HWN-H5` | `norm_prototypes.py` now computes $F_{0.5}$ and `harm_rate` via silver proxies; still lacks a frozen 400-pair human gold set ($\kappa$) | **Applies now** (gold sample needs annotation) |
| Cross-lexica word-sense & lemma alignment | Patel & Kulkarni (2024), *Word Sense Alignment of Sanskrit Lexica*, ISCLS 2024 ([2024.iscls-1.1](https://aclanthology.org/2024.iscls-1.1/)) | `sanhw1/hwnorm1c.txt` + `kosha` / `csl-atlas` | `HWN-H6` | `hwnorm1c.txt` collapses surface keys without sense-level disambiguation; needs `kosha` join to distinguish homograph collisions | **Needs cross-repo join** |
| Error-tolerant finite-state recognition (edit-distance $\le k$ lookup) | Oflazer (1995), *Error-tolerant Finite State Recognition*, IWPT 1995 ([1995.iwpt-1.24](https://aclanthology.org/1995.iwpt-1.24/)) | `normalization/examine4.txt`, `sanhw1/hwnorm1c.txt` | `HWN-H7` | `hwnorm1c.py` only performs exact `normkey` equality; `examine4.txt` flags `word[:-1]` anomalies without edit-distance ranking | **Needs net-new derivation** |
| Noisy-channel character-edit error model | Brill & Moore (2000), *An Improved Error Model for Noisy Channel Spelling Correction*, ACL 2000 ([P00-1037](https://aclanthology.org/P00-1037/)) | `sanhw1/hwnorm1c.txt` multi-dict variant pairs | `HWN-H4`, `HWN-H5`, `HWN-H10` | `hwnorm1c.py` uses unweighted regex rules; `hwnorm1c.txt` already contains 63,804 aligned variant pairs from which edit-string weights could be learned | **Measured** — `HWN-H10`: learned inventory re-derives the cascade op classes; naive top-25-by-support refuted at harm 0.6748; support-dictionary-conditioned re-score **also refuted** (harm 0.6748–0.6803, gate circular — derived from the same collapse pairs it scores); out-of-band (stem-class) conditioning is the remaining lever ([results](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md)) |
| Data Statements for NLP datasets | Bender & Friedman (2018), *Data Statements for Natural Language Processing*, TACL 6 ([Q18-1041](https://aclanthology.org/Q18-1041/)) | `sanhw1/sanhw1.txt`, `sanhw1/hwnorm1c.txt`, `README.md` | Section 5 Data Statement | `README.md` and `normalization/readme.md` document rules informally; no formal curation rationale, dialect/era scope, or known-bias statement | **Applies now** |

**What to adopt first and why:** Adopt **CoNLL-2014 $F_{0.5}$ + harm-rate over a frozen 400-pair gold set** (`HWN-H1`) and **Bender & Friedman Data Statements** first. Both apply directly to committed data (`sanhw1.txt`, `hwnorm1c.txt`) with zero new ETL, immediately calibrate the silver-standard collision proxy in `norm_prototypes.py`, and unblock safe promotion of conditioned rules (`HWN-H4`, `HWN-H5`).

---

## 5. New Sections Mining Additional Layers

1. **Staged Reduction & Anomaly Layer (`normalization/hw1`–`hw5`, `examine4.txt`)**
   - *Surfaces:* Exact per-stage token attrition (434,830 $\rightarrow$ 389,841) and 2,456 unattested truncation candidates (`examine4.txt`).
   - *Reuse asset & join key:* `hwnorm1` internal + `csl-atlas/data/dcs/` (non-Cologne DCS corpus); join key = SLP1 lemma.
   - *Chain:* `Claim` (`HWN-H2`, `HWN-H7`) $\rightarrow$ `Evidence` (per-stage collision rates & DCS attestation) $\rightarrow$ `Source` (`normalization/hw*minushw*.txt`, `examine4.txt`).
   - *ETL & boundary:* `hwnorm1` owns stage-diff metrics; `csl-atlas` / `VisualDCS` owns DCS attestation export.
   - *Research read:* Turns legacy `hw1`–`hw5` intermediate files into a benchmark for rule-cascade ablation.
   - *Learner read:* Shows which headwords in dictionaries are likely OCR/print artifacts vs genuine rare words.

2. **Per-Convention Violation & Gemination Layer (`proberrors/*violation.txt`, `conv2/rxstats.txt`, `rxxstats.txt`)**
   - *Surfaces:* 13,055 `21violation` records, 11,776 `rxx` records, and per-dictionary frequency tables (`rxstats.txt`, `rxxstats.txt`).
   - *Reuse asset & join key:* `sanhw1/sanhw1.py` (`dictyear`); join key = dictionary siglum.
   - *Chain:* `Claim` (`HWN-H3`) $\rightarrow$ `Evidence` ($\chi^2$ / logistic regression of `rCC/(rC+rCC)` vs `dictyear`) $\rightarrow$ `Source` (`conv2/rxstats.txt`, `conv2/rxxstats.txt`).
   - *ETL & boundary:* Self-contained inside `hwnorm1`.
   - *Research read:* Quantitative diachronic profile of Sanskrit print-orthography conventions (1819–2014).
   - *Learner read:* Interactive reference (`V4`) explaining why a headword appears under different spellings across dictionaries.

3. **Cross-Dictionary Collapse & Phylogeny Layer (`sanhw1/hwnorm1c.txt` $\times$ `csl-atlas` / `kosha`)**
   - *Surfaces:* The 63,804 collapsed variant entries (`470,839 - 407,035`) grouped by dictionary pair and phylogenetic distance.
   - *Reuse asset & join key:* [`csl-atlas/data/sanhw1_jaccard.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/sanhw1_jaccard.csv) and `kosha` concordance tables; join key = dictionary siglum $\times$ SLP1 `normkey`.
   - *Chain:* `Claim` (`HWN-H6`) $\rightarrow$ `Evidence` ($\Delta J_{ij}$ matrix & Spearman $\rho$) $\rightarrow$ `Source` (`hwnorm1c.txt`, `csl-atlas/data/sanhw1_jaccard.csv`).
   - *ETL & boundary:* `hwnorm1` exports per-dict `normkey` sets; `csl-atlas` owns phylogenetic/Jaccard visualizations.
   - *Research read:* Separates editorial-convention distance from true lexical coverage distance.
   - *Learner read:* Clarifies which dictionaries are closest in actual vocabulary.

4. **Shared Transcoding Parity Layer (`sanskrit-util`)**
   - *Surfaces:* Verification that `hwnorm1c.py` SLP1 normalization rules stay bit-compatible with `sanskrit-util` (`T2607-02`).
   - *Reuse asset & join key:* [`sanskrit-util/vectors/`](https://github.com/sanskrit-lexicon/sanskrit-util/tree/main/vectors); join key = SLP1 string.
   - *Chain:* `Claim` (parity across CDSL tooling) $\rightarrow$ `Evidence` (vector round-trip tests) $\rightarrow$ `Source` (`sanskrit-util/vectors/`).
   - *ETL & boundary:* `sanskrit-util` owns canonical SLP1 vectors; `hwnorm1` consumes them in CI tests.
   - *Research read:* Guarantees reproducible transliteration across downstream ACL/DH experiments.
   - *Learner read:* Ensures consistent search behavior across CDSL web and offline tools.

---

## 6. Prioritised Build Backlog

_Updated 23-12-2026. The original Ranks 1–8 (02-12-2026 memo) are all **executed** (02–03-12-2026, plus the 13–15-12 and 23-12 waves) — §6.1 records outcomes, §6.2 is the live queue. Starter-line handoff IDs for the executed ranks live in the [Uprava handoff registry](https://github.com/gasyoun/Uprava/tree/main/handoffs)._

### 6.1 Executed — original backlog (Ranks 1–8) and post-memo waves

| Rank | Item | Outcome | Artifacts |
|---:|---|---|---|
| 1 | Gold-400 annotation protocol | ✅ 02-12-2026 — frozen stratified 400-pair sample (200 same-dict-collision / 200 cross-dict-only), κ/P/R/F0.5 protocol | [`docs/gold_400_sample.csv`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/gold_400_sample.csv), [`docs/GOLD_400_PROTOCOL.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/GOLD_400_PROTOCOL.md), [`sanhw1/sample_gold_400.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sample_gold_400.py) |
| 2 | Diachronic `rxx` stats + `V2` | ✅ 02-12-2026 — gemination regime shift ≤1900 10.42% vs >1900 0.37%; Indian 14.94% vs European 5.93% | [`sanhw1/diachronic_rxx.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/diachronic_rxx.py), [`docs/viz/convention_timeline.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/convention_timeline.html) |
| 3 | Conditioned rules, Issues #7/#10 | ✅ 02/03-12-2026 — refined `-(t\|k\|h\|d)ar` filter, $F_{0.5}$ `0.6696 → 0.7231`; promotion gated on human spot-check | [`sanhw1/norm_prototypes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/norm_prototypes.py), [`docs/ACL_METHODOLOGY_UPLIFT.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/ACL_METHODOLOGY_UPLIFT.md) |
| 4 | Stage-funnel harm `V1` (+ `V3` Pareto) | ✅ 02-12-2026 | [`sanhw1/stage_funnel.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/stage_funnel.py), [`docs/viz/normalization_funnel.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/normalization_funnel.html), [`docs/viz/prototype_pareto.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/prototype_pareto.html) |
| 5 | Jaccard collapse delta `V5` | ✅ 02-12-2026 | [`sanhw1/jaccard_collapse.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/jaccard_collapse.py), [`docs/viz/collapse_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/collapse_heatmap.html) |
| 6 | proberrors browser upgrade `V4` | ✅ 02-12-2026; artifact layer regenerated 14-12-2026 (GTD ZIS) | [`sanhw1/proberrors_explorer.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/proberrors_explorer.py), [`docs/viz/proberrors_explorer.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/proberrors_explorer.html) |
| 7 | `examine4.txt` DCS audit (`HWN-H7`) | ✅ 03-12-2026 — DCS-2021 attestation 2.93% vs 16.27% control | [`sanhw1/examine4_dcs_audit.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/examine4_dcs_audit.py) |
| 8 | Data statement (Bender & Friedman) | ✅ 03-12-2026; key-grammar + non-SLP1 census paragraph rides H9339 (queued) | [`docs/DATA_STATEMENT.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/DATA_STATEMENT.md) |

**Post-memo waves (13–15 + 23-12-2026):** `HWN-H10` learned rewrites — naive promotion **refuted** at harm `0.6748` ([`docs/HWN_H10_LEARNED_REWRITES_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md)); `HWN-H10` support-dictionary-conditioned re-score (23-12-2026, queue Rank 5) — **also refuted** at conditioned harm `0.6748–0.6803` across ruleset sizes (support-derived gates are circular; gate blocks 25.5% of rewrites only on the broad 131-op ruleset and cuts harm by 2.6 pp); `HWN-H8` two-tier IR benchmark (23-12-2026) — **CONFIRMED**: ΔMRR@5 `+0.1028` (`0.8520 → 0.9548`), Recall@1 `+18.7 pp`, zero degradation in Recall@5/GroupRecall@5 on the frozen seed-derived 1,000-query benchmark ([`docs/HWN_H8_IR_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H8_IR_RESULTS.md)); `HWN-H9` homographs — **not supported** on the 200-row `cross_dict_only` sample (0/200, [`docs/HWN_H9_HOMOGRAPH_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H9_HOMOGRAPH_RESULTS.md)); `HWN-H6` Jaccard gain vs `csl-atlas` distance-matrix residuals (24-12-2026) — **supported on the convention-residual axis**: $\rho(\Delta J, \text{convention gap}) = +0.4721$ (n = 435, p = 0.0001; drift-clean +0.4791), phylogenetic tree residual null (−0.0603), top pair SKD–WIL $\Delta J$ +0.3974 (citation-final `-H`/`-M`) ([`docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H6_JACCARD_RESIDUALS_RESULTS.md), [`docs/viz/jaccard_residuals_heatmap.html`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/viz/jaccard_residuals_heatmap.html)); GTD ZIS drift report + full artifact regeneration (hw1 +43,278 new / 7,267 ghost; 41violation 1,020 → 1,851 rows); GTD ZIX servepdf `input=slp1` contract fix (27,160 URLs re-rendered); BUGHUNT L1–L7 + M1–M3 closure; **v0.1.1 released** with the H9338 non-SLP1 pass-through invariant + regex-hygiene lint (33/33 tests). Releases: [`CHANGELOG.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/CHANGELOG.md).

### 6.2 Live queue (ranked, 26-12-2026)

_23-12-2026 second pass: Rank 5 (`HWN-H10` dictionary-set-conditioned re-score) **executed** — conditioned harm 0.6748–0.6803, refutation confirmed under conditioning ([results](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H10_LEARNED_REWRITES_RESULTS.md)); queue re-ranked below. Third pass same day: `HWN-H8` two-tier IR benchmark **executed** — hypothesis confirmed (+0.1028 MRR@5, non-degrading; [results](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWN_H8_IR_RESULTS.md)); queue re-ranked again. Fourth pass 24-12-2026: Rank 5 (`HWN-H6` Jaccard gain vs `csl-atlas` distance-matrix residuals) **executed** — supported on the convention-residual axis (+0.4721, n = 435, p = 0.0001; tree residual null); queue re-ranked below._

_Fifth pass 25-12-2026 (GLM-5.3-Flash, zai-coding-plan): H9339 **executed + archived** — key-grammar + live census in `DATA_STATEMENT.md` merged as [PR #48](https://github.com/sanskrit-lexicon/hwnorm1/pull/48) (24-12-2026); H9340 **executed + archived** — CORRECTIONS-side triage note merged docs-only (no hwnorm1 regeneration; corpus provenance settled at 470,843 / 431,510 rows, cross-family digit-exact verification); residual agent `@DO` rows ZR53/ZR2G (minted 24-12-2026) join the queue; Scope & Ground Truth counts live-probed and pinned by [tests/test_doc_counts.py](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/tests/test_doc_counts.py)._

_Sixth pass 26-12-2026 (DeepSeek V4.1 Flash, opencode-go): Rank 3 (`ZR53`, Uprava GTD) **executed** — upstream issue [sanskrit-lexicon/FRI#29](https://github.com/sanskrit-lexicon/FRI/issues/29) filed for the FRI `<k1>` non-SLP1 key class; live re-check refuted the H9340 triage note's ~738-garbage-shaped / uppercase-OCR claim (uppercase is normal SLP1 — 87.0% of 470,843 corpus keys carry it), and the actual FRI non-SLP1 key set is 4 keys (`Aptor..` fri.txt:5443, `cOs.` :28936, `IV` :39235, `SEla,SElI` :40135 → hwnorm1 lines 142027/149353/216424/415083); note corrected to v3 [CORRECTIONS#463](https://github.com/sanskrit-lexicon/CORRECTIONS/pull/463); GTD `ZR53` resolved. Queue re-ranked below._

_Seventh pass 26-12-2026 (DeepSeek V4.1 Flash, opencode-go): Rank 3 (Issue [#21](https://github.com/sanskrit-lexicon/hwnorm1/issues/21)) **executed** in [PR #53](https://github.com/sanskrit-lexicon/hwnorm1/pull/53) — conventions 8–10 (takārānta, sakārānta, rephānta; Patel 2016 §TODO) added to [readme_old.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/readme_old.md) with probe-lemma per-dictionary assignments over the live 42-dictionary corpus (470,843 rows): 32/34/29 dictionaries probed per convention, 6 unprobed (ACC,ACSJ,KRM,MCI,PGN,SNP); Patel's published महत् sample 25/25 shared option, 24/25 exact — STC adds 8.2 via bfhant; harness [sanhw1/convention_probes.py](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/convention_probes.py), results [docs/CONVENTIONS_8-10_PROBES.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/CONVENTIONS_8-10_PROBES.md), 10 new tests; Issue #21 answered + closed. Queue re-ranked below._

_Eighth pass 26-12-2026 (DeepSeek V4.1 Flash, opencode-go): GTD `ZR2G` **executed** in [csl-atlas PR #754](https://github.com/sanskrit-lexicon/csl-atlas/pull/754) — `lex_l2_cladogram.py` writes UPGMA height-difference branch lengths (path sums = cophenetic distances; LAN–MW 0.8738, was 2.7222), Newick + `src/` mirror re-emitted from the committed matrix (topology unchanged), 7-test suite wired into `npm run verify`; the stale "branch lengths are defective" caveats in this repo's HWN-H6 results + `jaccard_residuals.py` docstring updated to match. Queue re-ranked below._

| Rank | Item | Leverage | Effort | Owner / Tier | Gate / Dependency |
|---:|---|---|---|---|---|
| 1 | Human spot-check of `same_dict_collision_sample` for Issues #10/#12 + indeclinable exclusions for Issue #7 (`ar$ -> f`) — the promotion gate into [`sanhw1/hwnorm1c.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.py) | High | S | MG (annotation) | human |
| 2 | `HWN-H1` gold-400 human annotation (κ, P/R/F0.5) on the frozen 400-pair sample | High | M | MG + annotator | human |
| 3 | Deployed-state probe of `hwnorm1c.sqlite` on sanskrit-lexicon.uni-koeln.de from a Cologne-access box: `Aptor..` dot-intact, `fjraaSva`/`fjraSva` separate entries (H1 un-merge live) | High | S | MG `@DO` (Uprava GTD row 1002, 23-12-2026) | external: Cologne-access box (HTTP 000 from this Mac) |
| 4 | `HWN-H9` kosha route — rerun gloss-join when `kosha.db` lands locally (0 bytes; shipped route is csl-orig `v02`) + ISCLS-2024-style aligner for channel D | Low | M | blocked | lacks-data |
| 5 | [sanskrit-lexicon/csl-apidev#229](https://github.com/sanskrit-lexicon/csl-apidev/issues/229) — SKD key lookups 404 server-side (`getword` index), independent of `input=slp1` | Low | — | Cologne apidev owners | external |

---

## 7. Deferred / Out-of-Scope Appendix

- **TEI Lex-0 / OntoLex-Lemon serialization of `hwnorm1c.txt`:** Boundary-routed to `csl-standards`; `hwnorm1` remains a lightweight TSV/SQLite key-mapping tool.
- **Full corpus DCS attestation & OCR correction pipelines:** Boundary-routed to `VisualDCS` and `csl-observatory`; `hwnorm1` only consumes exported SLP1 lemma frequencies.
- **Word-sense disambiguation across homographs collapsed into one `normkey`:** Boundary-routed to `kosha` (ISCLS 2024 sense-alignment lane).
- **Brill–Moore / Oflazer live fuzzy search in `csl-apidev`:** Deferred until `HWN-H1`–`HWN-H5` establish the precision-gated rule baseline; `csl-apidev` owns any runtime SQLite/API query changes.
- **Unverified external assets:** Any non-Cologne Sanskrit dictionary datasets not present in `kosha/`, `csl-atlas/`, or `VisualDCS/` on disk are excluded from actionable backlog items until verified.

_Dr. Mārcis Gasūns_
