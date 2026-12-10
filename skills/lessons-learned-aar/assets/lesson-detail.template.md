---
type: reference
title: Lesson Detail Card Template
version: 1.0.0
status: active
tags:
  - lessons-learned
  - template
  - detail-card
updated: 2026-12-10
---

# `LL-NNN`: Short Actionable Title

Copy this file to `./lessons/LL-NNN-<short-slug>.md` and link it from `../LESSONSLEARNED.md`.

## Metadata

| Field | Value |
|---|---|
| Lesson Identifier (ID) | `LL-NNN` |
| Date | `YYYY-MM-DD` |
| Milestone | `Phase or Release` |
| Category | `Architecture | Verification | Hygiene/Tooling | Orchestration/Quota | Onboarding/UX` |
| Tags | `keyword-one, keyword-two` |
| Trigger | `pre-task | pre-design | pre-build | pre-verify | pre-release | post-fail | session-end` |
| Status | `Open | Adopted | Superseded | Deprecated` |
| Superseded By | `None` or replacing `LL-NNN` |

Note: `UX` stands for User Experience.

## Context

State what task, build step, or workflow was running when this lesson appeared.

## Verified Evidence

Cite exact file paths, test commands, or log excerpts that prove the finding. Never paste private credentials or personal home paths.

## Root Cause

Explain why the defect, friction, or success occurred in concrete technical or process terms.

## Actionable Rule

Write one clear rule telling future agents what to do or avoid when the trigger fires.

## Promotion Record

- **Promoted To:** `None` (update to target archive path or shared skill ID after passing promotion gates).
- **Review Date:** `YYYY-MM-DD`
