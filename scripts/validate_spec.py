#!/usr/bin/env python3
"""SPECLOCK spec gate.

Validates one SPEC.md file and prints [PASS] or [FAIL].

Checks:
  1. the file exists and is UTF-8 markdown
  2. the status line reads "Status: LOCKED"
  3. every required level-2 heading is present and not empty
  4. no unresolved tokens (TBD, TODO, FIXME, [FILL...], ???, <...> markers)
  5. the Edge Cases section holds enough populated entries

Standard library only: argparse, re, sys, pathlib. No network calls, no child
processes, no dynamic code. The path comes from the command line and is
resolved before it is opened.

Usage:
    python3 validate_spec.py SPEC.md
    python3 validate_spec.py SPEC.md --min-edge-cases 5
    python3 validate_spec.py SPEC.md --quiet

Exit code 0 means locked and complete. Exit code 1 means blocked.
"""

import argparse
import re
import sys
from pathlib import Path

MIN_EDGE_CASES = 3

REQUIRED_HEADINGS = (
    "Scope",
    "Non-Goals",
    "Auth & Permissions",
    "Data Model & Contracts",
    "Edge Cases",
    "Verification Steps",
    "Decision Log",
)

HEADING_ALIASES = {
    "explicit non goals": "non goals",
    "actors permissions": "auth permissions",
    "users auth permissions": "auth permissions",
    "data schema state": "data model contracts",
    "edge cases failure modes": "edge cases",
    "verification checklist": "verification steps",
    "verification done criteria": "verification steps",
    "decision amendment log": "decision log",
}

STATUS_PATTERN = re.compile(
    r"^[ \t]*status[ \t]*:[ \t]*locked[ \t]*$", re.IGNORECASE | re.MULTILINE
)
HEADING_PATTERN = re.compile(r"^##[ \t]+(.+?)[ \t]*$", re.MULTILINE)
PLACEHOLDER_PATTERN = re.compile(
    r"\b(?:TBD|TODO|FIXME)\b|\[FILL\b[^\]]*\]|\?\?\?", re.IGNORECASE
)
LIST_ITEM_PATTERN = re.compile(r"^(?:[-*+]|\d+[.)])[ \t]+")
SEPARATOR_CELL_PATTERN = re.compile(r"^:?-{2,}:?$")
UNFILLED_PATTERN = re.compile(r"^(?:<[^<>]*>|-{2,}|\u2014+)$")
INLINE_CODE_PATTERN = re.compile(r"(`+)(?:(?!\1).)+?\1")
FENCE_PATTERN = re.compile(r"^\s*(```|~~~)")
INDENTED_CODE_PATTERN = re.compile(r"^(?: {4}|\t)")
HTML_COMMENT_PATTERN = re.compile(r"<!--.*?-->", re.DOTALL)
ANGLE_PATTERN = re.compile(r"(?<![\w])<(?![\s/!?])([^<>\n]+?)(?<!\s)>(?![\w])")
JSX_NAME_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9_]*$")
CUSTOM_ELEMENT_PATTERN = re.compile(r"^[a-z][a-z0-9._]*(?:-[a-z0-9._]+)+$")
NAMESPACED_TAG_PATTERN = re.compile(r"^[a-z][a-z0-9._]*(?::[a-z][a-z0-9._]*)+$")
ATTRIBUTE_PATTERN = re.compile(
    r"""[A-Za-z_:][A-Za-z0-9_.:-]*(?:\s*=\s*(?:"[^"]*"|'[^']*'|\{[^{}]*\}|[^\s"'<>]+))?"""
)

# Real HTML tags are allowed in prose. JSX components (capitalized names or
# custom elements with a hyphen) are allowed as well. Anything else that looks
# like <thing> or <feature name> is treated as an unresolved template marker.
HTML_TAGS = frozenset(
    """a abbr address area article aside audio b base bdi bdo blockquote body br
    button canvas caption cite code col colgroup data datalist dd del details dfn
    dialog div dl dt em embed fieldset figcaption figure footer form h1 h2 h3 h4
    h5 h6 head header hgroup hr html i iframe img input ins kbd label legend li
    link main map mark menu meta meter nav noscript object ol optgroup option
    output p param picture pre progress q rp rt ruby s samp script section select
    slot small source span strong style sub summary sup table tbody td template
    textarea tfoot th thead time title tr track u ul var video wbr""".split()
)

