_Created: 02-12-2026 · Last updated: 02-12-2026_

# Methodology Uplift: Field-Standard Evaluation & Harm Metrics for `hwnorm1`

## 1. Canonical Task Framing

`hwnorm1` performs **rule-based orthographic and morphological headword normalization** across 30+ digitized Sanskrit dictionaries in the Cologne Digital Sanskrit Lexicon (CDSL). In ACL/NLP terms, this sits on the **historical and non-canonical text normalization** spine — specifically deterministic rule-based canonicalization (Bollmann 2019, *A Large-Scale Comparison of Historical Text Normalization Systems*, NAACL 2019, [N19-1389](https://aclanthology.org/N19-1389/)) — combined with **precision-first edit evaluation** ($F_{0.5}$ and harm rate, following CoNLL-2014 GEC conventions: Ng et al. 2014, *The CoNLL-2014 Shared Task on Grammatical Error Correction*, [W14-1701](https://aclanthology.org/W14-1701/)).

In dictionary lookup, **over-normalization (false merges / harm)** is more damaging than under-normalization (missed merges), because collapsing two distinct lemmas into one normalized key pollutes every cross-dictionary search hit.

## 2. Two-Gates Principle

- **Production / Shipping Gate:** [`sanhw1/hwnorm1c.py`](../sanhw1/hwnorm1c.py) and its regression suite [`tests/test_hwnorm1c.py`](../tests/test_hwnorm1c.py) remain untouched and green. Prototype rules in [`sanhw1/norm_prototypes.py`](../sanhw1/norm_prototypes.py) never alter production lookup until promoted.
- **Research / Promotion Gate:** Candidate rules are evaluated on both **merge yield** and **harm rate** (silver-standard proxies below) before any promotion decision.

## 3. Recomputable Results (`sanhw1/sanhw1.txt`, $N = 470,839$ headwords)

Reproduce with:
```bash
python3 sanhw1/norm_prototypes.py sanhw1/sanhw1.txt --json
```

### 3.1 Issue #7 (`ṛ`-stem normalization: `-ar` / `-Ā` $\rightarrow$ `-ṛ`)

Reference inventory: `OPT_6_2_DICTS` headwords ending in `-f` ($3,055$ distinct headwords).

| Variant rule | Source dicts | Candidates | Attested in `OPT_6_2` | Unattested (Harm proxy) | Precision | Harm rate | Recall vs `OPT_6_2` `-f` | $F_{0.5}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `ar$ -> f` | `OPT_6_1_DICTS` | 1,741 | 1,523 | 218 | 0.8748 | 0.1252 | 0.4985 | **0.7601** |
| `A$ -> f` | `OPT_6_3_DICTS` | 6,597 | 257 | 6,340 | 0.0390 | 0.9610 | 0.0841 | **0.0436** |

- **Finding:** Unconditioned `A$ -> f` has a **96.10% harm rate** ($F_{0.5} = 0.0436$), collapsing thousands of feminine `-ā` stems. Even `ar$ -> f` has a **12.52% harm rate** (218 unattested candidates, including indeclinables such as `antar` and `punar`). Both require lexical/morphological filtering before production use.

### 3.2 Issues #10 & #12 (Rule-level normkey collapse & same-dictionary collision harm)

Baseline `hwnorm1c.normalize_key()` produces **$407,035$** distinct normkeys over $N = 470,839$ headwords.

| Prototype rule | Keys changed ($/ 470,839$) | Proto normkeys | New merge groups | Cross-dict-only merges | Same-dict collision groups | Silver precision | Harm rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Issue #10 (`yaro dve`) | 2,971 (0.631%) | 406,849 | 186 | 116 | 70 | 0.6237 | **0.3763** |
| Issue #12 (`am$ -> a`) | 21,404 (4.546%) | 389,715 | 17,320 | 11,063 | 6,257 | 0.6387 | **0.3613** |

- **Finding:** Both unconditioned rules exhibit **~36–38% harm rate** under the same-dictionary collision proxy (e.g., collapsing morpheme-boundary clusters like `saM-nyAsin` under `yaro dve`, or distinct lexical items/indeclinables under `am$ -> a`). Neither rule is safe for unconditioned promotion into `hwnorm1c.py`.

## 4. Unvalidated-Instrument Caveats

1. **Silver-standard proxies, not human gold:** `same_dict_collision_groups` flags any merge group where a single dictionary lists $\ge 2$ distinct base normkeys. Occasionally a dictionary lists two true spelling variants as separate headwords (overstating harm), and conversely two distinct lemmas in *disjoint* dictionaries are not caught (understating harm).
2. **No recall denominator for Issues #10 and #12:** Without a human-annotated gold set of true cross-dictionary variant pairs, `evaluate_key_rule()` reports silver precision and harm rate only, never an extrapolated recall or $F_{0.5}$.
