#!/usr/bin/env python3
"""Optional zero-dependency CLI helper for the lessons-learned-aar skill.

Uses Python 3.9+ standard library modules only.
Exit codes:
  0: Clean lint, successful search, no duplicates, or no leaks found.
  1: Validation defects, duplicate warning, or leak findings.
  2: CLI usage error or missing/unreadable input path.
"""

import argparse
import datetime
import difflib
import json
import pathlib
import re
import sys

REQUIRED_OKF_KEYS = ("type", "title", "version", "status", "tags", "updated")
CANONICAL_COLUMNS = (
    "ID",
    "Date",
    "Milestone",
    "Category",
    "Tags",
    "Trigger",
    "Status",
    "Superseded By",
    "Rule / Summary",
)
VALID_CATEGORIES = {
    "Architecture",
    "Verification",
    "Hygiene/Tooling",
    "Orchestration/Quota",
    "Onboarding/UX",
}
VALID_TRIGGERS = {
    "pre-task",
    "pre-design",
    "pre-build",
    "pre-verify",
    "pre-release",
    "post-fail",
    "session-end",
}
VALID_STATUSES = {"Open", "Adopted", "Superseded", "Deprecated"}

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "never",
    "of",
    "on",
    "or",
    "so",
    "that",
    "the",
    "this",
    "to",
    "use",
    "using",
    "with",
}

TEXT_EXTENSIONS = {".md", ".markdown", ".txt", ".json", ".yaml", ".yml"}

GENERIC_LEAK_PATTERNS = (
    ("windows_home_path", re.compile(r"[A-Za-z]:\\Users\\[^\s\"'<>|`]*")),
    ("macos_home_path", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("linux_home_path", re.compile(r"/home/[A-Za-z0-9._-]+")),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("secret_sk_prefix", re.compile(r"\bsk-[A-Za-z0-9_-]{4,}\b")),
    ("secret_ghp_prefix", re.compile(r"\bghp_[A-Za-z0-9_]+\b")),
    ("secret_gho_prefix", re.compile(r"\bgho_[A-Za-z0-9_]+\b")),
    ("secret_aiza_prefix", re.compile(r"\bAIza[A-Za-z0-9_-]+\b")),
    ("secret_akia_prefix", re.compile(r"\bAKIA[A-Za-z0-9]+\b")),
    ("secret_pem_header", re.compile(r"-----BEGIN [A-Z0-9 ]+-----")),
)


def read_utf8_lines(path: pathlib.Path) -> list[str]:
    """Read file lines using explicit UTF-8 encoding."""
    text = path.read_text(encoding="utf-8")
    return text.splitlines()


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, str], list[str]]:
    """Parse top-level YAML frontmatter keys and return (fields, errors)."""
    errors: list[str] = []
    if not lines or lines[0].strip() != "---":
        return {}, ["Missing opening YAML frontmatter delimiter '---' on line 1."]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, ["Missing closing YAML frontmatter delimiter '---'."]

    fields: dict[str, str] = {}
    current_key = None
    for raw_line in lines[1:end_idx]:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw_line.startswith((" ", "\t")) and current_key is not None:
            existing = fields.get(current_key, "")
            fields[current_key] = (existing + " " + stripped).strip()
            continue
        if ":" in raw_line:
            key, val = raw_line.split(":", 1)
            key_clean = key.strip()
            fields[key_clean] = val.strip()
            current_key = key_clean

    for req in REQUIRED_OKF_KEYS:
        if req not in fields or not fields[req]:
            errors.append(f"Missing or empty OKF frontmatter key: '{req}'.")

    updated = fields.get("updated", "").strip("'\"")
    if updated:
        try:
            datetime.date.fromisoformat(updated)
        except ValueError:
            errors.append(f"Frontmatter 'updated' is not a valid ISO-8601 date: '{updated}'.")

    return fields, errors


