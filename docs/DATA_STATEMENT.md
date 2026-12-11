_Created: 03-12-2026 · Last updated: 03-12-2026_

# Data Statement for `hwnorm1` (CDSL Headword Normalization Tables)

Following Bender & Friedman (2018), *Data Statements for Natural Language Processing: Toward Mitigating System Bias and Enabling Better Science*, TACL 6 ([Q18-1041](https://aclanthology.org/Q18-1041/)).

## A. Curation Rationale
`hwnorm1` normalizes orthographic, sandhi-boundary, and citation-form variation across 30+ digitized Sanskrit dictionaries in the Cologne Digital Sanskrit Lexicon (CDSL) so that simple-search entry lookup (`csl-apidev`) resolves spelling variants to a single canonical lookup key (`hwnorm1c.sqlite`). The primary union headword list [`sanhw1/sanhw1.txt`](../sanhw1/sanhw1.txt) ($470,839$ headword-dictionary records) is deterministically mapped to [`sanhw1/hwnorm1c.txt`](../sanhw1/hwnorm1c.txt) ($407,035$ normalized keys) via [`sanhw1/hwnorm1c.py`](../sanhw1/hwnorm1c.py).

## B. Language Variety
- **Language:** Sanskrit (`san`, Devanagari transliterated in **SLP1** ASCII encoding).
- **Register & Domains:** Classical, Vedic, Epic, Buddhist Hybrid Sanskrit (`BHS`), and specialized lexicographical/philosophical terminology (`IEG`, `INM`, `PE`, `PGN`, `PUI`, `VEI`).
- **Metalanguages (Source Dictionaries):** Sanskrit-English (`MW`, `AP`, `AP90`, `WIL`, `SHS`, `PD`, `BEN`, `CAE`, `MD`, `YAT`, `LRV`, `MW72`, `GST`, `LAN`, `BHS`), Sanskrit-German (`PWG`, `PW`, `GRA`, `CCS`, `SCH`, `PWKVN`), Sanskrit-French (`BUR`, `STC`), Sanskrit-Latin (`BOP`), and Sanskrit-Sanskrit (`SKD`, `VCP`, `ARMH`, `ABCH`, `ACPH`, `ACSJ`, `NMMB`).

## C. Speaker / Compiler Demographics
Source headwords derive from 19th- and 20th-century printed Sanskrit lexica compiled by European and Indian lexicographers (1822–1976+, plus 2020s digital editions). No living-speaker demographic metadata is collected; variation reflects historical print-house conventions (e.g., post-`r` consonant gemination in 19th-c. editions vs. simplified orthography after 1900) and citation-form choices (stem vs. nominative singular `-aH`/`-aM`).

## D. Annotator Demographics & Provenance
- Normalization rules in [`sanhw1/hwnorm1c.py`](../sanhw1/hwnorm1c.py) were authored by CDSL maintainers (Dhaval Patel, Jim Funderburk) based on explicit convention tables ([`readme_old.md`](../readme_old.md), [`normalization.pdf`](../normalization.pdf)).
- Candidate rules in [`sanhw1/norm_prototypes.py`](../sanhw1/norm_prototypes.py) are evaluated using silver-standard proxies (cross-dictionary attestation and same-dictionary collision rate). A frozen 400-pair human-adjudicated gold set ([`docs/gold_400_sample.csv`](gold_400_sample.csv), [`docs/GOLD_400_PROTOCOL.md`](GOLD_400_PROTOCOL.md)) is prepared with empty human label columns pending dual-annotator labeling.

## E. Speech Situation / Text Characteristics
- **Unit of representation:** Isolated dictionary headwords (lemmas, inflected citation forms, and *dhātupāṭha* roots), **not** running prose or sentence context.
- **Known artifacts:**
  - `sanhw1.txt` contains 3 non-alphabetic/corrupted entries (` apPala:NMMB`, ` vinetf:NMMB`, `???:IEG`).
  - Partial/incomplete dictionaries (`GST` `a-` only; `PD` `a-` through `aMS-`) skew letter-level coverage.
  - Stage 5 terminal `-aM`/`-aH`/`-uH`/`-iH` stripping in `hwnorm1c.py` introduces a 12.61% same-dictionary collision rate (distinct lemmas or indeclinables sharing a surface stem).

## F. Preprocessing & Transformations
Deterministic regex cascade in [`sanhw1/hwnorm1c.py`](../sanhw1/hwnorm1c.py):
1. Homorganic nasal normalization (`M` + stop $\rightarrow$ class nasal + stop).
2. Post-`r` consonant deduplication (`rxx -> rx`, `rxX -> rX`) and `ttr -> tr`.
3. Terminal `-ant -> -at`.
4. Terminal `-aM/-aH/-uH/-iH` stripping and `cC`/`C` normalization.

## G. Licensing & Maintenance
- Repository license: GPL-3.0 ([`LICENSE`](../LICENSE)).
- Maintenance: Active CDSL `processing-tool` repository; CI runs Python syntax checks and unit tests ([`tests/`](../tests/)) on every push/PR to `main`.

_Dr. Mārcis Gasūns_
