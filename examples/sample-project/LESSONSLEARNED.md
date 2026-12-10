---
type: log
title: Lessons Learned Ledger for acme-invoice-cli
version: 1.0.0
status: active
tags:
  - lessons-learned
  - aar
  - example
  - cli
updated: 2026-12-10
---

# Lessons Learned: `acme-invoice-cli` (Sample Project)

## 1. Operating Protocol

1. Check Section 2 (`Open` and `Adopted` rows) before starting a phase, verification gate, or release.
2. Open at most 2 or 3 linked Level 2 cards (`./lessons/LL-NNN-*.md`) when you need detailed evidence.
3. Keep each `Rule / Summary` at or under 160 characters with a valid identifier (`ID`) and category.
4. Never delete historical rows; mark outdated rules `Superseded` with a valid `Superseded By` target and move them to Section 4.
5. Keep this file at or under 150 total lines and 20 active rows; split longer evidence and After Action Review (`AAR`) records into `./lessons/`.

## 2. Active Lessons Index

| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |
|---|---|---|---|---|---|---|---|---|
| LL-003 | 2026-11-15 | Phase 2 | Architecture | config, paths, cli | pre-design | Adopted | None | Resolve invoice config via explicit Command-Line Interface (CLI) flag first, then project root, then defaults. |
| [LL-004](./lessons/LL-004-csv-encoding-fallback.md) | 2026-11-18 | Phase 2 | Verification | csv, utf8, bom | pre-verify | Adopted | None | Open Comma-Separated Values (CSV) files with utf-8-sig so Byte Order Mark (BOM) headers never break matching. |
| LL-005 | 2026-11-22 | Phase 3 | Hygiene/Tooling | exit-codes, cli, tests | pre-verify | Adopted | None | Return exit code 2 for malformed input files and verify every exit path in unit tests. |
| LL-006 | 2026-11-28 | Release v1 | Onboarding/UX | help-text, errors, cli | pre-release | Open | None | Include one runnable example command inside every CLI validation error message for better User Experience (UX). |
| LL-007 | 2026-12-02 | Release v1 | Orchestration/Quota | batch, chunking, memory | pre-task | Adopted | None | Process invoice batches in 500-row chunks so large exports never exhaust memory. |

## 3. Milestone Capture Checklist

| Milestone | Target Gate | Lessons Captured | Date | Notes |
|---|---|---|---|---|
| Phase 1: Design | Design Review | Yes (`LL-001`, `LL-002`) | 2026-11-12 | Initial config and batch assumptions recorded. |
| Phase 2: Parser Build | Parser Verification | Yes (`LL-003`, `LL-004`) | 2026-11-18 | `LL-003` superseded `LL-001`; `LL-004` split to Level 2 card. |
| Phase 3: CLI Packaging | Release v1.0 Gate | Yes (`LL-005`, `LL-006`, `LL-007`) | 2026-12-02 | Added exit-code tests, error UX follow-up, and chunked exports. |
| Project Closeout | Release v1.0 AAR | Yes (`AAR-acme-invoice-cli-v1`) | 2026-12-05 | Full six-part AAR saved to `./lessons/`. |

## 4. Archived and Superseded Lessons

| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |
|---|---|---|---|---|---|---|---|---|
| LL-001 | 2026-11-10 | Phase 1 | Architecture | config, paths, env | pre-build | Superseded | LL-003 | Load tax-rate config from the current working directory only. |
| LL-002 | 2026-11-12 | Phase 1 | Hygiene/Tooling | batch, retry, shell | pre-build | Deprecated | None | Wrap batch imports in an external shell retry loop before running the tool. |

## 5. Closeout After Action Review (AAR)

See [AAR-acme-invoice-cli-v1.md](./lessons/AAR-acme-invoice-cli-v1.md) for the complete six-part closeout AAR for `acme-invoice-cli` v1.0.
