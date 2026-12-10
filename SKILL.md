---
name: speclock
description: Locks a written specification before any code is written. Use when the user asks to build a new feature, app, service, endpoint, schema migration, refactor, or any change that touches more than one file; it inspects the repo first, asks one question per turn, covers six checkpoints, and blocks edits until SPEC.md validates. Do not use for one-line typo or bug fixes, pure explanation questions, or prompts that contain --skip-speclock.
license: MIT
compatibility: Python 3.9+ (standard library only); works with Claude Code, Gemini CLI, Cursor, Codex, Copilot, and Antigravity
allowed-tools: Read Glob Grep Write Edit Bash(python3 *) Bash(python *)
metadata:
  author: Sahil Shaikh
  version: "1.1.0"
---

# SPECLOCK

Agents guess when the request is vague. This skill removes the guessing: agree on
what gets built, write it down, validate the file, then write code.

## Trigger

Use this skill when the request is one of:

- a new feature, app, service, or endpoint
- a schema change or migration
- a refactor that touches more than one file
- any change that spans several files

Do not use it, and do not mention it, when the request is:

- a one-line typo, log line, or obvious bug fix
- a question that needs an explanation, not an edit
- any prompt that contains `--skip-speclock`

## Step 1: Recon before questions

Read the repo first. Never ask what the code already answers.

Look for `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`,
`go.mod`, `prisma/schema.prisma`, `supabase/`, `migrations/`,
`docker-compose.yml`, `.github/workflows/`, `README.md`.

Note the language, framework, package manager, test command, existing auth,
existing tables, and the naming style already in use.

## Step 2: One question per turn

Ask exactly one question per message. Never send a list of questions.

- Offer 2 or 3 options, labelled `(A)`, `(B)`, `(C)`.
- Mark one option `(Recommended)` with a one-line reason.
- Always leave room for a custom answer.
- Ask 2 or 3 questions for a small feature, 5 to 7 for a full system.
- Start from `references/question-bank.md`. Do not read it word for word.

## Step 3: Cover six checkpoints

Do not lock the spec until all six are answered:

1. Scope and explicit non-goals.
2. Users, auth, and permissions.
3. Data schema and state.
4. Edge cases and failure modes: at least 3 concrete cases.
5. API, CLI, or UI contract: exact inputs and outputs.
6. Verification command and done criteria.

## Step 4: Confirm, write, and validate

When all six checkpoints are answered:

1. Post a short confirmation: decisions, non-goals, edge cases, verification
   command.
2. Ask the user to reply `lock`. Stop and wait. Do not write `SPEC.md` before
   that reply.
3. On `lock`, copy `assets/SPEC.template.md` to `./SPEC.md` in the project root.
4. Fill every section and replace every `<...>` marker.
5. Set the status line to `Status: LOCKED`.
6. Run the gate:
   `python3 <skill-dir>/scripts/validate_spec.py SPEC.md`
   On Windows without `python3`, run `python` instead. Use
   `--min-edge-cases N` (N at least 3) when the task needs more than three
   cases; the gate rejects lower values.
7. If it prints `[FAIL]`, fix the spec and run it again. Never call a spec
   locked while the gate fails.
8. On `[PASS]`, post a short summary: decisions, non-goals, edge cases,
   verification command. Then ask the user to reply `go`.
9. Only `go` starts code. `Status: LOCKED` freezes the spec; it is not
   permission to code.
10. Wait for `go`. Then create or edit only what the spec covers. If `go`
    arrives before the spec is locked, finish the lock and pass the gate first;
    never skip the gate.

## Rules

- The spec is the contract. Code the spec does not cover does not go in.
- A decision that changes later lands in the Decision Log first, then in code.
- After lock, no decision changes silently. Get explicit user confirmation, set
  the status to `DRAFT`, add a Decision Log row (date, change, why, confirmed
  by), update the affected sections, set `LOCKED`, and rerun the gate. If code
  already started, pause and get a new `go`.
- Never leave `TBD`, `TODO`, `FIXME`, `[FILL...]`, `???`, or an unresolved
  `<...>` marker in a locked spec. The validator rejects them, and it rejects
  empty required sections.
- Never invent requirements. Ask, or write the assumption into the Decision Log.
- Keep a small task to one screen of spec.

## Files

- `assets/SPEC.template.md`: the spec skeleton
- `references/question-bank.md`: questions by domain
- `references/examples.md`: three worked interrogations
- `scripts/validate_spec.py`: the gate
- `commands/`: `/speclock` and `/spec-lock` for Claude Code and Gemini CLI
- `gemini-extension.json` + `GEMINI.md`: Gemini CLI extension package
- `adapters/`: rule files for each IDE
