# HWN-H9 — Homograph collision rate over the 200 `cross_dict_only` merges

_Created: 15-12-2026 · Last updated: 15-12-2026 · Handoff: H9027 · Executor: GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`)_

**Claim under test** ([agenda HWN-H9](HWNORM1_RESEARCH_AGENDA.md)): *semantic homograph collisions account for a measurable share of cross-dictionary-only merges* — i.e. pairs of **different lexemes** whose spellings collapse under one normalized key, which the `same_dict_collision` proxy cannot see.

**Sample:** the 200 `cross_dict_only` rows of [`docs/gold_400_sample.csv`](gold_400_sample.csv) (normkey-merged form pairs attested in disjoint dictionary sets). Three sub-strata by construction: `HWN-G051–G100` (`-ar`/`-f` agent-noun alternation, `issue_7_ar`), `HWN-G151–G200` (consonant-gemination/nasal spelling variants), `HWN-G301–G400` (neuter stem ± final `-m`).

## Channels

**Channel L (blind semantic pre-screen — primary).** All 200 pairs labelled `SAME_LEXEME` / `HOMOGRAPH_COLLISION` / `UNCERTAIN` from the form pair + dictionary sigla alone, **before** any scoring ran ([`data/hwn_h9/llm_prescreen_glm.csv`](../data/hwn_h9/llm_prescreen_glm.csv)); channel label `glm-5.3-flash (zai-coding-plan)`. The human channel was **not** run — human-only per estate rules; no fabricated labels.

**Channel D (deterministic entry-body overlap — witness).** [`sanhw1/hwn_h9_gloss_join.py`](../sanhw1/hwn_h9_gloss_join.py): one pass per needed dictionary over the csl-orig `v02/` sibling checkout (`<k1>`-keyed), `<ls>` citation spans stripped, and scores per pair: lemma-token Jaccard (tokens inside `<s>…</s>` spans) and body-token Jaccard (all markup-stripped tokens). Verdicts: `SAME_WITNESS` (lemma J ≥ 0.30), `HOMOGRAPH_SUSPECT` (lemma J = 0 ∧ body J < 0.05), `NEUTRAL`, `UNRESOLVED_*` (explicit, never silent). ⚠️ kosha.db is **0 bytes** on this box and the csl-sqlite cache holds only mw/ap90/pwg, so csl-orig v02 is the only universal gloss source — the "kosha gloss-join" of the agenda ships as a csl-orig gloss-join, honestly relabelled.

## Results

| Measure | Value |
|---|---|
| **LLM channel — homograph collision rate** | **0/200 = 0.0000** (95% upper bound ≤ 3/200 = **0.015**, rule of three) |
| LLM channel — UNCERTAIN | 3/200 = 0.0150 (`HWN-G178 aMNgUza/aMgUza`, `HWN-G342 vaMwana/vaRwanam`, `HWN-G369 OtkaMWyaM/OtkaRWyam` — all share an unfamiliar nasal-cluster pattern) |
| LLM channel — SAME_LEXEME | 197/200 |
| Deterministic — HOMOGRAPH_SUSPECT | 77/200 |
| Deterministic — NEUTRAL | 118/200 |
| Deterministic — UNRESOLVED (explicit) | 5/200 (3 missing-A, 2 missing-B; the `PD` dictionary file is absent from the local csl-orig checkout — 39 of 40 needed dict files present) |
| Agreement det × LLM | all 77 det-suspects are LLM-`SAME_LEXEME`; det produced **zero** verdicts contradicting the semantic channel; 0 × `SAME_WITNESS` (lemma J never ≥ 0.30 — `<s>` spans carry the headword itself, and `form_a ≠ form_b` by construction) |

**The 77 deterministic suspects are a metalanguage artifact, demonstrated by canary.** `HWN-G051` (`pretar` in PW/PWG vs `pretf` in GRA/MW/MW72): PW glosses in German — *„Wohltäter, Liebhaber, Pfleger"* — MW72 in English — *"one who loves or cherishes, a benefactor"* — the **same lexeme** (pretṛ) with **zero token overlap** because the metalanguages differ. The suspect set is dominated by exactly such combos (PW/PWG×MW: 4; MW×PUI, AP×PUI, …). Channel D therefore measures *shared-gloss-language*, not semantics; it is retained as a witness with this documented confound, and the Patel & Kulkarni 2024 (ISCLS) gloss-alignment score remains the future upgrade path.

## Reading of the claim

On this sample the hypothesis is **not supported**: for the three strata measured, blind semantic pre-screening found **no confident homograph collision** (0/200, upper-95 ≤ 1.5%) and 1.5% genuinely uncertain forms. The `-ar`/`-f`, gemination and ±`-m` merges are semantically safe in the sampled population. Scope caveats: (i) the sample covers these three strata only, not the full cross_dict merge population; (ii) the LLM channel is one model family, not a human annotation — the `model×human` matrix stays open until MG (or a second family) supplies the human leg; (iii) channel D's confound limits it to same-metalanguage pairs until an ISCLS-style aligner replaces it.

## Files

- [`data/hwn_h9/llm_prescreen_glm.csv`](../data/hwn_h9/llm_prescreen_glm.csv) — blind LLM labels (200 rows, channel-tagged)
- [`data/hwn_h9/gloss_join_scores.csv`](../data/hwn_h9/gloss_join_scores.csv) — per-pair ETL scores + both channel labels
- [`data/hwn_h9/gloss_join_summary.json`](../data/hwn_h9/gloss_join_summary.json) — rates, denominators, agreement matrix
- [`sanhw1/hwn_h9_gloss_join.py`](../sanhw1/hwn_h9_gloss_join.py) — ETL/scorer (`--selftest` 8/8); tests [`tests/test_hwn_h9_gloss_join.py`](../tests/test_hwn_h9_gloss_join.py) (full suite 45/45)
- No csl-orig body text is redistributed — derived token counts and scores only.

_Dr. Mārcis Gasūns_
