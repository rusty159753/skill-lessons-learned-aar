---
type: reference
title: Lessons Learned and After Action Review (AAR) Agent Skill
version: 1.0.0
status: active
tags:
  - lessons-learned
  - aar
  - agent-skills
  - documentation
  - repository
updated: 2026-12-10
---

# Lessons Learned and After Action Review (`lessons-learned-aar`)

`lessons-learned-aar` is a portable AI agent skill. It captures project lessons, retrieves active rules before new work, writes closeout After Action Reviews (`AAR`s), and promotes reusable rules across projects.

It works in pure Markdown in any chat or coding tool. An optional Python `3.9+` standard-library script adds fast searching, linting, deduplication checks, and privacy scanning.

## What This Skill Does

- **Mode 1 (Retrieve):** Filters active rules in `LESSONSLEARNED.md` before a task or release. Opens at most `2` or `3` linked detail cards.
- **Mode 2 (Capture):** Records milestone insights and failure fixes. Runs pre-append deduplication, append-only superseding, and `90`-day staleness checks.
- **Mode 3 (Closeout AAR):** Builds a standardized six-part closeout AAR. Grounds every claim in logged evidence and lesson identifiers (`ID`s).
- **Mode 4 (Promote):** Tests candidate rules with a four-part promotion test and a three-part evidence gate. Runs a privacy check before writing to shared archives.

## Installation Across Three Runtimes

Copy or install the `skills/lessons-learned-aar/` folder into your runtime's skill directory. Make sure `SKILL.md` sits at the root of that folder.

### Option 1: Install With `npx skills add`

Install from a cloned local repository or a published Git repository:

```bash
# From a local clone of this repository
npx skills add ./skills/lessons-learned-aar

# Global install from a published GitHub repository
npx skills add <owner>/skill-lessons-learned-aar -g -y
```

`npx skills add` links the skill for universal `.agents/skills/` setups, OpenAI Codex, and Claude Code. Google Antigravity reads workspace `.agents/skills/` folders automatically. Copy the folder to `~/.gemini/config/skills/` for global Antigravity access.

### Option 2: Manual Copy by Runtime

| Runtime | Workspace Path | Global User Path | Notes |
|---|---|---|---|
| **Universal / OpenAI Codex** | `.agents/skills/lessons-learned-aar/` | `~/.agents/skills/lessons-learned-aar/` | Copy `skills/lessons-learned-aar/` verbatim. |
| **Claude Code** | `.claude/skills/lessons-learned-aar/` | `~/.claude/skills/lessons-learned-aar/` | Also discovers `.agents/skills/` in cross-tool setups. |
| **Google Antigravity** | `.agents/skills/lessons-learned-aar/` | `~/.gemini/config/skills/lessons-learned-aar/` | Copy manually for global availability across workspaces. |

## Quickstart (Pure Markdown Baseline)

You do not need Python or shell access to use this skill:

1. Copy `skills/lessons-learned-aar/assets/LESSONSLEARNED.template.md` to `LESSONSLEARNED.md` at your project root.
2. Before starting work or verification, read Section 2 (`Active Lessons Index`) of `LESSONSLEARNED.md`. Match rows by `Trigger`, `Category`, or `Tags`.
3. Open at most `2` or `3` linked detail files in `lessons/` when you need root-cause notes or test output.
4. At each milestone or failure, check Section 2 for duplicates and propose draft lesson identifier (`LL-NNN`) rows. Keep `LESSONSLEARNED.md` at or under `150` lines and `20` active rows.
5. At project closeout, write a six-part AAR from verified `LL-NNN` rows and project logs.

## Optional Python Helper Commands

When Python `3.9+` is available, `skills/lessons-learned-aar/scripts/lessons_tool.py` provides deterministic checks. It uses only the Python standard library with zero `pip` installs:

```bash
# Search active lessons for a specific trigger hook
python skills/lessons-learned-aar/scripts/lessons_tool.py search LESSONSLEARNED.md --trigger pre-verify --status Open,Adopted

# Lint schema, line and row bounds, relative links, dashes, and 90-day staleness
python skills/lessons-learned-aar/scripts/lessons_tool.py lint LESSONSLEARNED.md

# Check a candidate summary for duplicates (>= 0.65 similarity exits with code 1)
python skills/lessons-learned-aar/scripts/lessons_tool.py dedupe LESSONSLEARNED.md --summary "Open input spreadsheets with utf-8-sig."

# Scan Markdown or text files for home paths, email addresses, or secret prefixes
python skills/lessons-learned-aar/scripts/lessons_tool.py sanitize .
```

## Repository Map

- **Skill entry point:** [skills/lessons-learned-aar/SKILL.md](./skills/lessons-learned-aar/SKILL.md).
- **Worked sample project:** [examples/sample-project/LESSONSLEARNED.md](./examples/sample-project/LESSONSLEARNED.md).
- **Trigger evaluation fixtures:** [evals/trigger-fixtures.json](./evals/trigger-fixtures.json).
- **License:** [LICENSE.md](./LICENSE.md) (Massachusetts Institute of Technology (`MIT`) License).
