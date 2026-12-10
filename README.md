# SPECLOCK

A spec gate for coding agents. It asks one question at a time, writes
`SPEC.md`, validates the file, and blocks code edits until the spec is locked.

Works with Claude Code, Gemini CLI, Cursor, Codex, Copilot, and Antigravity.

## The problem

You ask an agent for "a CSV export endpoint". It writes a route, guesses the
auth model, adds an unbounded query, and forgets pagination. Twenty minutes
later you are reviewing a diff you did not ask for. The prompt was one
sentence; the missing decisions were a dozen.

SPECLOCK moves those decisions in front of the code. The agent reads the repo,
asks one focused question per turn, and writes the answers to a file that a
script checks. If the file is vague, the gate fails and no code is written.

## The six checkpoints

Every lock closes these:

1. **Scope and non-goals**. What ships, and what explicitly does not.
2. **Users, auth, and permissions**. Who may call it, and where that is
   enforced.
3. **Data schema and state**. Fields, types, migrations, what changes on disk.
4. **Edge cases and failure modes**. At least three concrete cases with a
   trigger and an expected behaviour.
5. **API, CLI, or UI contract**. Exact inputs, outputs, and error shapes.
6. **Verification and done criteria**. The commands a reviewer runs.

## Example

Request: `add a CSV export to the invoices page`

```
Agent: Your app already gates routes with requireSession, and invoices have
userId and issuedAt. Who should be able to call the export?

(A) The signed-in owner, own invoices only (Recommended): reuses requireSession
    and the userId filter you already use on the list page.
(B) Any signed-in user on the team: same code, wider read access.
(C) An API key for accounting tools: needs a new key store.

Reply with a letter, or describe what you want instead.

You: A

Agent: Big accounts make this slow. What happens above 10,000 rows?

(A) Stream rows straight to the response (Recommended): no job table, no new
    infra, memory stays flat.
(B) Return 202 with a job id and download later: needs a worker and storage.
(C) Cap the export at 10,000 rows: simplest, but big accounts get a short file.

You: A

Agent: What is the acceptance command? Your repo uses Jest.

(A) npm test -- export plus one curl with an expired cookie (Recommended):
    covers the route and the 401 helper you already have.
(B) A Playwright click-through: slower, but proves the button.
(C) Manual check only.

You: A

Agent: Ready to lock. Decisions: owner-only CSV export, streamed rows, no
       row cap, expired cookies return 401. Reply `lock` and I will write and
       validate SPEC.md.

You: lock

Agent: $ python3 .claude/skills/speclock/scripts/validate_spec.py SPEC.md
       [PASS] SPEC.md: locked, 7 headings, 4 edge cases

Locked:
- GET /invoices/export.csv, owner-scoped, streamed, no row cap
- Not doing: PDF, emailed exports, scheduled exports
- Edge cases: no rows, over 10k rows, expired session, bad date range
- Verify: npm test -- export, then a curl with an expired cookie

Reply `go` and I start on src/routes/invoices.ts.
```

Three questions. One file. No invented requirements. More transcripts are in
`references/examples.md`.

## What it does not do

- It does not block a one-line typo or bug fix.
- It does not block a question that only needs an explanation.
- It does not run when the prompt contains `--skip-speclock`.
- It does not pick your stack. It reads the repo and asks the rest.

## Install

Full commands, project and global, are in [INSTALL.md](INSTALL.md).

| IDE | Project files | Global files |
| --- | --- | --- |
| Claude Code | `.claude/skills/speclock/` + `.claude/commands/` | `~/.claude/skills/speclock/` + `~/.claude/commands/` |
| Gemini CLI | `.gemini/skills/speclock/` + `.gemini/commands/*.toml` | `~/.gemini/skills/speclock/` + `~/.gemini/commands/` |
| Cursor | `.cursor/skills/speclock/` + `.cursor/rules/speclock.mdc` | `~/.cursor/skills/speclock/` + `~/.cursor/rules/speclock.mdc` |
| Codex | `.agents/skills/speclock/` + `AGENTS.md` (append `adapters/AGENTS.md`) | `~/.agents/skills/speclock/` + `~/.codex/AGENTS.md` |
| Copilot | `.github/skills/speclock/` + `.github/copilot-instructions.md` | `~/.copilot/skills/speclock/` (no global instruction file) |
| Antigravity | `.agents/skills/speclock/` + `.agents/rules/speclock.md` | `~/.gemini/config/skills/speclock/` + `~/.gemini/config/rules/speclock.md` |

The Gemini CLI package can also be installed as an extension. The manifest is
at the package root, the two commands are in `commands/`, and the context file
is `GEMINI.md`:

```bash
gemini extensions install /path/to/speclock
gemini extensions link /path/to/speclock       # development checkout
```

Short version for Claude Code:

```bash
mkdir -p .claude/skills .claude/commands
cp -R speclock .claude/skills/speclock
cp speclock/commands/claude/*.md .claude/commands/
```

Then `/speclock add a CSV export to the invoices page`. After the questions,
reply `lock` to write and validate the spec; reply `go` only after `[PASS]` to
start code.

## Validation

```bash
python3 speclock/scripts/validate_spec.py SPEC.md
python3 speclock/scripts/validate_spec.py SPEC.md --min-edge-cases 5
python3 speclock/scripts/validate_spec.py SPEC.md --quiet
```

Exit `0` prints `[PASS]` and means the spec is locked and complete. Exit `1`
prints `[FAIL]` with one line per problem: wrong status; a missing or empty
`##` heading; an unresolved `TBD`/`TODO`/`FIXME`/`[FILL...]`/`???` token; an
unresolved `<...>` marker; or too few populated edge cases. HTML tags, JSX
components, generics, autolinks, and angle brackets inside code are allowed.
`--min-edge-cases` raises the bar above three; values below `3` are rejected.
On Windows use `python` in place of `python3`.

## Security

`scripts/validate_spec.py` is the only executable code in this package.

- Python 3.9+ standard library only: `argparse`, `re`, `sys`, `pathlib`.
- No network module, no HTTP client, no sockets.
- No subprocess, no shell command, no dynamic code.
- Reads one UTF-8 file, whose path comes from the command line. It writes
  nothing.
- Resolves the path with `Path.resolve()` and refuses anything that is not a
  `.md` file, so it cannot be pointed at `.env` or a key file.
- Every file it is given is read as UTF-8 and validated; a non-UTF-8 file
  fails instead of being guessed.

`scripts/test_validate_spec.py` enforces the import allowlist and the banned
call patterns, so a later change that adds `subprocess` or `urllib` fails the
test run.

```bash
python3 speclock/scripts/test_validate_spec.py
```

## Layout

```
speclock/
  SKILL.md                     skill instructions and frontmatter
  GEMINI.md                    Gemini CLI extension context
  gemini-extension.json        Gemini CLI extension manifest
  assets/SPEC.template.md      the spec skeleton
  references/question-bank.md  questions by domain
  references/examples.md       three worked interrogations
  scripts/validate_spec.py     the gate
  scripts/test_validate_spec.py
  commands/speclock.toml       Gemini /speclock (also the extension command)
  commands/spec-lock.toml      Gemini /spec-lock (also the extension command)
  commands/claude/             Claude /speclock and /spec-lock
  adapters/                    rule files for each IDE
  INSTALL.md
  LICENSE
```

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Sahil Shaikh.
