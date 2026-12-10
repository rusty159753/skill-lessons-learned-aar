---
type: log
title: Closeout After Action Review for acme-invoice-cli v1.0
version: 1.0.0
status: active
tags:
  - aar
  - closeout
  - lessons-learned
  - example
updated: 2026-12-10
---

# Closeout After Action Review (AAR): `acme-invoice-cli` v1.0

## 1. Executive Summary

- **Project:** `acme-invoice-cli` (v1.0 release)
- **Closeout Date:** `2026-12-05`
- **Ledger Reference:** [LESSONSLEARNED.md](../LESSONSLEARNED.md)
- **Verified Outcome:** The team shipped `acme-invoice-cli` v1.0 with deterministic exit codes, Byte Order Mark (`BOM`) safe Comma-Separated Values (`CSV`) parsing, and chunked batch processing, while leaving one open User Experience (`UX`) follow-up for Release v1.1.

## 2. Mission vs. Outcome

| Planned Objective | Actual Result | Variance / Root Cause |
|---|---|---|
| Resolve invoice tax config reliably across environments | Delivered explicit flag, project root, and default precedence (`LL-003`) | Initial working-directory rule (`LL-001`) broke scheduled jobs executed from outside the project folder. |
| Parse vendor `CSV` exports with zero manual cleanup | Delivered `utf-8-sig` reader and regression fixture (`LL-004`) | Accounting exports included 8-bit Unicode Transformation Format (`UTF-8`) `BOM` bytes missing from hand-written fixtures. |
| Support 10,000-row monthly invoice exports | Delivered 500-row chunked export streaming (`LL-007`) | Single-buffer prototype hit memory limits during large batch tests. |
| Provide helpful Command-Line Interface (`CLI`) validation errors | Basic exit code `2` messages shipped (`LL-005`) | Example commands inside error messages (`LL-006`) deferred to v1.1 to protect the v1.0 release date. |

## 3. Sustain

- **Explicit config precedence (`LL-003`):** Replacing implicit working-directory lookup eliminated path failures across automated cron runs.
- **Fixture-backed encoding verification (`LL-004`):** Adding a real `BOM`-prefixed fixture in [LL-004-csv-encoding-fallback.md](./LL-004-csv-encoding-fallback.md) caught parser regressions immediately.
- **Deterministic CLI exit codes (`LL-005`):** Returning exit code `2` for malformed files simplified downstream shell checks and unit test assertions.

## 4. Improve

- **Match test fixtures to real external inputs (`LL-004`):** Hand-authored `UTF-8` test files masked `BOM` headers until Phase 2 verification. Source: [LL-004-csv-encoding-fallback.md](./LL-004-csv-encoding-fallback.md).
- **Retire brittle workarounds early (`LL-001`, `LL-002`):** Both working-directory config assumptions and external shell retry wrappers caused unnecessary friction before Phase 2 refactoring. Source: [LESSONSLEARNED.md](../LESSONSLEARNED.md).
- **Budget time for error-message ergonomics (`LL-006`):** Deferring actionable error examples kept `LL-006` in `Open` status at closeout.

## 5. Permanent Process and Template Changes Applied

- Updated the project parser test checklist to require one `BOM`-prefixed `CSV` fixture on every new importer.
- Standardized the three-step config resolution order (`--config` flag, repository root, built-in defaults) across CLI templates.
- Removed the deprecated external shell retry wrapper from deployment notes after integrating chunked batch retries (`LL-002`, `LL-007`).

## 6. Open Follow-Ups

- **`LL-006` (`Onboarding/UX`, Owner: CLI Maintainer, Target: Release v1.1):** Add one runnable example command to each validation error message before marking `LL-006` as `Adopted`.
