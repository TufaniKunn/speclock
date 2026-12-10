---
description: Start or resume a SPECLOCK interrogation before planning, editing, or planning files.
argument-hint: "[task description | resume | --skip-speclock]"
---

# /speclock

Arguments: `$ARGUMENTS`

The skill lives at `.claude/skills/speclock/` in the project, or at
`~/.claude/skills/speclock/` when it was installed globally. Read its `SKILL.md`
before you do anything else, and use the paths in it as written.

## Skip path

If the arguments contain `--skip-speclock`, answer with one line, "SPECLOCK
skipped", and handle the request normally. Do not create `SPEC.md`.

## Resume path

If the arguments are empty or `resume`:

1. Look for `./SPEC.md`.
2. If it is missing, ask one question: "What do you want to build?" Then stop.
3. If it exists with `Status: DRAFT`, read it and find the first empty section
   or leftover `<...>` marker. Ask the next question for that gap, in the
   single-question format below. Then stop and wait.
4. If it reads `Status: LOCKED`, say the spec is already locked and ask whether
   to change a decision (A), start the work (B), or stop (C). A change follows
   the amendment rule: confirm it, set `DRAFT`, add a Decision Log row, update,
   relock, and rerun the gate. Choosing B counts as `go` only after the gate
   passes.

## Interrogation path

Otherwise, treat `$ARGUMENTS` as the task.

1. Recon silently. Read `package.json`, `pyproject.toml`, `Cargo.toml`,
   `go.mod`, `prisma/schema.prisma`, `supabase/`, `migrations/`,
   `.github/workflows/`, `README.md` when present. Do not ask anything the
   repo already answers.
2. Ask exactly one question in this message. Give 2 or 3 options as `(A)`,
   `(B)`, `(C)`, mark one `(Recommended)` with a one-line reason, and invite a
   custom answer.
3. On each reply, ask the next question for the next open checkpoint. Small
   feature: 2 or 3 questions. Full system: 5 to 7.
4. Cover all six checkpoints: scope and non-goals; users, auth, and
   permissions; data schema and state; edge cases and failure modes (at least
   three); API, CLI, or UI contract; verification command and done criteria.
5. When everything is answered, post a short confirmation of the decisions,
   non-goals, edge cases, and verification command. Say: "Reply `lock` and I
   will write and validate `SPEC.md`." Then stop.
6. On `lock`, follow the `/spec-lock` steps yourself: write the file, set
   `Status: LOCKED`, run the gate, fix every `[FAIL]`, and paste the passing
   output. Then summarise and wait for `go`.
7. Do not edit code until the gate prints `[PASS]` and the user replies `go`.
   `lock` authorises the spec file only; it never starts code. If `go` arrives
   before the spec is locked, finish the lock and gate first.

The user can also run `/spec-lock` directly to write and validate the spec;
that command also stops and waits for `go`. Do not write `SPEC.md` before
`lock` or an explicit request to lock.
