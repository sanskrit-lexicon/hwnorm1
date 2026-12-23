# Changelog

## [Unreleased]
<!-- entries land in changelog_queue/ -- appended via tools/changelog_queue_consume.py, consumed by cut_release.py at release-cut (H3355); direct bullets here are hook-blocked -->

## [0.1.1] - 2026-12-23

- **trivial debt (BUGHUNT 05.12.2026 L1-L7):** closed all seven LOW findings — HW2 malformed-line errors, proberrors.py re-run duplication, duplicationstats.py dict-code parse (M1) + per-dictionary denominators (stats regenerated), Python-2 print leftovers, dead base_groups accumulation, hwnorm1.py input-path argument + located malformed-line errors, stale sanhw2.py readme note. 10 new regression tests (28/28 total).
- **GTD ZIS / BUGHUNT M2+M3+M4 (H8972):** regenerated the stale staged/probe artifacts from the current corpus after a drift report (hw1 +43,278 new / 7,267 ghost headwords vs the 2015 files; 41violation 1,020→1,851 rows) — restored anu()/countlen()/difflister() wiring in hwnorm1.py main, skip-missing inputs in proberrors.py, upper-case dict codes in link.php (live-probed SKDScan 301/200 vs skdScan 404); all proberrors HTML re-rendered with row parity, two superseded HTML files removed. servepdf.php 404s in both cases (residual).
- **GTD ZIX / servepdf (H8978):** link.php pdflink() now sends the documented dict+key+input=slp1 contract form — without input= the server decoded SLP1 keys as hk (parm.php default), masked only where hk/slp1 coincide. All 27,160 servepdf URLs in proberrors HTML re-rendered with input=slp1. SKD key lookups still return page-0000 server-side — filed sanskrit-lexicon/csl-apidev#229.
- **H9338 non-SLP1 pass-through invariant + regex-hygiene lint:** two new tests pin the dots/non-SLP1 key lifecycle of `sanhw1/hwnorm1c.py` — the non-SLP1 character multiset of `sanhw1/hwnorm1c.txt` must equal that of `sanhw1/sanhw1.txt` and every non-SLP1 char of every headword must pass `normalize_key()` verbatim (order preserved; all 470,843 headwords checked), and no compiled regex in `hwnorm1c.py` may carry an unconstrained dot outside a character class (negative control: a scratch `r'r(..)'` trips the lint; `_RE_RXX_ASP` `r'r(.)(.)'` is allowlisted as dot-safe via the `rxX_helper` table). `normalize_key()` semantics untouched, `hwnorm1c.txt` untouched (33/33 tests green).
## [0.1.0] - 2026-12-14
### Fixed

- **hwnorm1c:** post-`r` duplication collapsed duplicated *vowels and punctuation*, not just
  consonants, silently corrupting normalized keys (`candraagra` → `candragra`, `Aptor..` →
  `Aptor.`) and falsely merging the distinct headwords `fjraaSva` / `fjraSva`. Group 2 of
  `_RE_RXX` is now restricted to the SLP1 consonant set; regression test added and the shipped
  `sanhw1/hwnorm1c.txt` regenerated (41 lines: 19 corrected headwords + the un-merged pair).
  See [BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md) finding H1.
- **Nightly bug hunt (05.12.2026):** 1 HIGH fixed, 4 MEDIUM and 7 LOW reported — report at
  [BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md).

_Dr. Mārcis Gasūns_
