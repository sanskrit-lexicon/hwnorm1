# hwnorm1 — ZIS drift report: stale staged/probe artifacts (BUGHUNT M2/M3) + M4 live probe

_Created: 14-12-2026 · Last updated: 14-12-2026_

Scope: GTD row `ZIS` (minted at the H8969 close as its residual) — regenerate the stale
`normalization/hw*` and `proberrors/*` artifacts of
[BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md](../BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md)
findings M2/M3, and settle M4 (`link.php` lower-case dictionary codes) with a live probe.

Method: current corpus `sanhw1/sanhw1.txt` (470,843 headword lines, 470,842 unique) was run
through the maintained pipeline functions (`countlen`, `difflister`, the `main()` 41violation
loop, `anu()` for SKD/MW) in a throwaway sandbox, and the outputs were set-compared against the
committed files. No committed file was modified for the measurement. Pipeline runtime ≈25 s.

## M2 — `normalization/hw1.txt`…`hw5.txt` frozen at 2015-12-11 (`5d563b7`)

`countlen()` and `difflister()` still exist in `hwnorm1.py` but `main()` does not call them
(the pre-port `main()` had them commented out as well — the docs went stale first, the code
followed). Regenerated vs committed:

| file | committed rows | regenerated rows | only committed (ghosts) | only regenerated (new) |
|---|---|---|---|---|
| hw1.txt | 434,831 | 470,843 | 7,267 | 43,278 |
| hw2.txt | 424,503 | 451,709 | 7,224 | 34,430 |
| hw3.txt | 420,586 | 447,137 | 7,215 | 33,766 |
| hw4.txt | 418,302 | 444,788 | 7,215 | 33,701 |
| hw5.txt | 389,842 | 397,658 | 9,731 | 17,547 |
| hw1minushw2.txt | 88,612 | 94,170 | 1,052 | 6,610 |
| hw2minushw3.txt | 5,887 | 5,957 | 47 | 117 |
| hw3minushw4.txt | 2,676 | 2,736 | 41 | 101 |
| hw4minushw5.txt | 33,592 | 50,638 | 847 | 17,893 |

`normalization/examine4.txt` (2,456 rows, 2015-12-02) has **no call site** for `exam()` in any
maintained code (checked current `hwnorm1.py` and the pre-port version) — it cannot be
regenerated without inventing call semantics, so it is left untouched and flagged here for a
separate retire-or-rewire decision.

## M3 — `proberrors/41violation.txt` frozen at 2015-12-17 (`4215ab0`), HTML out of sync

| artifact | committed | regenerated / current | drift |
|---|---|---|---|
| `41violation.txt` | 1,020 rows | 1,851 rows | 660 common · 360 committed-only · 1,191 new-only |
| `41violation.txt.html` | 3 rows (2015-11-24) | — | near-empty stub under the correct name |
| `41vilolation.txt.html` (typo filename) | 1,022 rows (2015-12-13) | — | the de-facto 41 HTML, with **lower-case broken links** (`skdScan`, `dict=skd`) |
| `14violation.txt.html` | 0 rows | no source `.txt` exists | orphan |
| `11violation.txt.html` / `13violation.txt.html` | 11 / 298 rows | source txts have 2 / 279 rows | HTML and TXT already disagree with each other |
| `proberrors/anunwords.txt` | **absent from the repo** | `proberrors.py` would create it from `conv1/*_anunwords.txt` | output of the documented driver was never committed (or was removed as empty in `6498386`) |

Other `proberrors/*.txt` lists (`11/12/13/21/61/62violation`, `rxx.txt`, `12submission`) are
2015-11/12 files whose only writer is the legacy fork `dhaval/hwnorm1.py`; the maintained
`hwnorm1.py` emits only `41violation.txt`. Their **content** is therefore not regenerable by
maintained code — only their HTML rendering (via `link.php`, per `hwnorm1.sh`) is refreshed,
and the drift report flags them as legacy-content lists. Same for the `conv2/` inputs of
`duplicationstats.py` (`rxx.txt`, `21violation.txt`): not regenerable here, stats already
regenerated in H8969 from those inputs.

`conv1/*` (inputs to `proberrors.py`, last touched 2015-11-21) drift is small where sampled:
SKD subsets move by ≤89 rows, MW by ≤115 rows (e.g. `MW_anunwords` identical at 384 rows).
`anu()` is likewise unwired in current `main()`. Note `proberrors.py` currently crashes on the
committed `conv1/` tree because some dictionaries have no `*_anunwords.txt` file.

## M4 — `link.php` dictionary-code case: live verdict (14-12-2026)

Probed against `https://www.sanskrit-lexicon.uni-koeln.de` with the committed sample row
(`SKD`, key `aMsraM`):

| URL form | result |
|---|---|
| `…/scans/SKDScan/2013/web/webtc/indexcaller.php?key=aMsraM…` | **301 → 200** (lands on `…/scans/SKDScan/2020/web/…`) |
| `…/scans/skdScan/2013/web/webtc/indexcaller.php?key=aMsraM…` | **404** |
| `…/scans/awork/apidev/servepdf.php?dict=SKD&key=aMsraM` | 404 |
| `…/scans/awork/apidev/servepdf.php?dict=skd&key=aMsraM` | 404 |

