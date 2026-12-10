# Worked interrogations

Three transcripts. Each one shows silent recon, one question per turn, and a
validated lock. Keep answers this short.

## Example 1: CSV export endpoint in an Express app

**Turn 1**

Agent recon (no message, just reads): `package.json`, `prisma/schema.prisma`,
`src/routes/`, `src/middleware/session.ts`.

Found: Express 4, Prisma on Postgres, session cookie via `requireSession`,
test command `npm test`.

> Your app already gates routes with `requireSession`, and invoices have
> `userId` and `issuedAt`. Who should be able to call the export?
>
> (A) The signed-in owner, own invoices only (Recommended): reuses
> `requireSession` and the `userId` filter you already use on the list page.
> (B) Any signed-in user on the team: same code, wider read access.
> (C) An API key for accounting tools: needs a new key store.
>
> Reply with a letter, or describe what you want instead.

User: `A`

**Turn 2**

> Big accounts make this slow. What should happen above 10,000 rows?
>
> (A) Stream rows straight to the response (Recommended): no job table, no new
> infra, memory stays flat. (B) Return 202 with a job id and download later:
> needs a worker and storage. (C) Cap the export at 10,000 rows: simplest, but
> big accounts get a truncated file.
>
> Reply with a letter.

User: `A`

**Turn 3**

> What is the acceptance command for this? Your repo uses Jest.
>
> (A) `npm test -- export` plus one curl with an expired cookie (Recommended):
> covers the route and the 401 you already have a helper for. (B) A Playwright
> click-through: slower, but proves the button. (C) Manual check only.
>
> Reply with a letter.

User: `A`

**Lock**

User: `lock`

Agent writes `./SPEC.md` from `assets/SPEC.template.md`, sets
`Status: LOCKED`, runs:

    python3 .claude/skills/speclock/scripts/validate_spec.py SPEC.md
    [PASS] SPEC.md: locked, 7 headings, 4 edge cases

> Locked:
> - `GET /invoices/export.csv`, owner-scoped, streamed, no cap
> - Not doing: PDF, email, scheduled exports
> - Edge cases: no rows, over 10k rows, expired session, bad date range
> - Verify: `npm test -- export`; expired cookie returns 401
>
> Reply `go` and I start on `src/routes/invoices.ts`.

## Example 2: Make a column NOT NULL on a 40M-row table

**Turn 1**

Agent recon: `migrations/`, `models/orders.py`, `docker-compose.yml`.

Found: Django with plain SQL migrations, Postgres 15, deploy runs migrations
before the new code starts.

> `orders.customer_id` is nullable in every migration I can see. Is the goal to
> enforce it for new rows, or for all existing rows too?
>
> (A) All rows, expanded then backfilled then constrained (Recommended): the
> app keeps serving during the change. (B) New rows only: a check constraint
> would break old writes. (C) Leave it nullable and validate in the app: no
> migration, weaker guarantee.
>
> Reply with a letter.

User: `A`

**Turn 2**

> What about the rows with no customer today? I count 1,204 with a null.
>
> (A) Backfill from `orders.account_id` where possible, delete the rest
> (Recommended): 1,190 recoverable, 14 are test rows. (B) Fail the migration
> and clean up by hand first: slower, safer review. (C) Set a placeholder
> customer id: keeps data, hides a real gap.
>
> Reply with a letter.

User: `A`

**Turn 3**

> How do we prove this is safe before it touches production?
>
> (A) Restore a dump into staging, run all three steps, then check row counts
> (Recommended): catches the lock behaviour the docs never mention. (B) Run on
> a small copy: fast, may miss lock timeouts. (C) Trust the migration plan.
>
> Reply with a letter.

User: `A`

**Lock**

User: `lock`

    python3 .claude/skills/speclock/scripts/validate_spec.py SPEC.md
    [PASS] SPEC.md: locked, 7 headings, 5 edge cases

> Locked: three migrations (`add nullable`, `backfill batched by 5k`,
> `set not null`), rollback script for step 3, staging replay as the gate.
> Not doing: a rewrite of `orders`, or touching `invoices.customer_id`.
> Reply `go` to start the first migration file.

## Example 3: CLI that prunes build artifacts

**Turn 1**

Agent recon: `pyproject.toml`, `tools/`, `README.md`.

Found: Python 3.11, `click` 8, entry point `wf`, existing tests in
`tools/tests/` with pytest.

> The repo already uses `click`, so this can be a subcommand of `wf`. What
> should `wf prune` delete by default?
>
> (A) Artifacts older than 14 days, dry run first (Recommended): matches the
> cleanup policy in the README and cannot surprise anyone. (B) Everything in
> `build/` on every run: fast, deletes fresh work. (C) Only what `--path`
> names: explicit but noisy.
>
> Reply with a letter.

User: `A`

**Turn 2**

> How does someone make it actually delete?
>
> (A) `--apply`, dry run is the default (Recommended): one flag, no prompt,
> works in CI. (B) An interactive `y/N` prompt: friendly, breaks in scripts.
> (C) A `--force` that also skips the age check: too sharp.
>
> Reply with a letter.

User: `A`

**Turn 3**

> The tool prints results. What shape?
>
> (A) One line per path, then a total (Recommended): greppable and readable.
> (B) Rich table: nicer, adds a dependency. (C) Silent: hard to debug.
>
> Reply with a letter.

User: `A`

**Lock**

User: `lock`

    python3 .claude/skills/speclock/scripts/validate_spec.py SPEC.md
    [PASS] SPEC.md: locked, 7 headings, 3 edge cases

> Locked: `wf prune [--days 14] [--apply]`, dry run default, exit 0 on success,
> 2 on bad usage. Not doing: remote cleanup, `--force`, rich output.
> Reply `go` and I add the subcommand and its tests.
