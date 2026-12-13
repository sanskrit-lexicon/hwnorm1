_Created: 13-12-2026 · Last updated: 13-12-2026_
_Model: GLM-5.3-Flash (`zai-coding-plan/glm-5.3-flash`) — deterministic string operations only; no LLM judged any data row._

# HWN-H10 — Learned Generic Rewrites from Committed Collapse Pairs (results)

Uplift item under `/acl-uplift` (H8944). Ancestor paper: Brill & Moore (2000), *An Improved Error Model for Noisy Channel Spelling Correction*, ACL 2000 ([P00-1037](https://aclanthology.org/P00-1037/)) — already live-verified in the agenda crosswalk (§4). Fence honoured: this consumes committed collapse pairs, NOT unattested headword mining (refuted `T2607-01`, 38.6% precision).

## Method (one committed script, reused harness)

`sanhw1/learned_rewrites.py`:

1. Parses collapse groups from `sanhw1/hwnorm1c.txt` (one line per group: `normkey:normkey:dicts;variant:dicts;…`; malformed lines/segments skipped and counted).
2. Aligns each variant to the group's normkey (Levenshtein backtrace, unit edits) and generalizes each edit to a context-bounded rewrite `(left, x, right, y)` with ±1 char context and `^`/`$` boundary anchors; both contexts are enforced at match time.
3. Ranks ops by support = number of distinct groups yielding the op; first-match cascade rule; scored with the SAME silver-standard harness as the hand rules (`norm_prototypes.evaluate_key_rule`: same-dictionary collision harm proxy on new merges beyond `hwnorm1c.normalize_key`). **No shipping gate touched** (two-gates, H825).

Reproduce:

```bash
python3 sanhw1/learned_rewrites.py sanhw1/sanhw1.txt sanhw1/hwnorm1c.txt --top-k 25 --min-support 5
```

## Denominators (H800 rule)

| Quantity | Value |
|---|---:|
| `sanhw1.txt` entries | 470,843 |
| `hwnorm1c.txt` group lines | 407,034 (0 malformed) |
| malformed variant segments skipped | 0 |
| collapse groups | 407,033 |
| groups with ≥2 keys used for alignment | 52,710 (0 oversize skipped) |
| pairs aligned (rep = normkey) | 63,809 |
| unit edits extracted | 67,870 |
| distinct context-bounded ops | 239 |
| ops at support ≥ 5 | 131 |
| ruleset measured | top 25 by support |

## Results (same axis, same run, same harness)

| Ruleset | new merges | silver precision | harm rate |
|---|---:|---:|---:|
| **Learned top-25 (support ≥ 5)** | **409** | **0.3252** | **0.6748** |
| Hand #7 `ar$ -> f` (unconditioned) | 1,581 | 0.9861 | 0.0139 |
| Hand #12 `am$ -> a` | 17,321 | 0.6388 | 0.3612 |
| Hand #10 `yaro dve` (guarded) | 128 | 0.6406 | 0.3594 |

## Top learned ops (support = distinct groups)

| Op (`left x right -> y`) | Support | Example pair | Cascade op-class recovered |
|---|---:|---|---|
| `a H $ -> ""` | 28,771 | `aH → a` | Stage 2 (visarga) |
| `a M $ -> ""` | 10,092 | `aM → a` | Stage 2 (anusvāra) |
| `i H $ -> ""` | 4,254 | `aMSupatiH → aMSupati` | Stage 2 (visarga) |
| `a n t -> ""` | 2,348 | `aMSavant → aMSavat` | Stage 4 (`-ant/-at`) |
| `u H $ -> ""` | 1,465 | `aMSuH → aMSu` | Stage 2 (visarga) |
| `a M g -> N` | 834 | `aMg → aNg` | anusvāra homorganic nasal |
| `r m m -> ""` | 771 | `akarmma → akarma` | Stage 3 (post-r gemination) |
| `a M p -> m` | 754 | `akaMpana → akampana` | anusvāra homorganic nasal |
| `a M t -> n` | 746 | `ataMtra → atantra` | anusvāra homorganic nasal |
| `a M D -> n` | 693 | `aMhriskaMDa → aMhriskanDa` | anusvāra homorganic nasal |
| `a M d -> n` | 686 | `akzaracCaMdas → akzaracCandas` | anusvāra homorganic nasal |
| `a M k -> N` | 654 | `agadaMkAra → agadaNkAra` | anusvāra homorganic nasal |

## Verdict

1. **Diagnostic yield (positive):** the miner independently re-derives the committed cascade's own op inventory from data alone — final visarga/anusvāra deletion, `-ant→-at`, post-r gemination (`rmm→rm`, 771 groups), and the anusvāra→homorganic-nasal family — a validation that `hwnorm1c.txt` pairs carry a learnable rule inventory (239 distinct ops, head-heavy support: top op alone covers 28,771 of 52,710 groups).
2. **Naive promotion (negative, honest):** the support-ranked top-25 applied as promotion candidates on top of `normalize_key` has harm rate **0.6748 — far beyond the 0.05 promotion gate** and worse than every hand rule. Raw support is not a precision signal.
3. **Path forward (conditioning, not abandonment):** hand rule #7 shows the shape that works — restrict candidates to specific dictionary sets (`OPT_6_1/6_2/6_3`) before scoring. The learned inventory should be re-scored under the same conditioning; that is the executable next step this measurement unblocks.

## Caveats (unvalidated-instrument rule)

- The silver harm proxy (same-dictionary collisions) is a proxy, not human judgment; the frozen 400-pair human annotation (HWN-H1, κ ≥ 0.80 target) remains the binding gate. **No rule is promoted into `sanhw1/hwnorm1c.py` by this document** — the human spot-check gate in `.ai_state.md` stands.
- Within-group ops are re-derivations of the committed pipeline; under the harness they self-eliminate (no new merges), so the 409 measured merges are genuine generalization proposals only.

_Dr. Mārcis Gasūns_
