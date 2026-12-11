_Created: 02-12-2026 · Last updated: 02-12-2026_

# Gold 400-Pair Annotation Protocol (`HWN-H1`)

## 1. Purpose
Calibrate the silver-standard `same_dict_collision` / unattested harm proxies in [`sanhw1/norm_prototypes.py`](../sanhw1/norm_prototypes.py) against human lexicographic judgment, testing hypothesis **`HWN-H1`** (target precision $\ge 0.85$, inter-annotator $\kappa \ge 0.80$).

## 2. Frozen Stratified Sample
- **File:** [`docs/gold_400_sample.csv`](gold_400_sample.csv) (seed `20261202`, 400 rows).
- **Strata:**
  - Issue #7 (`ar$ -> f`): 50 `same_dict_collision` (unattested in `OPT_6_2`) + 50 `cross_dict_only` (attested).
  - Issue #10 (`yaro dve`): 50 `same_dict_collision` + 50 `cross_dict_only`.
  - Issue #12 (`am$ -> a`): 100 `same_dict_collision` + 100 `cross_dict_only`.

## 3. Label Definitions
Two annotators independently fill `annotator1_label` and `annotator2_label` (blind to `stratum` and `colliding_dicts`), using exactly one of:
- `true_variant` — `form_a` and `form_b` represent the **same Sanskrit lemma/headword** differing only by orthographic/inflectional citation convention (e.g., *kartar* vs *kartṛ*, *sattva* vs *satva*).
- `false_merge` — `form_a` and `form_b` are **distinct lemmas or grammatical words** whose collapse causes lookup harm (e.g., *antar* vs *antṛ*, *evam* vs *eva*, *saṃ-nyāsin* boundary collapse).

## 4. Scoring Command
Once annotated and adjudicated (`adjudicated_label`), run:
```bash
python3 sanhw1/sample_gold_400.py --score docs/gold_400_sample.csv
```
