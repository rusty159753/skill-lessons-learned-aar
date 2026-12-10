---
type: reference
title: LL-004 CSV Encoding Fallback for UTF-8 BOM Inputs
version: 1.0.0
status: active
tags:
  - lessons-learned
  - verification
  - csv
  - utf8
  - bom
updated: 2026-12-10
---

# Lesson LL-004: Comma-Separated Values (CSV) Encoding Fallback

## Metadata

| Field | Value |
|---|---|
| **Identifier (`ID`)** | `LL-004` |
| **Date** | `2026-11-18` |
| **Milestone** | `Phase 2` |
| **Category** | `Verification` |
| **Tags** | `csv, utf8, bom` |
| **Trigger** | `pre-verify` |
| **Status** | `Adopted` |
| **Superseded By** | `None` |
| **Ledger Link** | [LESSONSLEARNED.md](../LESSONSLEARNED.md) |

## Context

During Phase 2 parser testing on `acme-invoice-cli`, exported accounting spreadsheets failed header validation. Standard `utf-8` reads passed unit tests on hand-authored fixtures, yet failed on vendor exports.

## Verified Evidence

- Command: `python -m unittest tests/test_invoice_parser.py -v` on `2026-11-18`.
- Failure trace: `KeyError: 'invoice_id'` on `fixtures/vendor_export_bom.csv`, where column zero decoded as `'\ufeffinvoice_id'`.
- Fix verified: `open(..., encoding="utf-8-sig")` passed all `14/14` tests on 8-bit Unicode Transformation Format (`UTF-8`) and Byte Order Mark (`BOM`) fixtures.

## Root Cause

Spreadsheet tools often prepend a three-byte `UTF-8` `BOM` (`0xEF 0xBB 0xBF`) to exported `CSV` files. Reading those files with `encoding="utf-8"` leaves `U+FEFF` attached to the first column header, breaking dictionary lookups.

## Actionable Rule

Open all user-supplied `CSV` files with `encoding="utf-8-sig"`. Include one `BOM`-prefixed fixture in every Command-Line Interface (`CLI`) parser test suite.

## Promotion Record

- **Promoted To:** `None` (candidate for cross-project `CSV` parser checklist after verification on a second project).