MAX_PLACEHOLDER_REPORTS = 5


def normalize_heading(title):
    """Lowercase words only, so 'Auth & Permissions' equals 'auth and permissions'."""
    title = re.sub(r"^\s*\d+[.)]\s*", "", title)
    words = [word for word in re.split(r"[^a-z0-9]+", title.lower()) if word]
    key = " ".join(word for word in words if word != "and")
    return HEADING_ALIASES.get(key, key)


def resolve_spec_path(raw):
    """Return (path, error). Only markdown files, always resolved."""
    if not raw or not raw.strip():
        return None, "empty spec path"
    try:
        resolved = Path(raw).resolve()
    except OSError as exc:
        return None, "cannot resolve %s: %s" % (raw, exc)
    if resolved.suffix.lower() != ".md":
        return None, "refusing to read non-markdown file: %s" % resolved
    return resolved, None


def split_sections(text):
    """Map normalized level-2 heading to its body text."""
    matches = list(HEADING_PATTERN.finditer(text))
    sections = {}
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        key = normalize_heading(match.group(1))
        if key not in sections:
            sections[key] = text[start:end]
    return sections


def section_has_content(section_text):
    """True when a section holds text, not just blanks, headings, or separators."""
    cleaned = HTML_COMMENT_PATTERN.sub("", section_text)
    for line in cleaned.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if any(character.isalnum() for character in stripped):
            return True
    return False


def cell_is_filled(cell):
    """A cell counts only when it holds real text, not a template marker."""
    text = cell.strip().strip("*_` ")
    if not text:
        return False
    if UNFILLED_PATTERN.match(text):
        return False
    return PLACEHOLDER_PATTERN.search(text) is None


def count_edge_cases(section_text):
    """Count table rows and bullets in the Edge Cases section that hold content."""
    lines = [line.strip() for line in section_text.splitlines()]
    table_rows = []
    bullets = []
    for index, line in enumerate(lines):
        if len(line) > 2 and line.startswith("|") and line.endswith("|"):
            table_rows.append((index, [cell.strip() for cell in line.strip("|").split("|")]))
        elif LIST_ITEM_PATTERN.match(line):
            bullets.append(line)

    separator_rows = set()
    for index, cells in table_rows:
        filled = [cell for cell in cells if cell]
        if filled and all(SEPARATOR_CELL_PATTERN.match(cell) for cell in filled):
            separator_rows.add(index)

    count = 0
    for index, cells in table_rows:
        if index in separator_rows or index + 1 in separator_rows:
            continue  # separator line, or the header line above it
        if len([cell for cell in cells if cell_is_filled(cell)]) >= 2:
            count += 1

    for line in bullets:
        body = LIST_ITEM_PATTERN.sub("", line).strip()
        if len(body) < 8 or PLACEHOLDER_PATTERN.search(body):
            continue
        if cell_is_filled(body):
            count += 1

    return count


def mask_code_and_comments(text):
    """Blank out code blocks, inline code, and HTML comments, keeping line numbers."""
    masked_lines = []
    fence = None
    for line in text.splitlines(keepends=True):
        if fence is not None:
            masked_lines.append(re.sub(r"[^\r\n]", " ", line))
            if line.strip().startswith(fence):
                fence = None
            continue
        fence_match = FENCE_PATTERN.match(line)
        if fence_match:
            fence = fence_match.group(1)
            masked_lines.append(re.sub(r"[^\r\n]", " ", line))
            continue
        if INDENTED_CODE_PATTERN.match(line):
            masked_lines.append(re.sub(r"[^\r\n]", " ", line))
            continue
        masked_lines.append(line)

    masked = "".join(masked_lines)
    masked = HTML_COMMENT_PATTERN.sub(
        lambda match: re.sub(r"[^\r\n]", " ", match.group(0)), masked
    )
    return INLINE_CODE_PATTERN.sub(
        lambda match: " " * len(match.group(0)), masked
    )


def attributes_are_valid(remainder):
    """True when the text after a tag name is a list of plausible attributes."""
    position = 0
    while position < len(remainder):
        if remainder[position].isspace():
            position += 1
            continue
        match = ATTRIBUTE_PATTERN.match(remainder, position)
        if match is None or match.end() == position:
            return False
        position = match.end()
    return True


