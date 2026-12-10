#!/usr/bin/env python3
"""Tests for validate_spec.py. Run: python3 -m unittest test_validate_spec -v"""

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_spec  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "SPEC.template.md"

VALID_SPEC = """# SPEC: Invoice CSV export

Status: LOCKED
Owner: Platform
Created: 2026-01-15

## Scope

Add `GET /invoices/export.csv` so a signed-in user can download their invoices.
Touches `src/routes/invoices.ts` and `src/services/export.ts`.

- Build: the route
- Build: the CSV writer

## Non-Goals

- No PDF export.
- No scheduled or emailed exports.

## Auth & Permissions

Session cookie, checked in the route handler.

- Anonymous access: denied with 401
- Roles: owner reads own invoices only
- Failure response: 401 with `{"error": "unauthorized"}`

## Data Model & Contracts

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | uuid | yes | invoice primary key |

    GET /invoices/export.csv
    request:  query `from` and `to`, ISO dates, optional
    response: text/csv, header row then one row per invoice
    errors:   401 unauthorized, 422 bad date range

## Edge Cases

| Case | Trigger | Expected behavior |
| --- | --- | --- |
| No rows | user has zero invoices | 200 with the header row only |
| Large export | more than 10000 rows | 202 with a job id, file written async |
| Bad token | expired session | 401 with `unauthorized` |

## Verification Steps

1. `npm test -- export` returns green
2. `curl -H "Cookie: expired" /invoices/export.csv` returns 401
3. Browser: click Export, the file downloads with the header row

## Decision Log

| Date | Decision | Why |
| --- | --- | --- |
| 2026-01-15 | Stream rows instead of buffering | Memory stays flat on big accounts |
"""


