_Created: 15-05-2026 · Last updated: 30-12-2026_

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**hwnorm1** is a Sanskrit Lexicon **processing-tool** repository — part of the Cologne Digital Sanskrit Lexicon (CDSL) infrastructure.

## Repo Category

`processing-tool` — see the [tooling runbook](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/runbook/cologne-tooling-runbook.md) for category-specific conventions.

## GitHub Issue Conventions

This repository uses the **Cologne tooling-repo taxonomy**. All issues must have:
- **Exactly one type label** (9 options)
- **Exactly one severity label** (4 levels)
- **One milestone** (5 options)

### Type Labels
- `bug` — Code defect (wrong output, broken contract)
- `feature` — Net-new capability
- `enhancement` — Improvement to existing capability
- `performance` — Speed, memory, throughput optimization
- `tech-debt` — Refactoring, cleanup, dependency updates
- `security` — CVE, auth issue, credential exposure
- `documentation` — Prose docs, API docs, comments
- `infrastructure` — CI/CD, deploy, data pipelines, build tooling
- `question` — Research, proposals, open discussions

### Severity Labels
- `trivial` — Cosmetic, < 1 hour
- `minor` — Single function/component
- `major` — Multiple files, design decision
- `critical` — Blocks users, data loss/security CVE

### Milestones
- **API Stability** — performance, security, regressions
- **User Experience** — bugs, features, enhancements
- **Data Quality** — data-pipeline issues, integrity
- **Developer Experience** — tech-debt, infrastructure, docs
- **Community** — questions, proposals, discussions

## Releases are PR-gated

Cut a release in three steps, never in one:

1. Promote on a `release-vX.Y.Z` branch and land it by PR (`/cut-release`:
   `--apply`, no `--tag`).
2. `git fetch origin`, fast-forward `main`, and tag the **merge commit**. Before
   `git tag`, assert that `git rev-parse HEAD` equals the PR's merge SHA — make
   the assertion abort the command. On 30-12-2026 (PR #65) a quiet fetch that
   did not advance `main` put `v0.2.0` on the pre-release commit; it was
   corrected within a minute, but only because the error was caught at once.
3. `gh release create` with the `## [X.Y.Z]` section as notes, then
   `cut_release.py . --verify-tag X.Y.Z`.

The repository's only webhook is Zenodo (`release` events): a wrong tag is
announced the moment its release is published.

## Cross-Repo Coordination

The org-level project [Tooling Roadmap](https://github.com/orgs/sanskrit-lexicon/projects/9) tracks tool work across all repositories.

_Dr. Mārcis Gasūns_
