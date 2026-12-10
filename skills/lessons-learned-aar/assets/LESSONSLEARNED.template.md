---
type: log
title: Project Lessons Learned Ledger Template
version: 1.0.0
status: active
tags:
  - lessons-learned
  - template
  - aar
updated: 2026-12-10
---

# Project Lessons Learned

## 1. Operating Protocol

1. Scan Section 2 active rows before starting any phase, repeat task, verification gate, or release.
2. Keep this index at or below 150 total lines, 20 active rows, and 160 characters per summary.
3. Check Section 2 for duplicates before adding a new sequential lesson identifier (ID).
4. Never delete historical rows; mark replaced rules `Superseded` with a `Superseded By` target ID.
5. Present candidate entries for human review before updating permanent rules or shared archives.

## 2. Active Lessons Index

| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |
|---|---|---|---|---|---|---|---|---|

<!-- Example row (use YYYY-MM-DD date; wrap ID in Markdown link when a Level 2 card exists):
| `LL-001` | 2026-12-10 | Phase 1 | Architecture | setup, schema | pre-task | Adopted | None | Validate configuration keys at startup before opening downstream files. |
-->

## 3. Milestone Capture Checklist

| Milestone | Target Gate | Lessons Captured | Date | Notes |
|---|---|---|---|---|
| Phase 1 | Gate 1 | Pending | Pending | Update to Yes or None Observed at phase exit. |

## 4. Archived and Superseded Lessons

Move `Superseded` and `Deprecated` rows here to keep Section 2 clean. If this section grows past the 150-line file limit, move older rows into `./lessons/archive.md`.

| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |
|---|---|---|---|---|---|---|---|---|

## 5. Closeout After Action Review (AAR)

Complete these six sections at closeout from verified lesson rows and project logs. If this AAR pushes the file past 150 lines, move it to `./lessons/AAR-<project-slug>.md` and leave a link here.

- **Executive Summary:** Project name, closeout date, and one-sentence verified outcome.
- **Mission vs. Outcome:** Compare planned objectives against actual results and root causes.
- **Sustain:** Practices that worked well, citing verified `LL-NNN` IDs.
- **Improve:** Friction points or defects, citing verified `LL-NNN` IDs and evidence paths.
- **Permanent Changes Applied:** Templates, checklists, prompts, or skills updated.
- **Open Follow-Ups:** Deferred items with owners and target milestones.
