"""Unit tests for scripts/lessons_tool.py using Python stdlib unittest only."""

import datetime
import io
import json
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

SCRIPTS_DIR = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills"
    / "lessons-learned-aar"
    / "scripts"
)
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import lessons_tool  # noqa: E402


def build_valid_ledger(active_rows: list[str], archived_rows: list[str] | None = None, extra: str = "") -> str:
    """Create a valid LESSONSLEARNED.md fixture string."""
    today_str = datetime.date.today().isoformat()
    lines = [
        "---",
        "type: log",
        "title: Sample Project Lessons",
        "version: 1.0.0",
        "status: active",
        "tags:",
        "  - lessons-learned",
        f"updated: {today_str}",
        "---",
        "",
        "# Lessons Learned",
        "",
        "## 1. Operating Protocol",
        "",
        "1. Keep active rules concise.",
        "",
        "## 2. Active Lessons Index",
        "",
        "| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    lines.extend(active_rows)
    lines.extend(
        [
            "",
            "## 3. Milestone Capture Checklist",
            "",
            "| Milestone | Target Gate | Lessons Captured | Date | Notes |",
            "|---|---|---|---|---|",
            f"| Phase 1 | Gate 1 | Yes | {today_str} | Initialized |",
            "",
            "## 4. Archived and Superseded Lessons",
            "",
            "| ID | Date | Milestone | Category | Tags | Trigger | Status | Superseded By | Rule / Summary |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
    )
    if archived_rows:
        lines.extend(archived_rows)
    if extra:
        lines.extend(["", extra])
    return "\n".join(lines) + "\n"


class LessonsToolTests(unittest.TestCase):
    """Test suite for search, lint, dedupe, and sanitize subcommands."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp_dir.name)
        self.today = datetime.date.today()
        self.today_str = self.today.isoformat()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        code = 0
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = lessons_tool.main(argv)
            except SystemExit as exc:
                code = int(exc.code) if exc.code is not None else 0
        return code, out.getvalue(), err.getvalue()

    def test_lint_valid_ledger_and_code_block_links_ignored(self) -> None:
        detail_dir = self.root / "lessons"
        detail_dir.mkdir()
        (detail_dir / "LL-002-bom-check.md").write_text("# Detail\n", encoding="utf-8")

        active = [
            f"| [LL-002](./lessons/LL-002-bom-check.md) | {self.today_str} | Phase 1 | Verification | csv, bom | pre-verify | Adopted | None | Open input CSV files with utf-8-sig encoding. |"
        ]
        archived = [
            f"| LL-001 | {self.today_str} | Phase 1 | Architecture | csv, encoding | pre-build | Superseded | LL-002 | Use plain utf-8 when reading CSV inputs. |"
        ]
        extra = (
            "Example `[fake](./lessons/does-not-exist.md)` in inline code.\n\n"
            "```markdown\n"
            "[also-fake](./lessons/missing-in-fence.md)\n"
            "```\n"
        )
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active, archived, extra=extra), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        self.assertTrue(payload["passed"])
        self.assertEqual(payload["defect_count"], 0)

    def test_lint_detects_broken_relative_link_outside_code(self) -> None:
        active = [
            f"| [LL-001](./lessons/LL-001-missing.md) | {self.today_str} | Phase 1 | Verification | csv, bom | pre-verify | Adopted | None | Open CSV files with utf-8-sig encoding. |"
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("Broken relative link" in d for d in payload["defects"]))

    def test_lint_detects_em_and_en_dashes(self) -> None:
        active = [
            f"| LL-001 | {self.today_str} | Phase 1 | Architecture | docs, lint | pre-task | Adopted | None | Avoid em dash \u2014 and en dash \u2013 in files. |"
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("U+2014" in d for d in payload["defects"]))
        self.assertTrue(any("U+2013" in d for d in payload["defects"]))

    def test_lint_enforces_superseded_by_rules(self) -> None:
        active = [
            f"| LL-002 | {self.today_str} | Phase 1 | Verification | tests, ci | pre-verify | Adopted | LL-001 | Adopted row must have None in Superseded By. |",
        ]
        archived = [
            f"| LL-001 | {self.today_str} | Phase 1 | Architecture | setup, rules | pre-task | Superseded | LL-999 | Missing target ID should fail lint. |",
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active, archived), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("invalid Superseded By target 'LL-999'" in d for d in payload["defects"]))
        self.assertTrue(any("must have Superseded By 'None'" in d for d in payload["defects"]))

    def test_lint_enforces_active_and_archived_status_placement(self) -> None:
        active = [
            f"| LL-002 | {self.today_str} | Phase 1 | Architecture | setup, rules | pre-task | Superseded | LL-001 | Superseded row inside active section must fail lint. |",
        ]
        archived = [
            f"| LL-001 | {self.today_str} | Phase 1 | Verification | tests, ci | pre-verify | Adopted | None | Adopted row inside archived section must fail lint. |",
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active, archived), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("Active Lessons Index row 'LL-002' has Status 'Superseded'" in d for d in payload["defects"]))
        self.assertTrue(any("Archived Lessons row 'LL-001' has Status 'Adopted'" in d for d in payload["defects"]))

    def test_backticked_ids_pass_lint_search_and_dedupe(self) -> None:
        detail_dir = self.root / "lessons"
        detail_dir.mkdir()
        (detail_dir / "LL-002-bom-check.md").write_text("# Detail\n", encoding="utf-8")

        active = [
            f"| [`LL-002`](./lessons/LL-002-bom-check.md) | {self.today_str} | Phase 1 | Verification | csv, bom | pre-verify | Adopted | `None` | Open input CSV files with utf-8-sig encoding. |",
        ]
        archived = [
            f"| `LL-001` | {self.today_str} | Phase 1 | Architecture | csv, encoding | pre-build | Superseded | `LL-002` | Use plain utf-8 when reading CSV inputs. |",
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active, archived), encoding="utf-8")

        code_lint, out_lint, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code_lint, 0, out_lint)

        code_search, out_search, _ = self.run_cli(["search", str(ledger), "--trigger", "pre-verify", "--json"])
        self.assertEqual(code_search, 0, out_search)
        self.assertEqual(json.loads(out_search)["matches"][0]["id"], "LL-002")

        code_dedupe, out_dedupe, _ = self.run_cli(
            ["dedupe", str(ledger), "--summary", "Open CSV input files with utf-8-sig encoding.", "--json"]
        )
        self.assertEqual(code_dedupe, 1, out_dedupe)

    def test_lint_flags_90_day_stale_open_only(self) -> None:
        old_date = (self.today - datetime.timedelta(days=91)).isoformat()
        older_date = (self.today - datetime.timedelta(days=120)).isoformat()
        active = [
            f"| LL-001 | {older_date} | Phase 1 | Architecture | setup, core | pre-task | Adopted | None | Adopted old rows remain valid indefinitely. |",
            f"| LL-002 | {old_date} | Phase 1 | Hygiene/Tooling | cleanup, triage | pre-build | Open | None | Open row older than 90 days must be flagged. |",
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active), encoding="utf-8")

        code, out, _ = self.run_cli(["lint", str(ledger), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload["defect_count"], 1)
        self.assertIn("LL-002", payload["defects"][0])
        self.assertIn("91 days old", payload["defects"][0])

    def test_search_filters_active_rows_and_resolves_detail_path(self) -> None:
        detail_dir = self.root / "lessons"
        detail_dir.mkdir()
        detail_file = detail_dir / "LL-002-bom-check.md"
        detail_file.write_text("# Detail\n", encoding="utf-8")

        active = [
            f"| [LL-002](./lessons/LL-002-bom-check.md) | {self.today_str} | Phase 2 | Verification | csv, bom, utf8 | pre-verify | Adopted | None | Open input CSV files with utf-8-sig encoding. |",
            f"| LL-003 | {self.today_str} | Phase 2 | Hygiene/Tooling | links, markdown | pre-release | Open | None | Run relative link check before tagging a release. |",
        ]
        archived = [
            f"| LL-001 | {self.today_str} | Phase 1 | Verification | csv, bom | pre-verify | Superseded | LL-002 | Old CSV rule in archive section must not match search. |"
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active, archived), encoding="utf-8")

        code, out, _ = self.run_cli(
            ["search", str(ledger), "--trigger", "pre-verify", "--tag", "bom", "--json"]
        )
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["matches"][0]["id"], "LL-002")
        self.assertEqual(
            pathlib.Path(payload["matches"][0]["resolved_detail_path"]).resolve(),
            detail_file.resolve(),
        )

    def test_dedupe_threshold_flags_near_duplicate_and_allows_distinct(self) -> None:
        active = [
            f"| LL-001 | {self.today_str} | Phase 1 | Verification | csv, bom | pre-verify | Adopted | None | Open input CSV files with utf-8-sig so Byte Order Mark headers match cleanly. |"
        ]
        ledger = self.root / "LESSONSLEARNED.md"
        ledger.write_text(build_valid_ledger(active), encoding="utf-8")

        dup_cmd = [
            "dedupe",
            str(ledger),
            "--summary",
            "Always open CSV input files with utf-8-sig so Byte Order Mark headers match.",
            "--category",
            "Verification",
            "--threshold",
            "0.65",
            "--json",
        ]
        code_dup, out_dup, _ = self.run_cli(dup_cmd)
        self.assertEqual(code_dup, 1, out_dup)
        self.assertTrue(json.loads(out_dup)["duplicate_found"])

        clean_cmd = [
            "dedupe",
            str(ledger),
            "--summary",
            "Verify Python unittest suite exits zero before staging release artifacts.",
            "--threshold",
            "0.65",
            "--json",
        ]
        code_clean, out_clean, _ = self.run_cli(clean_cmd)
        self.assertEqual(code_clean, 0, out_clean)
        self.assertFalse(json.loads(out_clean)["duplicate_found"])

    def test_sanitize_detects_leaks_and_patterns_file_and_passes_clean_dir(self) -> None:
        clean_dir = self.root / "clean"
        clean_dir.mkdir()
        (clean_dir / "note.md").write_text("# Clean\n\nGeneric workspace guide.\n", encoding="utf-8")

        code_clean, out_clean, _ = self.run_cli(["sanitize", str(clean_dir), "--json"])
        self.assertEqual(code_clean, 0, out_clean)
        self.assertTrue(json.loads(out_clean)["clean"])

        dirty_dir = self.root / "dirty"
        dirty_dir.mkdir()
        leak_lines = [
            "Win path: C:\\Users\\sampleuser\\docs",
            "Mac path: /Users/sampleuser/workspace",
            "Linux path: /home/sampleuser/repo",
            "Email: contact@example.com",
            "Token1: sk-fake1234567890abcdef",
            "Token2: ghp_exampletoken123456",
            "Token3: gho_exampletoken123456",
            "Token4: AIzaFakeKey123456789",
            "Token5: AKIAIOSFODNN7EXAMPLE",
            "Key: -----BEGIN PRIVATE KEY-----",
            "Custom: AcmePrivateInternalCodename",
        ]
        (dirty_dir / "leaks.md").write_text("\n".join(leak_lines) + "\n", encoding="utf-8")
        patterns_file = self.root / "custom-patterns.txt"
        patterns_file.write_text("# comment\nAcmePrivateInternalCodename\n", encoding="utf-8")

        code_dirty, out_dirty, _ = self.run_cli(
            ["sanitize", str(dirty_dir), "--patterns-file", str(patterns_file), "--json"]
        )
        self.assertEqual(code_dirty, 1, out_dirty)
        payload = json.loads(out_dirty)
        rules = {item["rule"] for item in payload["findings"]}
        expected_rules = {
            "windows_home_path",
            "macos_home_path",
            "linux_home_path",
            "email_address",
            "secret_sk_prefix",
            "secret_ghp_prefix",
            "secret_gho_prefix",
            "secret_aiza_prefix",
            "secret_akia_prefix",
            "secret_pem_header",
            "custom_pattern_L2",
        }
        self.assertTrue(expected_rules.issubset(rules), f"Missing rules: {expected_rules - rules}")

    def test_missing_paths_and_usage_errors_return_exit_2(self) -> None:
        missing = self.root / "missing.md"
        for subcmd in (
            ["search", str(missing)],
            ["lint", str(missing)],
            ["dedupe", str(missing), "--summary", "test"],
            ["sanitize", str(missing)],
        ):
            code, _, err = self.run_cli(subcmd)
            self.assertEqual(code, 2, f"{subcmd} stderr={err}")

        code_bad_cli, _, _ = self.run_cli(["lint"])
        self.assertEqual(code_bad_cli, 2)


if __name__ == "__main__":
    unittest.main()
