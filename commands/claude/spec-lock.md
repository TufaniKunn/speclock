---
description: Write SPEC.md from the SPECLOCK template, run validate_spec.py, and lock the spec.
argument-hint: "[spec path, default ./SPEC.md]"
---

# /spec-lock

Target path: `$ARGUMENTS` (use `./SPEC.md` when this is empty).

The skill lives at `.claude/skills/speclock/` in the project, or at
`~/.claude/skills/speclock/` when installed globally.

## Steps

1. Read `assets/SPEC.template.md` from the skill directory.
2. If the target file already reads `Status: LOCKED`, do not overwrite it
   silently. Ask the user to confirm the change, set it to `DRAFT`, add a
   Decision Log row for the change, and then continue.
3. Write the target file from that template, with every section filled from
   the conversation so far:
   - `# SPEC: <real feature name>`
   - `Status: LOCKED`
   - `Owner:` and `Created:` with real values
   - `## Scope` and `## Non-Goals`: concrete, no hedging
   - `## Auth & Permissions`: identity source, who may read, who may write
   - `## Data Model & Contracts`: a field table plus the exact request and
     response shapes
   - `## Edge Cases`: at least three rows, each with a trigger and a behaviour
   - `## Verification Steps`: copy-pasteable commands and their expected result
   - `## Decision Log`: one row per decision made during the interrogation
4. Delete every `<...>` marker. Use no `TBD`, `TODO`, `FIXME`, `[FILL...]`,
   or `???` anywhere in the file, and leave no required section empty.
5. Run the gate and paste its output verbatim:

       python3 .claude/skills/speclock/scripts/validate_spec.py SPEC.md
       python3 ~/.claude/skills/speclock/scripts/validate_spec.py SPEC.md   # global install
       python .claude/skills/speclock/scripts/validate_spec.py SPEC.md      # Windows

6. On `[FAIL]`, fix the named problem and run it again. Do not tell the user
   the spec is locked while the gate fails.
7. On `[PASS]`, print a summary of at most eight lines: what gets built, the
   non-goals, the edge cases, and the verification command.
8. Stop and wait for `go`. Only `go` starts code, and only inside the scope
   that `SPEC.md` names. Changing a locked decision requires user confirmation,
   a Decision Log row, an updated spec, and a fresh `[PASS]`.