Verdict: the scans-path case bug is **real and live** — lower-case dictionary codes 404,
upper-case works. `link.php` must upper-case the dictionary code (matching the
`Cologne_hrefyear()` lookup it already does). Separately, `servepdf.php` currently 404s in
**both** cases, so the PDF link target itself is dead independently of case — that endpoint
needs its Cologne-side owners, not a case fix here; it is carried as a residual of this work.

## Regeneration plan (executed with this report)

1. `hwnorm1.py` `main()`: wire back the documented pipeline — `anu()` per convention-1
   dictionary, the 41violation loop, `countlen()`, `difflister()` — so the docs
   (`README.md`, `normalization/readme.md`, `hwnorm1.sh`) are true again.
2. `proberrors.py`: skip dictionaries whose `conv1/*_anunwords.txt` input is absent instead
   of crashing (the committed `conv1/` tree has such gaps after empty outputs are pruned).
3. `link.php`: upper-case the dictionary code before building URLs.
4. Run the documented driver in a claimed worktree off `origin/main`:
   `python3 hwnorm1.py sanhw1/sanhw1.txt`, then `python3 proberrors.py`, then the
   `link.php` loop over `proberrors/*.txt`; prune zero-byte `conv1/` outputs.
5. Remove the two superseded HTML artifacts (`41vilolation.txt.html` typo duplicate,
   `14violation.txt.html` 0-row orphan); git history preserves both.
6. Verify: regenerated `hw1` set equals the corpus headword set; every regenerated HTML row
   count equals its TXT row count and carries upper-case codes; test suite green with new
   regression tests pinning the wiring, the skip-missing behavior, and the `link.php` case.

## Execution addendum (14-12-2026, same pass)

Executed exactly as planned above. Verified after regeneration:

- `normalization/hw1.txt` as a set equals the corpus headword set (470,843 rows with the
  corpus’s one duplicate headword line; 470,842 unique). Stage counts match the sandbox
  measurement exactly (hw2 451,709 · hw3 447,137 · hw4 444,788 · hw5 397,658).
- `proberrors/41violation.txt`: 1,851 rows. `proberrors/anunwords.txt` created fresh (35 rows;
  2 dictionaries skipped for absent `conv1` inputs after empty-output pruning).
- HTML/TXT row parity holds for all 9 rendered lists (incl. the newly rendered
  `12submission.txt.html`), and **no generated HTML contains a lower-case dictionary code**
  (`scans/<lower>Scan`, `dict=<lower>` grep: zero hits).
- `anunwords.txt` deliberately gets **no HTML**: its lines are word-first
  (`word:DICT`), which `link.php`’s dict-first format cannot render.
- Deleted as superseded: `proberrors/41vilolation.txt.html` (typo duplicate holding the
  stale broken-link 41 list) and `proberrors/14violation.txt.html` (0-row orphan).
  9 zero-byte `conv1/` outputs were pruned instead of committed.
- `servepdf.php` 404ing in both cases remains a residual for the Cologne apidev owners
  (filed at the H8972 close); the `link.php` case fix itself is live-verified above.

## ZIX addendum (14-12-2026, GTD `ZIX` execution)

The servepdf residual was chased to ground via the csl-apidev contract
(`doc/servepdf.md`, `servepdfClass.php`, `parm.php` in sanskrit-lexicon/csl-apidev):

- The endpoint is **not dead**: it answers `servepdf ERROR: page 0000 not found in SKD`
  when its key lookup finds no page. Contract: `dict` + `page`, or `dict` + `key` +
  `input`. Without `input`, the server decodes the key as **hk** (`parm.php`:
  `filterin0` defaults to `'hk'`), so SLP1 keys are mis-decoded — keys whose letters
  coincide in hk/slp1 (e.g. `rAma`) happen to resolve anyway, which masked the bug.
- Live probes (pre-throttle window): `dict=MW&key=rAma` → 200 with and without
  `input=slp1`; `dict=mw&page=1234` → 200. `dict=SKD&key=aMsraM` and
  `dict=SKD&key=rAma` → 404 `page 0000 not found in SKD` **even with** `input=slp1` —
  the SKD getword key lookup itself finds no page server-side (csl-apidev side).
- Fix in `link.php` `pdflink()`: send the documented `dict + key + input=slp1` form;
  all 9 proberrors HTML files re-rendered (27,160 servepdf URLs, every one now carrying
  `input=slp1`; row parity unchanged). The server then rate-limited this box (429) during
  follow-up probes, so the with/without-input pair on an SLP1-specific key (`aMSIkf`)
  is recorded as static-contract evidence (hk default) rather than a live pair.
- Residual split: SKD servepdf key lookup returning page-0000 is filed as
  [sanskrit-lexicon/csl-apidev#229](https://github.com/sanskrit-lexicon/csl-apidev/issues/229)
  with the probe table; it cannot be fixed from hwnorm1 (the lookup runs against
  server-side dictionary indexes).

_Dr. Mārcis Gasūns_