def run_validator(path, *extra):
    """Run main() with captured stdout. Returns (exit_code, output)."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = validate_spec.main([str(path), *extra])
    return code, buffer.getvalue()


class SpecFileTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, text, name="SPEC.md"):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def scope_with(self, extra):
        marker = (
            "Add `GET /invoices/export.csv` so a signed-in user can download "
            "their invoices."
        )
        return VALID_SPEC.replace(marker, marker + "\n\n" + extra)


class ValidSpecTests(SpecFileTests):
    def test_locked_spec_passes(self):
        code, output = run_validator(self.write(VALID_SPEC))
        self.assertEqual(code, 0, output)
        self.assertIn("[PASS]", output)

    def test_pass_message_reports_counts(self):
        code, output = run_validator(self.write(VALID_SPEC))
        self.assertEqual(code, 0)
        self.assertIn("7 headings", output)
        self.assertIn("3 edge cases", output)

    def test_quiet_prints_nothing_on_success(self):
        code, output = run_validator(self.write(VALID_SPEC), "--quiet")
        self.assertEqual(code, 0)
        self.assertEqual(output, "")

    def test_bullet_edge_cases_are_counted(self):
        spec = VALID_SPEC.replace(
            "| Case | Trigger | Expected behavior |\n"
            "| --- | --- | --- |\n"
            "| No rows | user has zero invoices | 200 with the header row only |\n"
            "| Large export | more than 10000 rows | 202 with a job id, file written async |\n"
            "| Bad token | expired session | 401 with `unauthorized` |",
            "- No rows: user with zero invoices gets a header row only\n"
            "- Large export: over 10000 rows returns 202 and a job id\n"
            "- Bad token: expired session returns 401",
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)
        self.assertIn("3 edge cases", output)

    def test_heading_wording_variants_are_accepted(self):
        spec = VALID_SPEC.replace("## Auth & Permissions", "## Auth and Permissions")
        spec = spec.replace("## Non-Goals", "## Non Goals")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_numbered_headings_are_accepted(self):
        headings = (
            "Scope",
            "Non-Goals",
            "Auth & Permissions",
            "Data Model & Contracts",
            "Edge Cases",
            "Verification Steps",
            "Decision Log",
        )
        spec = VALID_SPEC
        for index, heading in enumerate(headings, start=1):
            spec = spec.replace("## " + heading, "## %d. %s" % (index, heading))
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_common_heading_aliases_are_accepted(self):
        spec = VALID_SPEC.replace("## Non-Goals", "## Explicit Non-Goals")
        spec = spec.replace("## Auth & Permissions", "## Actors & Permissions")
        spec = spec.replace("## Data Model & Contracts", "## Data Schema and State")
        spec = spec.replace("## Edge Cases", "## Edge Cases and Failure Modes")
        spec = spec.replace("## Verification Steps", "## Verification Checklist")
        spec = spec.replace("## Decision Log", "## Decision and Amendment Log")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_custom_minimum_can_be_met(self):
        code, output = run_validator(self.write(VALID_SPEC), "--min-edge-cases", "3")
        self.assertEqual(code, 0, output)

    def test_extra_sections_do_not_break_validation(self):
        spec = VALID_SPEC + "\n## Open Questions\n\nNone.\n"
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_html_tags_are_allowed_in_prose(self):
        spec = self.scope_with(
            "The page renders a <form> with an <input> and a <button>."
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_jsx_components_are_allowed_in_prose(self):
        spec = self.scope_with("The view mounts <Modal /> inside <ExportButton>.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_generic_type_angles_are_allowed(self):
        spec = self.scope_with("It returns Array<string> and Promise<User>.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_inline_code_angles_are_ignored(self):
        spec = self.scope_with(
            "Use `<thing>` and `<feature name>` as literal examples."
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_fenced_code_angles_are_ignored(self):
        spec = self.scope_with(
            "Example:\n\n```tsx\nconst node = <Thing />;\n```"
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_indented_code_angles_are_ignored(self):
        spec = self.scope_with(
            "Example:\n\n    METHOD <path>\n    request: <shape>"
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_autolinks_are_allowed(self):
        spec = self.scope_with(
            "See <https://example.com> and <ops@example.com> for details."
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_comparison_operators_are_not_flagged(self):
        spec = self.scope_with("The guard is 1 < 2 > 0.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_closing_and_custom_tags_are_allowed(self):
        spec = self.scope_with("Close </form> and mount <my-widget>.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)

    def test_custom_element_attributes_are_allowed(self):
        spec = self.scope_with(
            'Mount <my-widget aria-label="export" disabled> and close it.'
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 0, output)


class RejectionTests(SpecFileTests):
    def test_draft_status_is_rejected(self):
        code, output = run_validator(self.write(VALID_SPEC.replace("Status: LOCKED", "Status: DRAFT")))
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", output)
        self.assertIn("status is not LOCKED", output)

    def test_missing_status_is_rejected(self):
        spec = "\n".join(line for line in VALID_SPEC.splitlines() if not line.startswith("Status:"))
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("status is not LOCKED", output)

    def test_placeholders_are_rejected(self):
        for token in ("TBD", "TODO", "[FILL]", "???"):
            with self.subTest(token=token):
                spec = VALID_SPEC.replace(
                    "Add `GET /invoices/export.csv` so a signed-in user can download their invoices.",
                    "Add `GET /invoices/export.csv`. " + token,
                )
                code, output = run_validator(self.write(spec, name="SPEC-%s.md" % abs(hash(token))))
                self.assertEqual(code, 1, output)
                self.assertIn("unresolved placeholder", output)

    def test_lowercase_placeholder_is_rejected(self):
        spec = VALID_SPEC.replace("No PDF export.", "No PDF export. todo later.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder", output)

    def test_fill_with_details_is_rejected(self):
        spec = VALID_SPEC.replace("No PDF export.", "No PDF export. [FILL: details].")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder '[FILL: details]'", output)

    def test_angle_placeholder_in_scope_is_rejected(self):
        spec = self.scope_with("Add a <thing> panel.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder '<thing>'", output)

    def test_spaced_angle_placeholder_is_rejected(self):
        spec = self.scope_with("Add a <feature name> panel.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder '<feature name>'", output)

    def test_unknown_lowercase_tag_is_rejected(self):
        spec = self.scope_with("Wrap it in <widget>.")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder '<widget>'", output)

    def test_template_style_markers_are_rejected(self):
        for marker in ("<non-goal 1>", "<yes/no>", "<YYYY-MM-DD>", "<person or team>"):
            with self.subTest(marker=marker):
                spec = self.scope_with("Replace " + marker + " before locking.")
                code, output = run_validator(self.write(spec))
                self.assertEqual(code, 1, output)
                self.assertIn("unresolved placeholder %r" % marker, output)

    def test_angle_placeholder_in_heading_is_rejected(self):
        spec = VALID_SPEC.replace("## Scope", "## Scope <thing>")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("unresolved placeholder '<thing>'", output)

    def test_empty_required_section_is_rejected(self):
        spec = re.sub(
            r"## Scope\n.*?(?=\n## Non-Goals)",
            "## Scope\n",
            VALID_SPEC,
            flags=re.DOTALL,
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("empty section: ## Scope", output)

    def test_comment_only_section_is_rejected(self):
        spec = re.sub(
            r"## Scope\n.*?(?=\n## Non-Goals)",
            "## Scope\n\n<!-- fill this in -->\n",
            VALID_SPEC,
            flags=re.DOTALL,
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("empty section: ## Scope", output)

    def test_separator_only_section_is_rejected(self):
        spec = re.sub(
            r"## Scope\n.*?(?=\n## Non-Goals)",
            "## Scope\n\n---\n",
            VALID_SPEC,
            flags=re.DOTALL,
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("empty section: ## Scope", output)

    def test_subheading_only_section_is_rejected(self):
        spec = re.sub(
            r"## Scope\n.*?(?=\n## Non-Goals)",
            "## Scope\n\n### Details\n",
            VALID_SPEC,
            flags=re.DOTALL,
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("empty section: ## Scope", output)

    def test_minimum_below_three_is_rejected(self):
        for value in ("0", "1", "2"):
            with self.subTest(value=value):
                code, output = run_validator(
                    self.write(VALID_SPEC), "--min-edge-cases", value
                )
                self.assertEqual(code, 1, output)
                self.assertIn("--min-edge-cases must be at least 3", output)

    def test_each_missing_heading_is_reported(self):
        for heading in validate_spec.REQUIRED_HEADINGS:
            with self.subTest(heading=heading):
                spec = VALID_SPEC.replace("## %s" % heading, "### %s" % heading)
                code, output = run_validator(
                    self.write(spec, name="SPEC-%s.md" % abs(hash(heading)))
                )
                self.assertEqual(code, 1, output)
                self.assertIn("missing heading: ## %s" % heading, output)

    def test_too_few_edge_cases_is_rejected(self):
        spec = VALID_SPEC.replace(
            "| Large export | more than 10000 rows | 202 with a job id, file written async |\n", ""
        ).replace("| Bad token | expired session | 401 with `unauthorized` |\n", "")
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("edge cases: found 1", output)

    def test_template_markers_do_not_count_as_edge_cases(self):
        spec = VALID_SPEC.replace(
            "| No rows | user has zero invoices | 200 with the header row only |\n"
            "| Large export | more than 10000 rows | 202 with a job id, file written async |\n"
            "| Bad token | expired session | 401 with `unauthorized` |",
            "| <case> | <trigger> | <expected> |",
        )
        code, output = run_validator(self.write(spec))
        self.assertEqual(code, 1)
        self.assertIn("edge cases: found 0", output)

    def test_higher_minimum_is_enforced(self):
        code, output = run_validator(self.write(VALID_SPEC), "--min-edge-cases", "5")
        self.assertEqual(code, 1)
        self.assertIn("need 5", output)

    def test_missing_file_is_rejected(self):
        code, output = run_validator(self.dir / "nope.md")
        self.assertEqual(code, 1)
        self.assertIn("spec file not found", output)

    def test_non_markdown_path_is_refused(self):
        secret = self.write("[default]\nkey=nope\n", name=".env")
        code, output = run_validator(secret)
        self.assertEqual(code, 1)
        self.assertIn("non-markdown", output)

    def test_empty_argument_is_rejected(self):
        code, output = run_validator("")
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", output)

    def test_invalid_utf8_is_rejected(self):
        path = self.dir / "SPEC.md"
        path.write_bytes(b"\xff\xfe# SPEC\n")
        code, output = run_validator(path)
        self.assertEqual(code, 1)
        self.assertIn("[FAIL]", output)


class TemplateTests(unittest.TestCase):
    def test_shipped_template_exists(self):
        self.assertTrue(TEMPLATE_PATH.is_file(), "missing %s" % TEMPLATE_PATH)

    def test_shipped_template_has_every_required_heading(self):
        text = TEMPLATE_PATH.read_text(encoding="utf-8")
        present = validate_spec.split_sections(text)
        for heading in validate_spec.REQUIRED_HEADINGS:
            with self.subTest(heading=heading):
                self.assertIn(validate_spec.normalize_heading(heading), present)

    def test_shipped_template_is_not_locked(self):
        text = TEMPLATE_PATH.read_text(encoding="utf-8")
        problems, _ = validate_spec.validate_text(text)
        self.assertTrue(problems)
        self.assertIn("status is not LOCKED", " ".join(problems))


class PackagingTests(unittest.TestCase):
    def read(self, relative):
        return (SKILL_ROOT / relative).read_text(encoding="utf-8")

    def test_gemini_manifest_is_valid(self):
        manifest = json.loads(self.read("gemini-extension.json"))
        self.assertEqual(manifest["name"], "speclock")
        self.assertEqual(manifest["version"], "1.1.0")
        self.assertEqual(manifest["contextFileName"], "GEMINI.md")
        self.assertTrue((SKILL_ROOT / manifest["contextFileName"]).is_file())
        self.assertIn("Sahil Shaikh", manifest["author"])

    def test_skill_metadata_matches_manifest(self):
        skill = self.read("SKILL.md")
        self.assertRegex(skill, r'(?m)^\s+version:\s*"1\.1\.0"\s*$')
        self.assertRegex(skill, r"(?m)^\s+author:\s*Sahil Shaikh\s*$")

    def test_extension_commands_are_root_level(self):
        self.assertTrue((SKILL_ROOT / "commands" / "speclock.toml").is_file())
        self.assertTrue((SKILL_ROOT / "commands" / "spec-lock.toml").is_file())
        self.assertFalse((SKILL_ROOT / "commands" / "gemini").exists())

    def test_gemini_context_points_to_gate(self):
        context = self.read("GEMINI.md")
        self.assertIn("validate_spec.py", context)
        self.assertIn("SKILL.md", context)

    def test_install_copies_skill_for_every_adapter(self):
        text = self.read("INSTALL.md")
        for fragment in (
            ".claude/skills/speclock",
            ".gemini/skills/speclock",
            ".cursor/skills/speclock",
            ".agents/skills/speclock",
            ".github/skills/speclock",
            "~/.claude/skills/speclock",
            "~/.gemini/skills/speclock",
            "~/.cursor/skills/speclock",
            "~/.agents/skills/speclock",
            "~/.copilot/skills/speclock",
            "~/.gemini/config/skills/speclock",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, text)

    def test_no_stale_gemini_command_directory(self):
        for relative in ("README.md", "INSTALL.md", "SKILL.md"):
            with self.subTest(relative=relative):
                self.assertNotIn("commands/gemini", self.read(relative))

    def test_template_uses_skill_relative_validator_path(self):
        text = self.read("assets/SPEC.template.md")
        self.assertIn("<skill-dir>/scripts/validate_spec.py", text)
        self.assertNotIn("python3 scripts/validate_spec.py", text)

    def test_cursor_rule_does_not_use_parent_relative_path(self):
        self.assertNotIn(
            ".cursor/rules/../skills", self.read("adapters/speclock.mdc")
        )

    def test_each_adapter_references_its_installed_skill_path(self):
        expected = {
            "adapters/CLAUDE.md": ".claude/skills/speclock",
            "adapters/GEMINI.md": ".gemini/skills/speclock",
            "adapters/speclock.mdc": ".cursor/skills/speclock",
            "adapters/AGENTS.md": ".agents/skills/speclock",
            "adapters/copilot-instructions.md": ".github/skills/speclock",
            "adapters/antigravity-rule.md": ".agents/skills/speclock",
        }
        for relative, fragment in expected.items():
            with self.subTest(relative=relative):
                self.assertIn(fragment, self.read(relative))

    def test_no_stale_wealthforge_attribution(self):
        for path in SKILL_ROOT.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in (".md", ".mdc", ".toml", ".json") and path.name != "LICENSE":
                continue
            with self.subTest(path=path.name):
                self.assertNotIn("WealthForge", path.read_text(encoding="utf-8"))


class SecurityTests(unittest.TestCase):
    ALLOWED_MODULES = {"argparse", "re", "sys", "pathlib"}

    def test_validator_imports_standard_library_only(self):
        source = Path(validate_spec.__file__).read_text(encoding="utf-8")
        modules = re.findall(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*)", source, re.MULTILINE)
        self.assertTrue(modules)
        used = {module.split(".")[0] for module in modules}
        self.assertEqual(used - self.ALLOWED_MODULES, set())

    def test_validator_does_not_shell_out(self):
        source = Path(validate_spec.__file__).read_text(encoding="utf-8")
        banned = (
            r"\bos\.system\b",
            r"\bos\.popen\b",
            r"(?<![\w.])eval\s*\(",
            r"(?<![\w.])exec\s*\(",
            r"(?<![\w.])compile\s*\(",
            r"__import__",
        )
        for pattern in banned:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, source))


if __name__ == "__main__":
    unittest.main(verbosity=2)
