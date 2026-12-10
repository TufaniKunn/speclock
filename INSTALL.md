# Install

Two scopes. A project install keeps the skill and rules in the repo and commits
them. A global install applies them to every repo on the machine.

Replace the `SPECLOCK` path with your checkout. On Windows, run the PowerShell
blocks in PowerShell 5.1 or later.

Every target below gets a full copy of the skill, not only the rule file, so
the template and the validator exist at the path the rule names.

## Project install

### bash

```bash
cd /path/to/your/project
SPECLOCK=/path/to/speclock

# Claude Code: skill plus two commands
mkdir -p .claude/skills/speclock .claude/commands
cp -R "$SPECLOCK"/. .claude/skills/speclock/
cp "$SPECLOCK/commands/claude/speclock.md" .claude/commands/
cp "$SPECLOCK/commands/claude/spec-lock.md" .claude/commands/

# Gemini CLI: skill plus two TOML commands
mkdir -p .gemini/skills/speclock .gemini/commands
cp -R "$SPECLOCK"/. .gemini/skills/speclock/
cp "$SPECLOCK/commands/speclock.toml" .gemini/commands/
cp "$SPECLOCK/commands/spec-lock.toml" .gemini/commands/

# Cursor: rule plus skill
mkdir -p .cursor/rules .cursor/skills/speclock
cp "$SPECLOCK/adapters/speclock.mdc" .cursor/rules/speclock.mdc
cp -R "$SPECLOCK"/. .cursor/skills/speclock/

# Codex and Antigravity share .agents/skills
mkdir -p .agents/skills/speclock .agents/rules
cp -R "$SPECLOCK"/. .agents/skills/speclock/
cat "$SPECLOCK/adapters/AGENTS.md" >> AGENTS.md
cp "$SPECLOCK/adapters/antigravity-rule.md" .agents/rules/speclock.md

# Copilot: instructions plus skill
mkdir -p .github/skills/speclock
cp "$SPECLOCK/adapters/copilot-instructions.md" .github/copilot-instructions.md
cp -R "$SPECLOCK"/. .github/skills/speclock/

# Optional: always-on Gemini rule in the project context
cat "$SPECLOCK/adapters/GEMINI.md" >> GEMINI.md
```

### PowerShell

```powershell
Set-Location C:\path\to\your\project
$Speclock = "C:\path\to\speclock"

# Directories
New-Item -ItemType Directory -Force .claude\skills\speclock, .claude\commands,
  .gemini\skills\speclock, .gemini\commands, .cursor\skills\speclock,
  .cursor\rules, .agents\skills\speclock, .agents\rules,
  .github\skills\speclock | Out-Null

# Claude Code
Copy-Item -Recurse -Force "$Speclock\*" .claude\skills\speclock
Copy-Item -Force "$Speclock\commands\claude\speclock.md" .claude\commands\
Copy-Item -Force "$Speclock\commands\claude\spec-lock.md" .claude\commands\

# Gemini CLI
Copy-Item -Recurse -Force "$Speclock\*" .gemini\skills\speclock
Copy-Item -Force "$Speclock\commands\speclock.toml" .gemini\commands\
Copy-Item -Force "$Speclock\commands\spec-lock.toml" .gemini\commands\

# Cursor
Copy-Item -Force "$Speclock\adapters\speclock.mdc" .cursor\rules\speclock.mdc
Copy-Item -Recurse -Force "$Speclock\*" .cursor\skills\speclock

# Codex and Antigravity
Copy-Item -Recurse -Force "$Speclock\*" .agents\skills\speclock
Get-Content "$Speclock\adapters\AGENTS.md" | Add-Content AGENTS.md
Copy-Item -Force "$Speclock\adapters\antigravity-rule.md" .agents\rules\speclock.md

# Copilot
Copy-Item -Force "$Speclock\adapters\copilot-instructions.md" .github\copilot-instructions.md
Copy-Item -Recurse -Force "$Speclock\*" .github\skills\speclock

# Optional: always-on Gemini rule in the project context
Get-Content "$Speclock\adapters\GEMINI.md" | Add-Content GEMINI.md
```

## Global install

### bash

