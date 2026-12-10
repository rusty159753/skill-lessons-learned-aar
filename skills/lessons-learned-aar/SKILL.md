---
name: lessons-learned-aar
description: Capture milestone and failure lessons, retrieve prior project lessons before work, run evidence-based closeout After Action Reviews (AARs), and promote reusable rules across projects. Use when starting a repeat task, hitting a defect or workflow friction, closing a milestone or project, or writing a postmortem or retrospective. Do NOT use for single-line bug fixes, git commit messages, live production incident triage, or general code reviews.
license: MIT
compatibility: Portable Markdown baseline for Claude Code, OpenAI Codex, Google Antigravity, and chat-only tools; optional helper requires Python 3.9+ standard library only.
---

# Lessons Learned and After Action Review (AAR)

Maintain a compact Markdown ledger (`LESSONSLEARNED.md` and `lessons/`).

Pure Markdown works standalone.

---

## 1. Mode Router and Scope Fence

| Intent | Mode | Guide |
|---|---|---|
| Starting phase, repeat work, or release | Retrieve | [workflows.md](./references/workflows.md) |
| Milestone exit, defect, or friction | Capture | [workflows.md](./references/workflows.md) |
| Closing project or release | Closeout AAR | [aar-and-promotion.md](./references/aar-and-promotion.md) |
| Moving rules to shared archive | Promote | [aar-and-promotion.md](./references/aar-and-promotion.md) |

Scope fence:

- Skip single-line bug fixes.

- Skip git commit messages.

- Skip live outage triage.

- Skip general code reviews.

---

## 2. Core Non-Negotiable Rules

1. **Append-only history**

   Never delete rows. Mark replaced rules `Superseded` with a `Superseded By` identifier (ID).

2. **Verified evidence**

   Cite paths, test outputs, or logs.

3. **Deduplicate first**

   Scan active rows first; merge repeats.

4. **Draft-before-write gate**

   Get approval before updating permanent rules.

5. **Zero leaks**

   Strip names, paths, private links, and secrets.

---

## 3. Two-Level Retrieval Protocol

Cap index at `150` lines, `20` active rows, and `160` summary characters.

1. Read Section 2 (`Active Lessons Index`) only.

2. Skip Section 4 and closed AAR prose.

3. Filter by `Status`, `Trigger`, `Category`, and `Tags`.

4. Apply one-line rules directly.

5. Open at most three linked cards under `lessons/`.

6. Cite applied lesson identifier (`LL-NNN`) codes in plans or verification notes.

---

## 4. Lifecycle Checkpoints

### Mode 1: Retrieve

- Search before phases, repeat tasks, verify gates, and releases.

- Flag `Open` rows over `90` days old for triage.

### Mode 2: Capture

- Update Section 3 checklist at every gate.

- Split into `lessons/LL-NNN-<slug>.md` when evidence exceeds `160` characters.

### Mode 3: Closeout AAR

- Add Executive Summary.

- Add Mission vs. Outcome.

- Add Sustain and Improve.

- Add Permanent Changes and Open Follow-Ups.

- Split to `lessons/AAR-<slug>.md` at `150` total lines.

### Mode 4: Promote

- Pass four-part promotion test.

- Pass three-part evidence gate.

- Pass sanitization checklist.

- Record `Promoted To:` and source details.

---

## 5. References, Templates, and Scripts

### Reference Guides

- [ledger-schema.md](./references/ledger-schema.md): Schema and splits.

- [workflows.md](./references/workflows.md): Retrieval, capture, and triage.

- [aar-and-promotion.md](./references/aar-and-promotion.md): Closeout and promotion.

- [gost-arc-integration.md](./references/gost-arc-integration.md): Optional framework hooks.

### Copy-Only Templates

- [LESSONSLEARNED.template.md](./assets/LESSONSLEARNED.template.md): Level 1 ledger.

- [lesson-detail.template.md](./assets/lesson-detail.template.md): Level 2 card.

- [aar-detail.template.md](./assets/aar-detail.template.md): Level 2 AAR.

### Optional Script

- [lessons_tool.py](./scripts/lessons_tool.py): Python `3.9+` Command-Line Interface (CLI).

---

## 6. Optional Helper Commands

Search active rows manually, or run ripgrep (`rg`) or `Select-String`.

Optional Python `3.9+` commands:

```bash
python scripts/lessons_tool.py search LESSONSLEARNED.md --trigger pre-verify
```

```bash
python scripts/lessons_tool.py lint LESSONSLEARNED.md --stale-days 90
```

```bash
python scripts/lessons_tool.py dedupe LESSONSLEARNED.md --summary "<rule>"
```

```bash
python scripts/lessons_tool.py sanitize LESSONSLEARNED.md
```
