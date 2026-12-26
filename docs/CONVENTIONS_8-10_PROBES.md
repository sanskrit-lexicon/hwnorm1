_Created: 26-12-2026 · Last updated: 26-12-2026_
_Model: DeepSeek V4.1 Flash (`opencode-go/deepseek-v4.1-flash`) — deterministic string probes only; no LLM judged any data row._

# Conventions 8–10 — probe-lemma per-dictionary assignments (Patel 2016 §TODO)

Execution record for [Issue #21](https://github.com/sanskrit-lexicon/hwnorm1/issues/21) (agenda queue Rank 3, 26-12-2026). Adds the three §TODO conventions that [Patel 2016](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/docs/refs/Patel_2016_Normalizing_headwords.pdf) left open — **8 takārānta**, **9 sakārānta**, **10 rephānta** — to [`readme_old.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/readme_old.md) with a reproducible validation harness: [`sanhw1/convention_probes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/convention_probes.py).

## Method

- One membership test per (dictionary, probe variant) over the dictionary's `<k1>` headword set; option membership is the union over the probe lemmas, so a dictionary using two options is listed under both.
- Source: this repo's committed [`sanhw1/sanhw1.txt`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/sanhw1.txt) (470,843 rows; 42 dictionary codes; snapshot 26-12-2026). The probe sets are the same as `csl-atlas` Phase L0 dims 31–33 ([`scripts/L0/s2e_patel_open.py`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/scripts/L0/s2e_patel_open.py), [`data/L0/patel_open_assignments.csv`](https://github.com/sanskrit-lexicon/csl-atlas/blob/main/data/L0/patel_open_assignments.csv)); Issue #21 links to the pre-move `csl-observatory` paths — the L0 stream now lives in `csl-atlas`.
- Reproduce:

  ```sh
  python3 sanhw1/convention_probes.py            # tables + Patel validation
  python3 sanhw1/convention_probes.py --json     # machine-readable
  python3 sanhw1/convention_probes.py --selftest
  ```

- Harness: [`sanhw1/convention_probes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/convention_probes.py); drift guard [`tests/test_convention_probes.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/tests/test_convention_probes.py) pins the live assignment lists below and the `readme_old.md` option lines against the corpus.

## Probe sets

| Convention | Probe lemmas | Variant → option |
|---|---|---|
| 8 takārānta | `mahat`, `bfhat` | `mahat` 8.1 · `mahant` 8.2 · `mahAn` 8.3 · `mahAnt` 8.4 · `bfhat` 8.1 · `bfhant` 8.2 · `bfhAn` 8.3 |
| 9 sakārānta | `manas`, `tejas`, `payas`, `yaSas`, `Danus`, `cakzus` | `-as` 9.1 · `-aH` 9.2 |
| 10 rephānta | `antar`, `punar`, `prAtar`, `svar` | `-ar/-r` 10.1 · `-aH` 10.2 |

## Validation — Patel 2016 published महत् sample (p. 7)

Patel's sample classifies 25 dictionaries. Probed on the live hwnorm1 corpus:

- **25/25** paper-classified dictionaries share at least one option with the probe (the criterion quoted in Issue #21).
- **24/25** match Patel's option set exactly. The single difference is **STC**: Patel lists `-ānt` (`mahānt`) only; the probe also hits `-ant` (`bfhant`, bṛhant), so STC is multi-valued (8.2+8.4).
- Outside Patel's sample: 7 probed dictionaries (ABCH, ARMH, FRI, LAN, LRV, NMMB, PWKVN — FRI/LRV were named in Issue #21: 8.2 and 8.1 respectively).
- 6 dictionary codes have no probe hit at all and sit in no option (absent, not "no convention"): ACC, ACSJ, KRM, MCI, PGN, SNP.

| dictionary | Patel 2016 | live probe | match |
|---|---|---|---|
| AP | 8.1 | 8.1 | exact |
| AP90 | 8.1 | 8.1 | exact |
| BEN | 8.2 | 8.2 | exact |
| BHS | 8.1 | 8.1 | exact |
| BOP | 8.1 | 8.1 | exact |
| BUR | 8.1 | 8.1 | exact |
| CAE | 8.2 | 8.2 | exact |
| CCS | 8.2 | 8.2 | exact |
| GRA | 8.1 | 8.1 | exact |
| IEG | 8.2 | 8.2 | exact |
| INM | 8.1 | 8.1 | exact |
| MD | 8.1 | 8.1 | exact |
| MW | 8.1 | 8.1 | exact |
| MW72 | 8.1 | 8.1 | exact |
| PE | 8.3 | 8.3 | exact |
| PUI | 8.1+8.3 | 8.1+8.3 | exact |
| PW | 8.1+8.2 | 8.1+8.2 | exact |
| PWG | 8.2 | 8.2 | exact |
| SCH | 8.2 | 8.2 | exact |
| SHS | 8.1 | 8.1 | exact |
| SKD | 8.1+8.3 | 8.1+8.3 | exact |
| STC | 8.4 | 8.2+8.4 | differs (probe adds 8.2 via bfhant) |
| VCP | 8.1 | 8.1 | exact |
| WIL | 8.1 | 8.1 | exact |
| YAT | 8.1 | 8.1 | exact |

## Assignments — live sanhw1.txt (42 dictionary codes, 26-12-2026)

### Convention 8 — takārānta (mahat-type) — 32 dictionaries probed

| Option | Form | n | Dictionaries |
|---|---|---:|---|
| 8.1 | -at (mahat) | 21 | ABCH, AP, AP90, ARMH, BHS, BOP, BUR, GRA, INM, LRV, MD, MW, MW72, NMMB, PUI, PW, SHS, SKD, VCP, WIL, YAT |
| 8.2 | -ant (mahant) | 11 | BEN, CAE, CCS, FRI, IEG, LAN, PW, PWG, PWKVN, SCH, STC |
| 8.3 | -An (mahAn) | 3 | PE, PUI, SKD |
| 8.4 | -Ant (mahAnt) | 1 | STC |

Multi-valued: PUI (8.1+8.3), PW (8.1+8.2), SKD (8.1+8.3), STC (8.2+8.4).

### Convention 9 — sakārānta (s-final stems) — 34 dictionaries probed

| Option | Form | n | Dictionaries |
|---|---|---:|---|
| 9.1 | -as (manas) | 33 | ABCH, ACPH, AP, AP90, ARMH, BEN, BHS, BOP, BUR, CAE, CCS, FRI, GRA, IEG, INM, LAN, LRV, MD, MW, MW72, NMMB, PE, PUI, PW, PWG, PWKVN, SCH, SHS, STC, VCP, VEI, WIL, YAT |
| 9.2 | -aH (manaH, visarga) | 7 | AP, AP90, BHS, IEG, MW, SKD, STC |
| 9.3 | -a (stem) | 0 | (none) |

Multi-valued: AP (9.1+9.2), AP90 (9.1+9.2), BHS (9.1+9.2), IEG (9.1+9.2), MW (9.1+9.2), STC (9.1+9.2).

### Convention 10 — rephānta (r-final stems) — 29 dictionaries probed

| Option | Form | n | Dictionaries |
|---|---|---:|---|
| 10.1 | -ar/-r (antar) | 29 | ABCH, ACPH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, GST, INM, LAN, LRV, MD, MW, MW72, PD, PW, PWG, SHS, SKD, STC, VCP, VEI, WIL, YAT |
| 10.2 | -aH (antaH, visarga) | 6 | AP, FRI, MW, MW72, SKD, STC |

Multi-valued: AP (10.1+10.2), FRI (10.1+10.2), MW (10.1+10.2), MW72 (10.1+10.2), SKD (10.1+10.2), STC (10.1+10.2).

## Per-lemma evidence (live sanhw1.txt)

| Variant form | Option | n | Dictionaries |
|---|---|---:|---|
| `mahat` | 8.1 | 21 | ABCH, AP, AP90, ARMH, BHS, BOP, BUR, GRA, INM, LRV, MD, MW, MW72, NMMB, PUI, PW, SHS, SKD, VCP, WIL, YAT |
| `mahant` | 8.2 | 10 | BEN, CAE, CCS, FRI, IEG, LAN, PW, PWG, PWKVN, SCH |
| `mahAn` | 8.3 | 3 | PE, PUI, SKD |
| `mahAnt` | 8.4 | 1 | STC |
| `bfhat` | 8.1 | 14 | ABCH, AP, AP90, BUR, GRA, INM, LRV, MD, MW, MW72, PUI, SHS, SKD, VCP |
| `bfhant` | 8.2 | 8 | BEN, CAE, CCS, FRI, LAN, PW, PWG, STC |
| `bfhAn` | 8.3 | 0 | (no hit) |
| `manas` | 9.1 | 26 | ABCH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, INM, LAN, LRV, MD, MW, MW72, PW, PWG, PWKVN, SCH, SHS, STC, VCP, WIL, YAT |
| `manaH` | 9.2 | 2 | MW, SKD |
| `tejas` | 9.1 | 25 | ABCH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, INM, LAN, LRV, MD, MW, MW72, PW, PWG, SHS, STC, VCP, VEI, WIL, YAT |
| `tejaH` | 9.2 | 6 | AP, AP90, IEG, MW, SKD, STC |
| `payas` | 9.1 | 26 | ABCH, ACPH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, LAN, LRV, MD, MW, MW72, NMMB, PW, PWG, SHS, STC, VCP, VEI, WIL, YAT |
| `payaH` | 9.2 | 2 | MW, SKD |
| `yaSas` | 9.1 | 27 | ABCH, AP, AP90, ARMH, BEN, BHS, BOP, BUR, CAE, CCS, FRI, GRA, IEG, INM, LAN, LRV, MD, MW, MW72, PE, PW, PWG, SHS, STC, VCP, WIL, YAT |
| `yaSaH` | 9.2 | 2 | MW, SKD |
| `Danus` | 9.1 | 23 | ABCH, AP, AP90, BEN, BOP, BUR, CAE, CCS, GRA, INM, LAN, LRV, MD, MW, MW72, PUI, PW, PWG, SHS, STC, VEI, WIL, YAT |
| `DanuH` | 9.2 | 6 | AP, AP90, BHS, MW, SKD, STC |
| `cakzus` | 9.1 | 27 | ABCH, AP, AP90, BEN, BHS, BOP, BUR, CAE, CCS, FRI, GRA, IEG, INM, LAN, LRV, MD, MW, MW72, PE, PW, PWG, SHS, STC, VCP, VEI, WIL, YAT |
| `cakzuH` | 9.2 | 2 | MW, SKD |
| `antar` | 10.1 | 24 | ABCH, AP, BEN, BOP, BUR, CAE, CCS, FRI, GRA, GST, LAN, LRV, MD, MW, MW72, PD, PW, PWG, SHS, SKD, STC, VCP, WIL, YAT |
| `antaH` | 10.2 | 4 | AP, MW, MW72, SKD |
| `punar` | 10.1 | 22 | ACPH, AP, AP90, BEN, BOP, BUR, CAE, CCS, FRI, GRA, LAN, LRV, MD, MW, MW72, PW, PWG, SHS, STC, VCP, WIL, YAT |
| `punaH` | 10.2 | 3 | FRI, MW, SKD |
| `prAtar` | 10.1 | 24 | ABCH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, LAN, LRV, MD, MW, MW72, PW, PWG, SHS, STC, VCP, VEI, WIL, YAT |
| `prAtaH` | 10.2 | 2 | MW, SKD |
| `svar` | 10.1 | 26 | ABCH, AP, AP90, ARMH, BEN, BOP, BUR, CAE, CCS, FRI, GRA, INM, LAN, LRV, MD, MW, MW72, PW, PWG, SHS, SKD, STC, VCP, VEI, WIL, YAT |
| `svaH` | 10.2 | 4 | AP, MW, SKD, STC |

## Cross-check against csl-atlas L0 assignment CSV

- On the L0 35-dictionary fingerprint universe, the live probe reproduces `csl-atlas/data/L0/patel_open_assignments.csv` exactly: no CSV member is missing; 9 dictionary codes outside the L0 fingerprint appear as extra live members: ABCH, ACPH, ARMH, IEG, LAN, NMMB, PD, PE, PWKVN (dictionaries added after 2016 / outside the L0 table).
- csl-atlas's validation covered 23 of Patel's 25 classified dictionaries (IEG and PE are outside the L0 fingerprint table); the hwnorm1 live corpus covers all 25.

## Caveats

- Probe-based: a dictionary not listing any probe lemma is absent from every option, not "no convention" — 6 codes unprobed (ACC, ACSJ, KRM, MCI, PGN, SNP).
- A full pass over all takārānta / sakārānta / rephānta lemmas would sharpen the multi-valued dictionaries beyond these small probe sets (Issue #21 caveat); this harness deliberately reproduces the probe-lemma method only.
- `ṛ-nipātita` (Patel §TODO 2; probes `jAmAtf`, `naptf`, `duhitf`) needs a curated lemma list and stays unprobed.
- Conventions 8–10 are documented and probed only — `sanhw1/hwnorm1c.py` normalization is untouched; any promotion of a standard into the production cascade goes through the usual human gate.

---
_By DeepSeek V4.1 Flash on the opencode-go lane, 26-12-2026._
