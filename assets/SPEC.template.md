# SPEC: <feature name>

Status: DRAFT
Owner: <person or team>
Created: <YYYY-MM-DD>

Replace every `<...>` marker and every empty section. When this file is correct,
change the status line to `Status: LOCKED` and run the validator from the
installed skill directory:

    python3 <skill-dir>/scripts/validate_spec.py SPEC.md

`<skill-dir>` is `.claude/skills/speclock`, `.gemini/skills/speclock`,
`.cursor/skills/speclock`, `.agents/skills/speclock`, or
`.github/skills/speclock`, depending on the agent. Use `python` on Windows
without `python3`.

## Scope

One paragraph: what this change does, for whom, and where it lives (service,
route, table, command). Name the files or modules it touches.

- Build: <thing 1>
- Build: <thing 2>

## Non-Goals

Things a reader might expect but we are not doing in this change. Be specific;
"not now" without a reason is not a non-goal.

- <non-goal 1>
- <non-goal 2>

## Auth & Permissions

Who can call this, and what stops everyone else. State the identity source
(session, token, API key, none) and the role or ownership check.

- Anonymous access: <allowed or denied, and where that is enforced>
- Roles: <who may read, who may write>
- Failure response: <status code and body shape>

## Data Model & Contracts

Every input and output, with types. Add a migration note if the schema changes.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| <field> | <type> | <yes/no> | <constraint> |

Endpoint or command:

    <METHOD> <path>
    request:  <shape>
    response: <shape>
    errors:   <status -> meaning>

## Edge Cases

At least three concrete cases. Each row names the trigger and the exact
behaviour, so a reviewer can test it without asking.

| Case | Trigger | Expected behavior |
| --- | --- | --- |
| <case> | <input or state that causes it> | <what the system does> |

## Verification Steps

The commands a reviewer runs to accept this work. Copy them exactly.

1. `<command>` returns <expected result>
2. `<command>` returns <expected result>
3. <manual check, with the exact click path or URL>

## Decision Log

One row per decision. When a decision changes, add a row; do not rewrite history.

| Date | Decision | Why |
| --- | --- | --- |
| <YYYY-MM-DD> | <what we chose> | <reason or constraint> |