def split_md_row(line: str) -> list[str]:
    """Split a Markdown pipe table row into trimmed cells."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def is_separator_row(cells: list[str]) -> bool:
    """Return True if all cells look like Markdown table separator dashes."""
    if not cells:
        return False
    return all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) is not None for c in cells)


def strip_outer_backticks(value: str) -> str:
    """Strip matching outer inline-code backticks from a table cell token."""
    cleaned = value.strip()
    if len(cleaned) >= 2 and cleaned.startswith("`") and cleaned.endswith("`"):
        return cleaned[1:-1].strip()
    return cleaned


def parse_id_cell(raw_id: str) -> tuple[str, str]:
    """Extract (LL-NNN, optional relative link) from an ID cell."""
    cleaned = raw_id.strip()
    link_match = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", cleaned)
    if link_match:
        return strip_outer_backticks(link_match.group(1)), link_match.group(2).strip()
    return strip_outer_backticks(cleaned), ""


def extract_section_tables(lines: list[str]) -> dict[str, dict[str, object]]:
    """Extract canonical tables from Active and Archived sections."""
    sections: dict[str, dict[str, object]] = {
        "active": {"found_heading": False, "headers": [], "rows": []},
        "archived": {"found_heading": False, "headers": [], "rows": []},
    }
    current_bucket = None
    in_fence = False

    idx = 0
    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            idx += 1
            continue
        if in_fence:
            idx += 1
            continue

        heading_match = re.match(r"^##\s+(.+)$", stripped)
        if heading_match:
            title = heading_match.group(1).lower()
            if "active lessons index" in title:
                current_bucket = "active"
                sections["active"]["found_heading"] = True
            elif "archived" in title or "superseded lessons" in title:
                current_bucket = "archived"
                sections["archived"]["found_heading"] = True
            else:
                current_bucket = None
            idx += 1
            continue

        if current_bucket and stripped.startswith("|") and not sections[current_bucket]["headers"]:
            headers = split_md_row(stripped)
            if idx + 1 < len(lines):
                next_cells = split_md_row(lines[idx + 1])
                if is_separator_row(next_cells) and len(headers) == len(next_cells):
                    sections[current_bucket]["headers"] = headers
                    idx += 2
                    while idx < len(lines):
                        row_line = lines[idx].strip()
                        if not row_line.startswith("|"):
                            break
                        cells = split_md_row(row_line)
                        if len(cells) == len(headers) and not is_separator_row(cells):
                            lesson_id, detail_link = parse_id_cell(cells[0]) if len(cells) >= 1 else ("", "")
                            row_dict = {
                                "line_no": idx + 1,
                                "raw_cells": cells,
                                "id": lesson_id,
                                "detail_link": detail_link,
                                "date": cells[1] if len(cells) > 1 else "",
                                "milestone": cells[2] if len(cells) > 2 else "",
                                "category": cells[3] if len(cells) > 3 else "",
                                "tags": cells[4] if len(cells) > 4 else "",
                                "trigger": cells[5] if len(cells) > 5 else "",
                                "status": cells[6] if len(cells) > 6 else "",
                                "superseded_by": cells[7] if len(cells) > 7 else "",
                                "summary": cells[8] if len(cells) > 8 else "",
                                "bucket": current_bucket,
                            }
                            sections[current_bucket]["rows"].append(row_dict)
                        elif len(cells) != len(headers):
                            sections[current_bucket]["rows"].append(
                                {
                                    "line_no": idx + 1,
                                    "malformed": True,
                                    "cell_count": len(cells),
                                    "bucket": current_bucket,
                                }
                            )
                        idx += 1
                    continue
        idx += 1

    return sections


def strip_code_spans(text: str) -> str:
    """Remove fenced code blocks and inline backticks before link scanning."""
    no_fences = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    no_tildes = re.sub(r"~~~.*?~~~", "", no_fences, flags=re.DOTALL)
    no_inline = re.sub(r"`[^`\n]+`", "", no_tildes)
    return no_inline


def find_broken_links(text: str, base_dir: pathlib.Path) -> list[str]:
    """Return error strings for broken relative Markdown links outside code."""
    cleaned = strip_code_spans(text)
    errors: list[str] = []
    for match in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", cleaned):
        target = match.group(2).strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        rel_path_str = target.split("#", 1)[0].strip()
        if not rel_path_str:
            continue
        resolved = (base_dir / rel_path_str).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link '{target}' (resolved: {resolved}).")
    return errors


def cmd_search(args: argparse.Namespace) -> int:
    """Execute the 'search' subcommand."""
    ledger_path = pathlib.Path(args.ledger_path)
    if not ledger_path.is_file():
        print(f"Error: ledger file not found: {ledger_path}", file=sys.stderr)
        return 2

    lines = read_utf8_lines(ledger_path)
    sections = extract_section_tables(lines)
    active_rows: list[dict[str, object]] = sections["active"]["rows"]  # type: ignore[assignment]

    allowed_statuses = {s.strip().lower() for s in args.status.split(",") if s.strip()}
    cat_filter = args.category.strip().lower() if args.category else ""
    tag_filter = args.tag.strip().lower() if args.tag else ""
    trig_filter = args.trigger.strip().lower() if args.trigger else ""
    query_filter = args.query.strip().lower() if args.query else ""

    matches: list[dict[str, object]] = []
    for row in active_rows:
        if row.get("malformed"):
            continue
        status_val = str(row["status"]).strip().lower()
        if allowed_statuses and status_val not in allowed_statuses:
            continue
        if cat_filter and str(row["category"]).strip().lower() != cat_filter:
            continue
        if trig_filter and str(row["trigger"]).strip().lower() != trig_filter:
            continue
        if tag_filter:
            row_tags = [t.strip().lower() for t in str(row["tags"]).split(",") if t.strip()]
            if tag_filter not in row_tags:
                continue
        if query_filter:
            haystack = " ".join(
                str(row[k]) for k in ("id", "milestone", "category", "tags", "trigger", "summary")
            ).lower()
            if query_filter not in haystack:
                continue

        detail_link = str(row["detail_link"])
        resolved_detail = None
        if detail_link:
            resolved_detail = str((ledger_path.parent / detail_link.split("#", 1)[0]).resolve())

        matches.append(
            {
                "id": row["id"],
                "date": row["date"],
                "milestone": row["milestone"],
                "category": row["category"],
                "tags": row["tags"],
                "trigger": row["trigger"],
                "status": row["status"],
                "superseded_by": row["superseded_by"],
                "summary": row["summary"],
                "detail_link": detail_link or None,
                "resolved_detail_path": resolved_detail,
            }
        )

    if args.json:
        print(json.dumps({"ledger": str(ledger_path), "count": len(matches), "matches": matches}, indent=2))
    else:
        print(f"Matches: {len(matches)}")
        for item in matches:
            detail_note = f" -> {item['resolved_detail_path']}" if item["resolved_detail_path"] else ""
            print(
                f"{item['id']} [{item['status']}] ({item['category']} | {item['trigger']}): "
                f"{item['summary']}{detail_note}"
            )
    return 0


def cmd_lint(args: argparse.Namespace) -> int:
    """Execute the 'lint' subcommand."""
    ledger_path = pathlib.Path(args.ledger_path)
    if not ledger_path.is_file():
        print(f"Error: ledger file not found: {ledger_path}", file=sys.stderr)
        return 2

    raw_text = ledger_path.read_text(encoding="utf-8")
    lines = raw_text.splitlines()
    defects: list[str] = []

    _, fm_errors = parse_frontmatter(lines)
    defects.extend(fm_errors)

    if len(lines) > args.max_lines:
        defects.append(f"Total line count {len(lines)} exceeds max-lines limit {args.max_lines}.")

    if "\u2014" in raw_text:
        defects.append("Found forbidden em dash (U+2014).")
    if "\u2013" in raw_text:
        defects.append("Found forbidden en dash (U+2013).")

    defects.extend(find_broken_links(raw_text, ledger_path.parent))

    sections = extract_section_tables(lines)
    active = sections["active"]
    archived = sections["archived"]

    if not active["found_heading"]:
        defects.append("Missing '## 2. Active Lessons Index' section heading.")
    elif tuple(active["headers"]) != CANONICAL_COLUMNS:  # type: ignore[arg-type]
        defects.append(
            f"Active Lessons Index header mismatch. Expected {list(CANONICAL_COLUMNS)}, got {active['headers']}."
        )

    if archived["headers"] and tuple(archived["headers"]) != CANONICAL_COLUMNS:  # type: ignore[arg-type]
        defects.append(
            f"Archived Lessons header mismatch. Expected {list(CANONICAL_COLUMNS)}, got {archived['headers']}."
        )

    active_rows: list[dict[str, object]] = active["rows"]  # type: ignore[assignment]
    archived_rows: list[dict[str, object]] = archived["rows"]  # type: ignore[assignment]
    if len(active_rows) > args.max_active:
        defects.append(f"Active row count {len(active_rows)} exceeds max-active limit {args.max_active}.")

    all_rows = active_rows + archived_rows
    seen_ids: dict[str, int] = {}
    id_numbers: list[int] = []
    today = datetime.date.today()

    for row in all_rows:
        line_no = int(row["line_no"])  # type: ignore[arg-type]
        if row.get("malformed"):
            defects.append(f"Line {line_no}: malformed table row with {row['cell_count']} columns (expected 9).")
            continue

        lesson_id = str(row["id"])
        id_match = re.fullmatch(r"LL-(\d{3,})", lesson_id)
        if not id_match:
            defects.append(f"Line {line_no}: invalid lesson ID '{lesson_id}' (expected LL-NNN).")
        else:
            if lesson_id in seen_ids:
                defects.append(f"Line {line_no}: duplicate lesson ID '{lesson_id}' (first seen line {seen_ids[lesson_id]}).")
            else:
                seen_ids[lesson_id] = line_no
                id_numbers.append(int(id_match.group(1)))

        date_str = str(row["date"])
        row_date = None
        try:
            row_date = datetime.date.fromisoformat(date_str)
        except ValueError:
            defects.append(f"Line {line_no}: invalid ISO-8601 date '{date_str}'.")

        category = str(row["category"])
        if category not in VALID_CATEGORIES:
            defects.append(f"Line {line_no}: invalid Category '{category}'.")

        tags = str(row["tags"]).strip()
        if not tags:
            defects.append(f"Line {line_no}: empty Tags cell.")

        trigger = str(row["trigger"])
        if trigger not in VALID_TRIGGERS:
            defects.append(f"Line {line_no}: invalid Trigger '{trigger}'.")

        status = str(row["status"])
        if status not in VALID_STATUSES:
            defects.append(f"Line {line_no}: invalid Status '{status}'.")
        elif row.get("bucket") == "active" and status not in {"Open", "Adopted"}:
            defects.append(
                f"Line {line_no}: Active Lessons Index row '{lesson_id}' has Status '{status}' (must be Open or Adopted)."
            )
        elif row.get("bucket") == "archived" and status not in {"Superseded", "Deprecated"}:
            defects.append(
                f"Line {line_no}: Archived Lessons row '{lesson_id}' has Status '{status}' (must be Superseded or Deprecated)."
            )

        summary = str(row["summary"])
        if len(summary) > args.max_summary:
            defects.append(
                f"Line {line_no}: Rule / Summary length {len(summary)} exceeds {args.max_summary} characters."
            )

        if status == "Open" and row_date is not None:
            age_days = (today - row_date).days
            if age_days > args.stale_days:
                defects.append(
                    f"Line {line_no}: Open lesson '{lesson_id}' is {age_days} days old (> {args.stale_days} days stale)."
                )

    for row in all_rows:
        if row.get("malformed"):
            continue
        line_no = int(row["line_no"])  # type: ignore[arg-type]
        lesson_id = str(row["id"])
        status = str(row["status"])
        sup_by = strip_outer_backticks(str(row["superseded_by"]))
        if status == "Superseded":
            if not re.fullmatch(r"LL-\d{3,}", sup_by) or sup_by == lesson_id or sup_by not in seen_ids:
                defects.append(
                    f"Line {line_no}: Superseded lesson '{lesson_id}' has invalid Superseded By target '{sup_by}'."
                )
        elif sup_by != "None":
            defects.append(
                f"Line {line_no}: non-Superseded lesson '{lesson_id}' must have Superseded By 'None', got '{sup_by}'."
            )

    if id_numbers:
        sorted_nums = sorted(id_numbers)
        archive_link_present = (ledger_path.parent / "lessons" / "archive.md").exists()
        if not archive_link_present:
            expected_nums = list(range(1, len(sorted_nums) + 1))
            if sorted_nums != expected_nums:
                defects.append(
                    f"Lesson IDs are not sequential starting at LL-001: found {sorted_nums}, expected {expected_nums}."
                )

    passed = len(defects) == 0
    if args.json:
        print(
            json.dumps(
                {
                    "ledger": str(ledger_path),
                    "passed": passed,
                    "line_count": len(lines),
                    "active_count": len(active_rows),
                    "defect_count": len(defects),
                    "defects": defects,
                },
                indent=2,
            )
        )
    else:
        if passed:
            print(f"PASS: {ledger_path} ({len(lines)} lines, {len(active_rows)} active rows, 0 defects)")
        else:
            print(f"FAIL: {ledger_path} ({len(defects)} defects)")
            for item in defects:
                print(f"- {item}")

    return 0 if passed else 1


def normalize_text(text: str) -> tuple[str, set[str]]:
    """Normalize text for similarity scoring and return (clean_str, content_tokens)."""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    words = [w for w in cleaned.split() if w]
    content = {w for w in words if w not in STOPWORDS and len(w) > 1}
    if not content:
        content = set(words)
    return " ".join(words), content


def compute_similarity(text_a: str, text_b: str) -> float:
    """Compute combined token-Dice and SequenceMatcher similarity in [0.0, 1.0]."""
    norm_a, tok_a = normalize_text(text_a)
    norm_b, tok_b = normalize_text(text_b)
    if not norm_a or not norm_b:
        return 0.0
    seq_ratio = difflib.SequenceMatcher(None, norm_a, norm_b).ratio()
    if not tok_a or not tok_b:
        dice = 0.0
    else:
        dice = (2.0 * len(tok_a & tok_b)) / (len(tok_a) + len(tok_b))
    return round((0.4 * seq_ratio) + (0.6 * dice), 4)


def cmd_dedupe(args: argparse.Namespace) -> int:
    """Execute the 'dedupe' subcommand."""
    ledger_path = pathlib.Path(args.ledger_path)
    if not ledger_path.is_file():
        print(f"Error: ledger file not found: {ledger_path}", file=sys.stderr)
        return 2

    lines = read_utf8_lines(ledger_path)
    sections = extract_section_tables(lines)
    active_rows: list[dict[str, object]] = sections["active"]["rows"]  # type: ignore[assignment]
    cat_filter = args.category.strip().lower() if args.category else ""

    duplicates: list[dict[str, object]] = []
    for row in active_rows:
        if row.get("malformed"):
            continue
        if cat_filter and str(row["category"]).strip().lower() != cat_filter:
            continue
        score = compute_similarity(args.summary, str(row["summary"]))
        if score >= args.threshold:
            duplicates.append(
                {
                    "id": row["id"],
                    "category": row["category"],
                    "status": row["status"],
                    "score": score,
                    "summary": row["summary"],
                }
            )

    duplicates.sort(key=lambda d: float(d["score"]), reverse=True)  # type: ignore[arg-type]
    has_dup = len(duplicates) > 0

    if args.json:
        print(
            json.dumps(
                {
                    "ledger": str(ledger_path),
                    "threshold": args.threshold,
                    "duplicate_found": has_dup,
                    "matches": duplicates,
                },
                indent=2,
            )
        )
    else:
        if has_dup:
            print(f"DUPLICATE WARNING: {len(duplicates)} match(es) >= {args.threshold}")
            for match in duplicates:
                print(f"- {match['id']} (score={match['score']}): {match['summary']}")
        else:
            print(f"CLEAN: 0 active matches >= {args.threshold}")

    return 1 if has_dup else 0


def load_custom_patterns(patterns_file: pathlib.Path) -> list[tuple[str, re.Pattern[str]]]:
    """Load one case-insensitive regex per non-comment line from patterns_file."""
    custom: list[tuple[str, re.Pattern[str]]] = []
    for idx, raw_line in enumerate(read_utf8_lines(patterns_file), start=1):
        pattern_text = raw_line.strip()
        if not pattern_text or pattern_text.startswith("#"):
            continue
        custom.append((f"custom_pattern_L{idx}", re.compile(pattern_text, re.IGNORECASE)))
    return custom


def collect_target_files(target: pathlib.Path) -> list[pathlib.Path]:
    """Collect target file or recursively collect Markdown/text files under directory."""
    if target.is_file():
        return [target]
    collected: list[pathlib.Path] = []
    for path in sorted(target.rglob("*")):
        if not path.is_file():
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache"} for part in path.parts):
            continue
        if path.suffix.lower() in TEXT_EXTENSIONS:
            collected.append(path)
    return collected


def cmd_sanitize(args: argparse.Namespace) -> int:
    """Execute the 'sanitize' subcommand."""
    target = pathlib.Path(args.target)
    if not target.exists():
        print(f"Error: target path not found: {target}", file=sys.stderr)
        return 2

    patterns: list[tuple[str, re.Pattern[str]]] = list(GENERIC_LEAK_PATTERNS)
    if args.patterns_file:
        pat_path = pathlib.Path(args.patterns_file)
        if not pat_path.is_file():
            print(f"Error: patterns file not found: {pat_path}", file=sys.stderr)
            return 2
        try:
            patterns.extend(load_custom_patterns(pat_path))
        except re.error as exc:
            print(f"Error: invalid regex in patterns file: {exc}", file=sys.stderr)
            return 2

    findings: list[dict[str, object]] = []
    files = collect_target_files(target)
    for file_path in files:
        try:
            lines = read_utf8_lines(file_path)
        except UnicodeDecodeError:
            findings.append({"file": str(file_path), "line": 0, "rule": "non_utf8", "match": "<binary>"})
            continue
        for line_no, line in enumerate(lines, start=1):
            for rule_name, regex in patterns:
                for match in regex.finditer(line):
                    findings.append(
                        {
                            "file": str(file_path),
                            "line": line_no,
                            "rule": rule_name,
                            "match": match.group(0),
                        }
                    )

    clean = len(findings) == 0
    if args.json:
        print(
            json.dumps(
                {
                    "target": str(target),
                    "scanned_files": len(files),
                    "clean": clean,
                    "finding_count": len(findings),
                    "findings": findings,
                },
                indent=2,
            )
        )
    else:
        if clean:
            print(f"CLEAN: scanned {len(files)} file(s), 0 leak findings.")
        else:
            print(f"LEAKS FOUND: {len(findings)} finding(s) across {len(files)} file(s).")
            for item in findings:
                print(f"- {item['file']}:{item['line']} [{item['rule']}]: {item['match']}")

    return 0 if clean else 1


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="lessons_tool.py",
        description="Optional zero-dependency helper for lessons-learned-aar ledgers.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Filter active lessons in LESSONSLEARNED.md.")
    p_search.add_argument("ledger_path", help="Path to LESSONSLEARNED.md")
    p_search.add_argument("--category", help="Filter by exact Category")
    p_search.add_argument("--tag", help="Filter by exact tag keyword")
    p_search.add_argument("--trigger", help="Filter by exact Trigger hook")
    p_search.add_argument("--status", default="Open,Adopted", help="Comma-separated statuses (default: Open,Adopted)")
    p_search.add_argument("--query", help="Case-insensitive text search across active rows")
    p_search.add_argument("--json", action="store_true", help="Output JSON")
    p_search.set_defaults(func=cmd_search)

    p_lint = sub.add_parser("lint", help="Validate ledger schema, links, dashes, and staleness.")
    p_lint.add_argument("ledger_path", help="Path to LESSONSLEARNED.md")
    p_lint.add_argument("--max-lines", type=int, default=150, help="Max total lines (default: 150)")
    p_lint.add_argument("--max-active", type=int, default=20, help="Max active rows (default: 20)")
    p_lint.add_argument("--max-summary", type=int, default=160, help="Max summary length (default: 160)")
    p_lint.add_argument("--stale-days", type=int, default=90, help="Staleness threshold in days (default: 90)")
    p_lint.add_argument("--json", action="store_true", help="Output JSON")
    p_lint.set_defaults(func=cmd_lint)

    p_dedupe = sub.add_parser("dedupe", help="Check candidate summary against active rows.")
    p_dedupe.add_argument("ledger_path", help="Path to LESSONSLEARNED.md")
    p_dedupe.add_argument("--summary", required=True, help="Candidate lesson summary")
    p_dedupe.add_argument("--category", help="Optional Category filter")
    p_dedupe.add_argument("--threshold", type=float, default=0.65, help="Similarity threshold (default: 0.65)")
    p_dedupe.add_argument("--json", action="store_true", help="Output JSON")
    p_dedupe.set_defaults(func=cmd_dedupe)

    p_sanitize = sub.add_parser("sanitize", help="Scan Markdown/text files for private data or secrets.")
    p_sanitize.add_argument("target", help="File or directory to scan")
    p_sanitize.add_argument("--patterns-file", help="Optional file with one custom regex per line")
    p_sanitize.add_argument("--json", action="store_true", help="Output JSON")
    p_sanitize.set_defaults(func=cmd_sanitize)

    return parser


def main(argv=None) -> int:
    """Entry point for lessons_tool.py."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