```bash
SPECLOCK=/path/to/speclock

# Claude Code
mkdir -p ~/.claude/skills/speclock ~/.claude/commands
cp -R "$SPECLOCK"/. ~/.claude/skills/speclock/
cp "$SPECLOCK/commands/claude/speclock.md" ~/.claude/commands/
cp "$SPECLOCK/commands/claude/spec-lock.md" ~/.claude/commands/

# Gemini CLI
mkdir -p ~/.gemini/skills/speclock ~/.gemini/commands
cp -R "$SPECLOCK"/. ~/.gemini/skills/speclock/
cp "$SPECLOCK/commands/speclock.toml" ~/.gemini/commands/
cp "$SPECLOCK/commands/spec-lock.toml" ~/.gemini/commands/

# Cursor
mkdir -p ~/.cursor/skills/speclock ~/.cursor/rules
cp -R "$SPECLOCK"/. ~/.cursor/skills/speclock/
cp "$SPECLOCK/adapters/speclock.mdc" ~/.cursor/rules/speclock.mdc

# Codex
mkdir -p ~/.agents/skills/speclock ~/.codex
cp -R "$SPECLOCK"/. ~/.agents/skills/speclock/
cat "$SPECLOCK/adapters/AGENTS.md" >> ~/.codex/AGENTS.md

# Copilot personal skill (there is no global instruction file)
mkdir -p ~/.copilot/skills/speclock
cp -R "$SPECLOCK"/. ~/.copilot/skills/speclock/

# Antigravity
mkdir -p ~/.gemini/config/skills/speclock ~/.gemini/config/rules
cp -R "$SPECLOCK"/. ~/.gemini/config/skills/speclock/
cp "$SPECLOCK/adapters/antigravity-rule.md" ~/.gemini/config/rules/speclock.md
```

### PowerShell

```powershell
$Speclock = "C:\path\to\speclock"

# Claude Code
New-Item -ItemType Directory -Force $HOME\.claude\skills\speclock, $HOME\.claude\commands | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.claude\skills\speclock
Copy-Item -Force "$Speclock\commands\claude\speclock.md" $HOME\.claude\commands\
Copy-Item -Force "$Speclock\commands\claude\spec-lock.md" $HOME\.claude\commands\

# Gemini CLI
New-Item -ItemType Directory -Force $HOME\.gemini\skills\speclock, $HOME\.gemini\commands | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.gemini\skills\speclock
Copy-Item -Force "$Speclock\commands\speclock.toml" $HOME\.gemini\commands\
Copy-Item -Force "$Speclock\commands\spec-lock.toml" $HOME\.gemini\commands\

# Cursor
New-Item -ItemType Directory -Force $HOME\.cursor\skills\speclock, $HOME\.cursor\rules | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.cursor\skills\speclock
Copy-Item -Force "$Speclock\adapters\speclock.mdc" $HOME\.cursor\rules\speclock.mdc

# Codex
New-Item -ItemType Directory -Force $HOME\.agents\skills\speclock, $HOME\.codex | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.agents\skills\speclock
Get-Content "$Speclock\adapters\AGENTS.md" | Add-Content $HOME\.codex\AGENTS.md

# Copilot personal skill
New-Item -ItemType Directory -Force $HOME\.copilot\skills\speclock | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.copilot\skills\speclock

# Antigravity
New-Item -ItemType Directory -Force $HOME\.gemini\config\skills\speclock, $HOME\.gemini\config\rules | Out-Null
Copy-Item -Recurse -Force "$Speclock\*" $HOME\.gemini\config\skills\speclock
Copy-Item -Force "$Speclock\adapters\antigravity-rule.md" $HOME\.gemini\config\rules\speclock.md
```

## Gemini CLI extension

The package root is a valid Gemini CLI extension. `gemini-extension.json`
points at `GEMINI.md`; `commands/speclock.toml` and
`commands/spec-lock.toml` load as `/speclock` and `/spec-lock`; the template
and validator ship in the same extension directory.

```bash
gemini extensions install /path/to/speclock
gemini extensions link /path/to/speclock     # development checkout
```

Restart the Gemini session after install or update. Update a copy install with:

```bash
gemini extensions update speclock
```

## Notes

- **Copilot** has no global instruction file. A personal skill in
  `~/.copilot/skills/speclock/` still triggers from its description.
- **Codex and Antigravity** both read skills from `.agents/skills`. Codex
  reads `AGENTS.md`; Antigravity reads `.agents/rules`. The commands above set
  up both. Append the Codex rule once; a second append duplicates it.
- **Cursor** rules and skills in `~/.cursor/` apply to every workspace. Delete
  the folders to remove them.
- **Gemini CLI** also accepts the same skill from `.gemini/skills` or
  `~/.gemini/skills`, so project and global command installs work without the
  extension.
- A project-level copy wins over a global copy when both exist, so a team can
  pin a version in the repo.

## Check the install

Run the test file from the copy you installed. Examples:

```bash
python3 .claude/skills/speclock/scripts/test_validate_spec.py
python3 .agents/skills/speclock/scripts/test_validate_spec.py
python3 .github/skills/speclock/scripts/test_validate_spec.py
python .claude/skills/speclock/scripts/test_validate_spec.py     # Windows without python3
```

A global install runs from `~/.claude/skills/speclock/scripts/`,
`~/.agents/skills/speclock/scripts/`, or the matching global skill path.

Then, in an agent session:

```
/speclock add a CSV export to the invoices page
```

The agent should read the repo, then ask exactly one question with `(A)`, `(B)`,
`(C)` and one option marked `(Recommended)`. After the questions, reply `lock`
to write and validate `SPEC.md`; reply `go` only after `[PASS]` to start code.
