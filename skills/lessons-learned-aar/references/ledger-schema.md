---
type: reference
title: Two-Level Lessons Ledger Schema
version: 1.0.0
status: active
tags:
  - schema
  - lessons-learned
  - progressive-disclosure
  - markdown
updated: 2026-12-10
---

# Two-Level Lessons Ledger Schema

## Table of Contents

- [1. Two-Level Architecture](#1-two-level-architecture)
- [2. Level 1 Section Order](#2-level-1-section-order)
- [3. Canonical Nine-Column Table](#3-canonical-nine-column-table)
- [4. Categories, Triggers, and Statuses](#4-categories-triggers-and-statuses)
- [5. Level 2 Split and Archive Rules](#5-level-2-split-and-archive-rules)

## 1. Two-Level Architecture

This schema separates fast index scanning from detailed failure evidence. Keep `LESSONSLEARNED.md` at the project root as a compact Level 1 index. Place long traces, code examples, and full closeout reviews inside Level 2 files under `lessons/`.

- **Level 1 hard caps:** Keep `LESSONSLEARNED.md` at or below `150` total lines, `20` active rows, and `160` characters per `Rule / Summary` cell.
- **Level 2 storage:** Copy templates from [LESSONSLEARNED.template.md](../assets/LESSONSLEARNED.template.md), [lesson-detail.template.md](../assets/lesson-detail.template.md), and [aar-detail.template.md](../assets/aar-detail.template.md).

## 2. Level 1 Section Order

Place active rules near the top of `LESSONSLEARNED.md` so agents never miss them in the middle of a long log.

1. **Open Knowledge Format (OKF) Frontmatter:** Include `type: log`, `title`, `version`, `status`, `tags`, and `updated` in YAML Ain't Markup Language (YAML) format.
2. **`## 1. Operating Protocol`:** Five concise rules in `12` lines or fewer.
3. **`## 2. Active Lessons Index`:** Canonical nine-column table holding only `Open` and `Adopted` rows.
4. **`## 3. Milestone Capture Checklist`:** Five-column table (`Milestone`, `Target Gate`, `Lessons Captured`, `Date`, `Notes`).
5. **`## 4. Archived and Superseded Lessons`:** Table holding `Superseded` and `Deprecated` rows, or a link to `lessons/archive.md`.
6. **`## 5. Closeout After Action Review (AAR)`:** Inline six-part summary when total lines stay under `150`, or a link to `lessons/AAR-<project-slug>.md`.

## 3. Canonical Nine-Column Table

Every active and archived lesson table MUST use these exact nine column headers in order:

```markdown
| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |
|---|---|---|---|---|---|---|---|---|
```

| Column | Required Format and Validation Rule |
|---|---|
| `ID` | Sequential lesson identifier (ID) (`LL-001`, `LL-002`, and higher). Wrap as `[LL-NNN](./lessons/LL-NNN-<slug>.md)` when a Level 2 card exists. Never reuse an ID. |
| `Date` | International Organization for Standardization 8601 (`ISO-8601`) calendar date (`YYYY-MM-DD`). |
| `Milestone` | Short phase, sprint, or release label (`Phase 1`, `Build v1.2`, or `Release Gate`). |
| `Category` | Exactly one of the five standardized categories in Section 4. |
| `Tags` | Two to four lowercase hyphenated keywords separated by commas (`csv, utf8, bom`). |
| `Trigger` | Exactly one standardized hook from Section 4. |
| `Status` | Exactly one of `Open`, `Adopted`, `Superseded`, or `Deprecated`. |
| `Superseded By` | `None` for active or deprecated rows; MUST name the replacing `LL-NNN` ID when `Status` is `Superseded`. |
| `Rule / Summary` | One action-oriented sentence (`<= 160` characters) telling future agents what to do or avoid. |

## 4. Categories, Triggers, and Statuses

| Field | Allowed Values | Mapping Guidance |
|---|---|---|
| **Categories (5)** | `Architecture`, `Verification`, `Hygiene/Tooling`, `Orchestration/Quota`, `Onboarding/UX` | `UX` stands for User Experience. Map general workflow friction to `Orchestration/Quota` or `Hygiene/Tooling`, and documentation clarity to `Onboarding/UX`. |
| **Triggers (7)** | `pre-task`, `pre-design`, `pre-build`, `pre-verify`, `pre-release`, `post-fail`, `session-end` | Choose the exact moment when a future agent needs the rule. |
| **Statuses (4)** | `Open`, `Adopted`, `Superseded`, `Deprecated` | `Open` needs review or enforcement; `Adopted` is active practice; `Superseded` points to a replacement; `Deprecated` is retired without replacement. |

## 5. Level 2 Split and Archive Rules

Split details into `lessons/` immediately when any threshold triggers:

1. `LESSONSLEARNED.md` exceeds `150` total lines.
2. Section 2 holds more than `20` active rows.
3. Evidence, root cause analysis, or code samples exceed `160` characters.
4. Closeout AAR prose pushes `LESSONSLEARNED.md` past `150` lines.

- **Detail card (`lessons/LL-NNN-<short-slug>.md`):** Use `type: reference` OKF frontmatter with `Metadata`, `Context`, `Verified Evidence`, `Root Cause`, `Actionable Rule`, and `Promotion Record`.
- **Closeout AAR (`lessons/AAR-<project-slug>.md`):** Use `type: log` OKF frontmatter with all six AAR sections.
- **Overflow archive (`lessons/archive.md`):** Use `type: log` OKF frontmatter. Move older `Superseded` and `Deprecated` rows from Section 4 when total lines approach `150`. Never delete old `LL-NNN` entries from history.
