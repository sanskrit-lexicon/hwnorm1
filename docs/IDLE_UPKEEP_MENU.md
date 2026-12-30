# Idle upkeep menu — what can always be done to keep hwnorm1 updated

_Created: 28-12-2026 · Last updated: 30-12-2026_

_Dr. Mārcis Gasūns_

When nothing specific is queued, this menu is always valid: every item is
safe, reversible, and keeps the repository's «code is updated» state true.
Items are ordered by value-per-minute. All commands below were probed live
on 28-12-2026 (pytest 91 collected, `ruff check .` green, `v0.1.1` latest
tag, 6 unconsumed queue entries, dependabot run green same morning).

## The updated state (baseline to restore, not a goal to chase)

- local `main` == `origin/main`, working tree clean
- CI + Semgrep + Changelog lint green on
  [`main`](https://github.com/sanskrit-lexicon/hwnorm1/actions)
- `python3 -m pytest -q` green (91 tests as of 28-12-2026)
- `ruff check .` green (CI pins `ruff==0.17.1` and, since H9452, `ruff.toml`
  states the rule set explicitly — `E4/E7/E9/F` plus
  `B/UP/I/RUF/FLY/SIM/FURB/PLW/EXE`; `E402` ignored on purpose — so neither the
  linter version nor the rule set can drift silently)
- changelog released — no unconsumed
  [changelog_queue/](https://github.com/sanskrit-lexicon/hwnorm1/tree/main/changelog_queue)
  entries older than the latest tag
- every open issue carries one type + one severity label + one milestone
  (per the [tooling runbook](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/runbook/cologne-tooling-runbook.md))

## The menu (always doable, in value order)

1. **Sync + verify locally (~1 min).**
   `git fetch origin && git status -sb`, then
   `python3 -m pytest -q` and `ruff check .`.
   Anything red *is* the next task — fixing a red gate always outranks new work.
2. **Cut the release from the changelog queue.** Consume
   [changelog_queue/](https://github.com/sanskrit-lexicon/hwnorm1/tree/main/changelog_queue)
   into [CHANGELOG.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/CHANGELOG.md)
   (entries land via the queue, consumed at release-cut — H3355), tag, push.
   Between releases this is the single highest-value idle item; on 30-12-2026
   `v0.2.0` consumed ten entries and left the queue empty. Releases are
   PR-gated — see "Releases are PR-gated" in
   [`CLAUDE.md`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/CLAUDE.md).
3. **Upstream corpus drift check — the real «keep the data code updated».**
   Compare the current `csl-orig` `sanhw1.txt` against the committed copy;
   if drifted, write the drift report *first*, then regenerate the staged
   artifacts from the current corpus with the 14-12-2026 ZIS recipe (see
   [docs/HWNORM1_ZIS_DRIFT_REPORT_14-12-2026.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWNORM1_ZIS_DRIFT_REPORT_14-12-2026.md)).
   Regeneration lands as a PR with row-parity proof, never a silent overwrite.
4. **Dependency + CI babysit.** `gh run list --limit 5` — Dependabot
   (github-actions ecosystem, weekly Monday) already auto-merges green bumps;
   confirm the latest run is green and no PR is stuck red.
5. **Backlog pick.** Twelve open issues (all labeled, all
   `domain:normalization`) plus the ranked queue in
   [docs/HWNORM1_RESEARCH_AGENDA.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/docs/HWNORM1_RESEARCH_AGENDA.md).
   Research-agenda hypotheses (`/acl-uplift` shape: hypothesis → probe →
   results doc → tests) are the meaty default; label/milestone triage is the
   light one.
6. **Docs truth pass.** README «Last updated» dates, dead links, derived-doc
   drift — the `/md-hygiene` sweep shape; cheap and keeps future sessions honest.

## Never do while idle

- **Promote a normalization rule into
  [`sanhw1/hwnorm1c.py`](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/sanhw1/hwnorm1c.py)** —
  every rule promotion stands behind the human annotation gate (see the
  spot-check row in [.ai_state.md](https://github.com/sanskrit-lexicon/hwnorm1/blob/main/.ai_state.md)).
  Prototypes, probes and harm metrics are exactly what idle time *is* for;
  promotion is not.
- **Touch `sanhw1/hwnorm1c.txt` / corpus-derived data** without a drift
  report + byte-parity proof (two-gates rule, H825).
- **Anything parked as `@DECIDE` / `MG @DO`** — human-only rows; an idle
  session may *prepare* a brief for them, never decide them.
