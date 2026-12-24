_Created: 03-12-2026 · Last updated: 24-12-2026_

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

### Key grammar (non-SLP1 pass-through)

Normalized keys are SLP1, **plus verbatim pass-through of non-SLP1 characters**:
`normalize_key()` preserves every character outside the SLP1 alphabet in order
and unchanged — no stripping, no rewriting (MG ruling 23-12-2026, option (a)
*preserve*; identical to the as-shipped post-[H1] behavior, where the post-`r`
duplication regex no longer eats abbreviation dots — see
[`BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md`](../BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md)).
Since v0.1.1 this is pinned as an invariant test (H9338): the non-SLP1 character
multiset of `hwnorm1c.txt` must equal that of `sanhw1.txt`, and every non-SLP1
character of every headword must pass `normalize_key()` verbatim.

Live census of the non-SLP1 characters in the keys of
[`sanhw1/sanhw1.txt`](../sanhw1/sanhw1.txt), 23-12-2026 (470,843 rows):

| Character | Keys (headwords) | Examples |
|---|---|---|
| `.` dot | 2 | `Aptor..`, `cOs.` (both `FRI`) |
| `\|` pipe | 33 | `ajamI\|a`, `ArA\|i` |
| `~` tilde | 14 | `U~`, `ka~yya` |
| avagraha `'` (U+0027) | 2 | `naBo'mbupa`, `sroto'Yjana` |
| `V` | 2 | `IV`, `asaMBAVitopamA` |
| `_` underscore | 2 | `rASi_udaya`, `savitf_pAripArSvaka` |
| leading space | 2 | `apPala`, `vinetf` (leading space) |
| `???` | 1 | `???` (`IEG`) |
| ring above `˚` (U+02DA) | 1 | `durb˚` |
| `,` comma | 1 | `SEla,SElI` |

Generating one-liner (re-runnable against `origin/main`):

```bash
python3 -c "
hw=[l.split(':',1)[0] for l in open('sanhw1/sanhw1.txt',encoding='utf-8') if ':' in l]
tests=[('dot',chr(46),lambda w:chr(46) in w),('pipe',chr(124),lambda w:chr(124) in w),('tilde',chr(126),lambda w:chr(126) in w),('avagraha',chr(39),lambda w:chr(39) in w),('V',chr(86),lambda w:chr(86) in w),('underscore',chr(95),lambda w:chr(95) in w),('leading-space','^sp',lambda w:w[:1]==' '),('???','???',lambda w:w=='???'),('ring-above',chr(0x2da),lambda w:chr(0x2da) in w),('comma',chr(44),lambda w:chr(44) in w)]
for lbl,ch,f in tests: print(f'{lbl:14s} {ch!r:8s}', sum(1 for w in hw if f(w)))
"
```

**Corpus-generation divergence** (reconciliation tracked separately, H9340):
the `hwnorm1` generation of `sanhw1.txt` (470,843 rows; 1,461 rows whose
primary dictionary code is `FRI` — `awk -F: '$2 ~ /^FRI/' sanhw1/sanhw1.txt |
wc -l` — including the dotted keys `Aptor..` and `cOs.`) diverges from the
[`CORRECTIONS`](https://github.com/sanskrit-lexicon/CORRECTIONS) copy of
`sanhw1.txt` (431,510 rows, 0 `FRI`). Sibling guard work: H9338 (shipped
v0.1.1).

## G. Licensing & Maintenance
- Repository license: GPL-3.0 ([`LICENSE`](../LICENSE)).
- Maintenance: Active CDSL `processing-tool` repository; CI runs Python syntax checks and unit tests ([`tests/`](../tests/)) on every push/PR to `main`.

_Dr. Mārcis Gasūns_