def angle_content_is_allowed(content):
    """Allow HTML tags, JSX components, custom elements, autolinks, and comments."""
    text = content.strip()
    if not text:
        return False
    if text[0] in "!?":
        return True  # doctype, processing instruction, CDATA
    if text.startswith("/"):
        text = text[1:].strip()
    if text.endswith("/"):
        text = text[:-1].rstrip()
    if not text:
        return False
    if re.match(r"^(?:https?|mailto):", text, re.IGNORECASE):
        return True
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        return True

    name_match = re.match(r"[A-Za-z][A-Za-z0-9_.:-]*", text)
    if name_match is None:
        return False
    name = name_match.group(0)
    remainder = text[name_match.end() :].strip()

    if JSX_NAME_PATTERN.match(name):
        return True  # JSX component such as <Modal>
    if name.lower() in HTML_TAGS:
        return True
    if CUSTOM_ELEMENT_PATTERN.match(name) or NAMESPACED_TAG_PATTERN.match(name):
        return attributes_are_valid(remainder)
    return False


def find_placeholder_problems(text):
    """Return (problems, total_hits) for token and angle-bracket markers."""
    raw_hits = []
    for match in PLACEHOLDER_PATTERN.finditer(text):
        raw_hits.append((match.start(), match.group(0)))
    for match in ANGLE_PATTERN.finditer(mask_code_and_comments(text)):
        if angle_content_is_allowed(match.group(1)):
            continue
        raw_hits.append((match.start(), "<%s>" % match.group(1).strip()))

    raw_hits.sort(key=lambda hit: hit[0])
    problems = []
    for start, token in raw_hits[:MAX_PLACEHOLDER_REPORTS]:
        line_number = text.count("\n", 0, start) + 1
        problems.append("unresolved placeholder %r on line %d" % (token, line_number))
    return problems, len(raw_hits)


def validate_text(text, min_edge_cases=MIN_EDGE_CASES):
    """Return (problems, edge_case_count)."""
    problems = []

    if not STATUS_PATTERN.search(text):
        problems.append("status is not LOCKED (add a line: Status: LOCKED)")

    sections = split_sections(text)
    for heading in REQUIRED_HEADINGS:
        key = normalize_heading(heading)
        if key not in sections:
            problems.append("missing heading: ## %s" % heading)
        elif not section_has_content(sections[key]):
            problems.append("empty section: ## %s" % heading)

    placeholder_problems, placeholder_count = find_placeholder_problems(text)
    problems.extend(placeholder_problems)
    if placeholder_count > MAX_PLACEHOLDER_REPORTS:
        problems.append(
            "... and %d more placeholders" % (placeholder_count - MAX_PLACEHOLDER_REPORTS)
        )

    edge_cases = count_edge_cases(sections.get(normalize_heading("Edge Cases"), ""))
    if edge_cases < min_edge_cases:
        problems.append(
            "edge cases: found %d populated entries, need %d" % (edge_cases, min_edge_cases)
        )

    return problems, edge_cases


def build_parser():
    parser = argparse.ArgumentParser(
        prog="validate_spec.py",
        description="Validate a SPECLOCK SPEC.md before code changes start.",
    )
    parser.add_argument(
        "spec", nargs="?", default="SPEC.md", help="path to the spec file (default: SPEC.md)"
    )
    parser.add_argument(
        "--min-edge-cases",
        type=int,
        default=MIN_EDGE_CASES,
        metavar="N",
        help="minimum populated edge cases (default and floor: 3)",
    )
    parser.add_argument(
        "--quiet", action="store_true", help="print nothing when the spec passes"
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.min_edge_cases < MIN_EDGE_CASES:
        print("[FAIL] --min-edge-cases must be at least %d" % MIN_EDGE_CASES)
        return 1

    path, error = resolve_spec_path(args.spec)
    if error is not None:
        print("[FAIL] %s" % error)
        return 1
    if not path.is_file():
        print("[FAIL] spec file not found: %s" % path)
        return 1
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        print("[FAIL] %s is not valid UTF-8: %s" % (path, exc))
        return 1
    except OSError as exc:
        print("[FAIL] cannot read %s: %s" % (path, exc))
        return 1

    problems, edge_cases = validate_text(text, args.min_edge_cases)
    if problems:
        print("[FAIL] %s" % path)
        for problem in problems:
            print("  - %s" % problem)
        return 1

    if not args.quiet:
        print(
            "[PASS] %s: locked, %d headings, %d edge cases"
            % (path, len(REQUIRED_HEADINGS), edge_cases)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
