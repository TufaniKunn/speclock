# Question bank

Starting points, not a script. Pick the next question that closes a checkpoint.
Ask one per turn. Mark one option `(Recommended)` and say why in one line.

## How to ask

    <One question.>

    (A) <concrete option> (Recommended): <one-line reason>
    (B) <concrete option>: <one-line tradeoff>
    (C) <concrete option>: <one-line tradeoff>

    Reply with a letter, or describe what you want instead.

Skip any question the repo already answers. If `package.json` says Next.js 14
with Prisma, do not ask what the stack is.

## Web / SaaS

- **Who hits this first?** (A) Existing signed-in users (Recommended): ships
  inside the app you already have. (B) New public visitors: needs SEO and
  unauthenticated rate limits. (C) Internal team only: skip the UI for now.
- **Where does this live?** (A) New route in the existing app (Recommended):
  reuses auth, layout, and deploy. (B) Separate service: own deploy and DB.
  (C) Background job: no request path at all.
- **What does "done" look like to a user?** (A) One screen with a result
  (Recommended): smallest testable slice. (B) A full flow with states: more
  spec, more edge cases. (C) Nothing visible, only an API: contract only.
- **What is explicitly out of scope?** (A) No notifications, no bulk actions,
  no admin view (Recommended): keeps this change to two files. (B) Add
  notifications later. (C) Only the happy path, no admin tooling.
- **Which existing pattern do we copy?** (A) The newest endpoint in the repo
  (Recommended): matches current conventions. (B) A rewrite of the oldest
  module: more churn. (C) New pattern: needs a Decision Log entry.

## Auth & Security

- **Who may call this?** (A) Signed-in user, own records only (Recommended):
  reuse the session check already in the route middleware. (B) Any signed-in
  user: simpler, wider blast radius. (C) Admit an API key: new secret to store.
- **Where is the check enforced?** (A) Middleware on the route (Recommended):
  one place, hard to forget. (B) Inside the handler: explicit but repeated.
  (C) Database row-level rules: strongest, hardest to debug.
- **What happens on denial?** (A) 403 with a short error body (Recommended):
  tells the client what to do. (B) 404 to hide existence: better for private
  resources. (C) Redirect to login: web pages only.
- **How are secrets handled?** (A) Environment variables, never committed
  (Recommended): already the repo pattern. (B) A secret manager: extra setup.
  (C) A config file: do not choose this.
- **What is logged?** (A) Request id, user id, outcome (Recommended): enough to
  debug, no payloads. (B) Full request body: leaks personal data. (C) Nothing.

## Payments & Webhooks

- **Which events do we handle?** (A) Only the ones that change state here
  (Recommended): `checkout.session.completed`, `invoice.paid`, nothing else.
  (B) Every event, logged and ignored: noisy. (C) A polling job: no webhooks.
- **How do we verify the sender?** (A) Signature check with the raw body
  (Recommended): the only safe option. (B) Shared secret in a header: weaker.
  (C) No check: never.
- **What makes a webhook idempotent?** (A) Store the event id, skip a repeat
  (Recommended): retries are normal. (B) Upsert on the object id: works for
  most events. (C) Do nothing: double charges.
- **What if the handler fails halfway?** (A) Return 500 and let the provider
  retry (Recommended): retries are built in. (B) Queue and ack immediately:
  needs a worker. (C) Log and drop: lose money.
- **Test mode or live first?** (A) Test mode keys, one real card later
  (Recommended): no live money in a refactor. (B) Live keys: only with written
  approval. (C) No payment testing: unacceptable.

## Database / SQL

- **Does the schema change?** (A) Add a nullable column (Recommended): no
  backfill, no downtime. (B) New table with a foreign key: needs an index plan.
  (C) Rewrite an existing table: needs a two-step migration.
- **What is the migration order?** (A) Expand, backfill, contract (Recommended):
  old and new code run at the same time. (B) One big migration: short
  maintenance window. (C) Manual SQL: no history, no rollback.
- **Which index earns its keep?** (A) The column in the new WHERE clause
  (Recommended): matches the query you are adding. (B) Composite with the
  tenant id: only if the query filters by both. (C) No index yet: fine under
  10k rows.
- **What about existing rows?** (A) Backfill in a batched script (Recommended):
  safe on a large table. (B) Compute on read: slower, no migration. (C) Leave
  null and handle it in code: needs an edge case row.
- **What is the rollback?** (A) A reverse migration tested on a copy
  (Recommended): a plan you can run. (B) Restore from backup: data loss.
  (C) No rollback: say so out loud in the spec.

## Frontend / UI

- **What state does the screen hold?** (A) Server data plus one loading flag
  (Recommended): matches the app's existing data layer. (B) A form with local
  draft state: needs validation rules. (C) Global store: only if two screens
  share it.
- **What shows while loading?** (A) A skeleton that keeps layout stable
  (Recommended): no jump on slow networks. (B) A spinner: simplest. (C) Nothing
  until ready: feels broken.
- **What shows on error?** (A) An inline message with a retry button
  (Recommended): the user can recover without a reload. (B) A toast: easy to
  miss. (C) A full error page: too heavy for one panel.
- **Which breakpoint is the baseline?** (A) 375px then up (Recommended): the
  hard case first. (B) Desktop first: mobile breaks later. (C) One fixed width:
  internal tools only.
- **Accessibility floor?** (A) Keyboard reachable, label on every input, 4.5:1
  contrast (Recommended): passes a real audit. (B) Focus outlines only.
  (C) Defer: write it as a non-goal.

## CLI / Scripts

- **What is the invocation?** (A) `tool <verb> <target> --flag` (Recommended):
  matches POSIX habits and the existing parser. (B) Positional args only:
  fragile. (C) Interactive prompts: no scripting.
- **What does it print on success?** (A) One line per result, machine readable
  (Recommended): pipeable. (B) A pretty table: good for humans, bad for pipes.
  (C) Nothing, exit code only: poor for debugging.
- **Exit codes?** (A) 0 success, 1 failure, 2 bad usage (Recommended): standard
  and scriptable. (B) 0 or 1 only: less detail. (C) Custom codes: document them.
- **What about destructive flags?** (A) Require `--yes`, dry run by default
  (Recommended): stops accidents. (B) Prompt for confirmation: breaks in CI.
  (C) No guard: do not choose this.
- **Where does state go?** (A) A file in the repo it manages (Recommended):
  visible and diffable. (B) A temp file: gone after reboot. (C) The home
  directory: hidden side effects.
