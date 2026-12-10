---
type: reference
title: Optional GOST-ARC Integration Guide
version: 1.0.0
status: active
tags:
  - gost-arc
  - integration
  - workflow
  - lessons-learned
updated: 2026-12-10
---

# Optional `GOST-ARC v5.2` Integration Guide

This skill runs standalone in any repository with zero framework files. When a workspace uses Goals, Objectives, Strategy, and Tactics and Acceptance Criteria, Rules and Guidelines, and Constraints and Circuit Breakers (`GOST-ARC v5.2`), connect the four checkpoints below without altering skill defaults.

## 1. Standalone vs. `GOST-ARC` Behavior

- **Standalone workspace:** Only `LESSONSLEARNED.md` and optional `lessons/` files exist. All four skill modes operate normally with zero errors.
- **`GOST-ARC` workspace:** Companion files (`GOST_STATE.md`, `STATE.md`, `DECISIONSLOG.md`, and `WORKHISTORYLOG.md`) provide structured milestones, objective targets, and verified log paths for lesson capture and closeout reviews.

## 2. Four Automatic Touchpoints

| `GOST-ARC v5.2` Checkpoint | Companion Files Read | `lessons-learned-aar` Action |
|---|---|---|
| **Session Resume** | `STATE.md`, `LESSONSLEARNED.md` | After reading `STATE.md`, run Mode 1 retrieval on `LESSONSLEARNED.md` for the active stage trigger, and flag any `Open` row older than `90` days. |
| **Hold Gates and Phase Exits** | `GOST_STATE.md`, `WORKHISTORYLOG.md`, `LESSONSLEARNED.md` | Run Mode 2 milestone capture, update Section 3 `Milestone Capture Checklist` (`Pending` to `Yes` or `None Observed`), and record verified evidence paths. |
| **Runtime Friction and Circuit Breakers** | `WORKHISTORYLOG.md`, agent board logs | Trigger Mode 2 immediately after any verifier rejection, two-turn Fresh-Start cache reset, or model quota switch. |
| **Project Closeout** | `GOST_STATE.md`, `DECISIONSLOG.md`, `WORKHISTORYLOG.md`, `LESSONSLEARNED.md` | Run Mode 3 closeout After Action Review (AAR) synthesis mapping `Mission vs. Outcome` to `GOST_STATE.md` objectives, then run Mode 4 for reusable rules. |

## 3. Mapping Lesson Evidence to Logs

1. Cite exact `WORKHISTORYLOG.md` entries or test command outputs in `Verified Evidence` when creating a Level 2 card (`lessons/LL-NNN-<slug>.md`).
2. Record architectural choices in `DECISIONSLOG.md` (`D-NNN`) and operational rules in `LESSONSLEARNED.md` (`LL-NNN`), keeping decision rationale and reusable failure prevention cleanly separated.
3. Present candidate `LL-NNN` updates alongside the phase Hold Gate summary so the project owner approves both in one review pass.
