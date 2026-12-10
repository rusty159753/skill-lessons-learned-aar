---
type: reference
title: Closeout After Action Review and Cross-Project Promotion
version: 1.0.0
status: active
tags:
  - aar
  - closeout
  - promotion
  - sanitization
  - lessons-learned
updated: 2026-12-10
---

# Closeout After Action Review (AAR) and Cross-Project Promotion

## Table of Contents

- [1. Mode 3: Evidence-Based Closeout AAR](#1-mode-3-evidence-based-closeout-aar)
- [2. Standardized Six-Part AAR Structure](#2-standardized-six-part-aar-structure)
- [3. Mode 4: Cross-Project Promotion Gates](#3-mode-4-cross-project-promotion-gates)
- [4. Mandatory Sanitization Checklist](#4-mandatory-sanitization-checklist)
- [5. Bidirectional Traceability](#5-bidirectional-traceability)

## 1. Mode 3: Evidence-Based Closeout AAR

Generate a closeout After Action Review (AAR) when finishing a project, release cycle, or major initiative. Never invent metrics, causes, or dates from unverified chat memory.

1. **Gather verified inputs:** Read Section 2 and Section 4 of `LESSONSLEARNED.md`, linked Level 2 detail cards, milestone checklists, and verified test or release logs.
2. **Choose placement:** Keep the AAR inline inside `## 5. Closeout After Action Review (AAR)` of `LESSONSLEARNED.md` if total lines stay below `150`. Otherwise copy [aar-detail.template.md](../assets/aar-detail.template.md) to `lessons/AAR-<project-slug>.md` and leave a one-line link in Section 5.
3. **Draft for review:** Present the completed AAR to the project owner before marking the project closed.

## 2. Standardized Six-Part AAR Structure

Every closeout AAR MUST include these six sections in order:

| Part | Section Heading | Required Grounded Content |
|---|---|---|
| `1` | **Executive Summary** | Project name, closeout date, and one-sentence verified delivery outcome. |
| `2` | **Mission vs. Outcome** | Table mapping `Planned Objective`, `Actual Result`, and `Variance / Root Cause`. |
| `3` | **Sustain** | Practices that worked well, citing specific `LL-NNN` lesson identifier (ID) entries. |
| `4` | **Improve** | Defects or friction events, citing specific `LL-NNN` IDs and verified evidence paths. |
| `5` | **Permanent Process and Template Changes Applied** | Concrete templates, checklists, prompts, or skills updated during the project. |
| `6` | **Open Follow-Ups** | Unresolved items with assigned owners, target gates, or explicit deferral notes. |

## 3. Mode 4: Cross-Project Promotion Gates

Promote a lesson from a local project ledger to a shared cross-project archive or reusable skill **only** when it passes both the four-part promotion test and the three-part evidence gate. Present the drafted promotion to a human reviewer before writing.

### Four-Part Promotion Test

1. **Generality:** Applies across multiple repositories or workflows, not a single local edge case.
2. **Non-derivability:** Adds practical guidance beyond default tool or language documentation.
3. **Abstraction:** Expresses a transferable principle rather than hardcoded project file paths.
4. **Actionability:** Defines a clear trigger hook and an unambiguous behavior change.

### Three-Part Evidence Gate

1. **Recurrence:** Solves a pattern likely to recur across two or more projects.
2. **Concrete artifact update:** Produces a tangible update to a shared template, checklist, prompt, or skill.
3. **Verified proof:** Carries reproducible evidence such as a passing retest, command output, or closed defect log.

## 4. Mandatory Sanitization Checklist

Run this gate before promoting any rule into a shared archive, public repository, or reusable skill.

1. Remove all personal names, usernames, client or company names, email addresses, and private Uniform Resource Locators (URLs).
2. Replace workstation-specific Windows, macOS, and Linux home-directory paths with relative repository paths or generic placeholders.
3. Strip all Application Programming Interface (API) keys, private key headers, and token prefixes.
4. Confirm zero em dashes (`U+2014`) or en dashes (`U+2013`), and confirm valid relative links.
5. **Optional script check:** Run `python scripts/lessons_tool.py sanitize <path>` to catch generic home paths, email addresses, and secret token prefixes. Pass `--patterns-file <local-file>` stored outside the public repository to scan for workspace-specific names or handles.

## 5. Bidirectional Traceability

Keep cross-project history auditable in both directions:

- **Source project:** Set `Promoted To: <target-archive-path-or-skill-id>` inside the source lesson's Level 2 card (`lessons/LL-NNN-<slug>.md`) or summary note.
- **Destination archive:** Record the generic source project slug and promotion date alongside the promoted rule.
