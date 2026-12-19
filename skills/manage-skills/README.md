# manage-skills

Each machine pulls a configuration repository into `~/.agent-configs`. A profile
selects a native global skills lock and providers. Only an explicit sync changes
installed skills. Git publication belongs to the user or agent.

## Bootstrap

Install Git, Node.js with npx, uv and gh. Run `gh auth login` and
`gh auth setup-git`. Review the helper source and use its full Git commit in
place of REVISION. Replace OWNER/CONFIG and dev with your repo and profile.

```sh
bootstrap=https://raw.githubusercontent.com/AKuederle/skills/REVISION/skills/manage-skills/scripts/agent-sync.py
uv run "$bootstrap" init --repo OWNER/CONFIG --profile dev
cd ~/.agent-configs
uv run "$bootstrap" check
# Resolve conflicts before applying
uv run "$bootstrap" sync
```

Init verifies tools, authentication and origin, clones or fast-forwards main and
writes only the ignored `.local.toml` selection. It preserves an existing selection.
Without --profile on a new device it tries an exact hostname match. Multiple
devices can select the same profile. No device ID or credentials go into Git.

Include manage-skills in your machine locks to bootstrap it during first sync.
After that, use the installed helper. It updates itself last.

```sh
sync_script="$HOME/.agents/skills/manage-skills/scripts/agent-sync.py"
uv run "$sync_script" profile list
uv run "$sync_script" profile show
uv run "$sync_script" profile switch build
uv run "$sync_script" profile switch build --confirm
```

Switch previews the target against this device. Confirmation writes the selection
without installing or removing anything. A missing or retired profile blocks sync.

## Create a configuration or register another profile

Start a GitHub repository with main, a root `.gitignore` containing
`/.local.toml`, and `config.toml` like this:

```toml
[machines.dev]
agents = ["codex", "antigravity"]
```

On a setup branch at the checkout root, use the reviewed bootstrap script to
create the first lock. After the helper has reached its default branch, run
`uv run "$bootstrap" add AKuederle/skills manage-skills dev`.
Review and merge the configuration PR before init. To add a profile later use
`profile register build --inherit dev` on a branch. It copies the selected
providers and lock for review. Adjust providers in config.toml as needed.
Publish through a PR, then initialize the new machine.

## Routine management

Run from the operational checkout. Use separate development clones for
infrastructure experiments. Check every accessible device before changes.
Status is local. Check also compares GitHub directory trees at the pinned
commit and default branch. Report unknown results, conflicts and missing skills.

```sh
uv run "$sync_script" status
uv run "$sync_script" check
uv run "$sync_script" import
```

Import previews global GitHub pins. On a branch, `import --apply` adds eligible
entries to the active profile without replacing existing selections. Review
untracked skills and older entries without commits individually. Import reads
recorded metadata and checks file presence. It does not verify local content.

From clean main, fast-forward and create a feature branch. Examples of selection
changes follow. Omit targets for the active profile, list targets or use --all.

```sh
uv run "$sync_script" add vercel-labs/agent-skills web-design-guidelines dev build
uv run "$sync_script" update web-design-guidelines --all
uv run "$sync_script" remove web-design-guidelines build
```

Add and update resolve one GitHub skill in a disposable home through the global
Skills CLI. They preserve unrelated pins and skip unchanged skill directories.
Credentials stay local. Review generated files under `machines/PROFILE/.skill-lock.json`.
Commit only intended changes and push the branch. Open a PR and follow the
authorization rules in SKILL.md. After merge, return to clean main.

## Apply

```sh
uv run "$sync_script" sync
```

Sync requires the registered operational checkout, clean main tracking origin/main,
no unpublished commits and an exclusive lock. It runs a fast-forward-only pull
before reading the profile. A failed pull stops installation. `sync --no-pull`
skips the Git transfer for testing. Missing skills may still require network access.
A provider conflict blocks all installs. A later installation failure may leave
earlier skills applied. Fix the issue and rerun. Removal stops management and
leaves local files alone. Back up edits before upgrades. Status checks metadata
and paths, not file contents.

The shared folder is `~/.agents/skills` for Codex. Selected providers use links
at `~/.gemini/config/skills` (antigravity) and `~/.claude/skills` (claude-code).
Missing links trigger repair. Independent copies require manual review.

## Delivery after merge

Try immediate sync on reachable, targeted machines. Offline devices are pending.
On each Linux device, after the first successful sync, enable the user timer
with the installed helper. Verify the unit PATH includes uv, gh, git, node and
npx and that GitHub credentials work in the user service environment.

```sh
units="$HOME/.config/systemd/user"
mkdir -p "$units"
ln -s "$HOME/.agents/skills/manage-skills/templates/agent-sync.service" "$units/"
ln -s "$HOME/.agents/skills/manage-skills/templates/agent-sync.timer" "$units/"
systemctl --user daemon-reload
systemctl --user enable --now agent-sync.timer
systemctl --user list-timers agent-sync.timer
```

Every quarter hour, sync --scheduled defers busy checkouts and clean feature branches.
A dirty checkout fails the update on any branch and records the error in the user journal. On clean main it compares the remote tip with HEAD and the last
successful profile and revision in Git's local metadata. A match avoids both
pull and installation. Failed installs are retried. Manual sync always checks
the installed files. A missed timer runs when the user manager resumes.
Inspect the user service journal from any directory with
`uv run "$sync_script" logs --since today -n 100`. The default is 50 entries.
Resolve dirty files with the owner, then retry. Never reset or stash automatically. Disable with
`systemctl --user disable --now agent-sync.timer`. Reload systemd after
updating the templates. Optional settings outside the skill locks are separate.

Run offline tests here with
`uv run --python '>=3.11' --no-project python -m unittest discover -s tests`.
