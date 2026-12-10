---
type: reference
title: Retrieval, Capture, Deduplication, and Staleness Workflows
version: 1.0.0
status: active
tags:
  - workflows
  - retrieval
  - capture
  - deduplication
  - lessons-learned
updated: 2026-12-10
---

# Retrieval, Capture, Deduplication, and Staleness Workflows

## Table of Contents

- [1. Mode 1: Pre-Task Retrieval](#1-mode-1-pre-task-retrieval)
- [2. Mode 2: Milestone and Friction Capture](#2-mode-2-milestone-and-friction-capture)
- [3. Pre-Append Deduplication](#3-pre-append-deduplication)
- [4. Append-Only Superseding and Human Gate](#4-append-only-superseding-and-human-gate)
- [5. Ninety-Day Staleness Triage](#5-ninety-day-staleness-triage)

## 1. Mode 1: Pre-Task Retrieval

Run retrieval before starting a phase, repeat task, verification gate, or release. Pure Markdown lookup works in every environment with zero scripts.

1. **Read Section 2 only:** Scan `## 2. Active Lessons Index` in `LESSONSLEARNED.md`. Ignore Section 4 (`Archived and Superseded Lessons`) and closed After Action Review (AAR) prose.
2. **Filter active rows:** Match `Status` (`Open` or `Adopted`) and filter by `Trigger`, `Category`, or `Tags`.
3. **Optional search tools:**
   - Python helper: run `python scripts/lessons_tool.py search LESSONSLEARNED.md --trigger pre-verify`.
   - Native command fallback: run ripgrep (`rg "pre-verify" LESSONSLEARNED.md`) or PowerShell `Select-String -Pattern "pre-verify" -Path LESSONSLEARNED.md`.
4. **Bound Level 2 reads:** Apply one-line summaries directly. Open **at most two to three** linked Level 2 cards (`lessons/LL-NNN-*.md`) when implementation steps or failure traces are needed.
5. **Prove application:** Cite applied lesson identifier (`LL-NNN`) codes in your task plan, pull request summary, or verification notes.

## 2. Mode 2: Milestone and Friction Capture

Capture lessons at planned milestone gates and immediately after unexpected friction.

| Capture Event | Trigger Source | Required Action |
|---|---|---|
| **Planned Milestone Gate** | Phase exit, sprint review, or release tag | Capture verified lessons or update Section 3 `Milestone Capture Checklist` from `Pending` to `Yes` or `None Observed`. |
| **Verification Failure** | Failed test, broken build, or auditor rejection | Record root cause, failing check output, and preventive rule under `Verification` or `Hygiene/Tooling`. |
| **Workflow or Tool Friction** | Repeated tool errors, context resets, or model switches | Record concrete mitigation under `Orchestration/Quota` or `Onboarding/UX` (User Experience). |

Verify every claim against actual file paths, command exit codes, or test logs before drafting a row. Never log unverified guesses from memory.

## 3. Pre-Append Deduplication

Check for overlap before assigning a new sequential `LL-NNN` identifier (ID).

1. **Markdown scan:** Filter Section 2 active rows matching the same `Category` or any shared keyword in `Tags`.
2. **Optional script check:** Run `python scripts/lessons_tool.py dedupe LESSONSLEARNED.md --summary "<candidate>" --category <Category>`. The helper flags potential duplicates when combined similarity reaches `0.65` or higher (exit code `1`).
3. **Merge instead of duplicating:** If an `Adopted` lesson already addresses the same root cause, append the new date and evidence to that lesson's Level 2 card instead of creating a redundant row.

## 4. Append-Only Superseding and Human Gate

Never erase or silently overwrite historical rows in `LESSONSLEARNED.md`.

1. **Draft-before-write gate:** Present candidate `LL-NNN` rows, target categories, and verified evidence paths to the user or maintainer before altering permanent workspace rules or shared archives.
2. **Append first:** Add the new replacing `LL-NNN` row to Section 2 with `Status` set to `Adopted` and `Superseded By` set to `None`.
3. **Supersede second:** Update the replaced row's `Status` to `Superseded` and set `Superseded By` to the new `LL-NNN` ID.
4. **Archive the old row:** Move the `Superseded` row out of Section 2 into Section 4 (or `lessons/archive.md` if Section 4 exceeds the file line budget).

## 5. Ninety-Day Staleness Triage

Run staleness checks on session resume, during weekly reviews, or with `python scripts/lessons_tool.py lint LESSONSLEARNED.md --stale-days 90`.

- Flag every `Open` row in Section 2 whose `Date` is more than `90` days old.
- Present each stale item to the owner and choose one outcome:
  - **Adopt:** Confirm the rule is active practice and change `Status` to `Adopted`.
  - **Supersede:** Append a newer `LL-NNN` replacement and mark the old row `Superseded`.
  - **Deprecate:** Move obsolete rules to Section 4 with `Status` set to `Deprecated` and `Superseded By` set to `None`.
