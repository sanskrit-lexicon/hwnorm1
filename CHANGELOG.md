# Changelog

## [Unreleased]
<!-- entries land in changelog_queue/ -- appended via tools/changelog_queue_consume.py, consumed by cut_release.py at release-cut (H3355); direct bullets here are hook-blocked -->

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
