# manage-skills

Keep global skills at selected GitHub commits across computers. Each computer pulls
a separate configuration checkout. Only that checkout contains machine lockfiles.

## Set up a new computer

Install Git, Node.js with npx, uv and the GitHub CLI. Run `gh auth login` and
`gh auth setup-git` for restricted sources. The helper uses the GitHub CLI
credential helper for HTTPS Git operations and disables Skills telemetry.
Keep production separate from development. Reuse clones only for their intended role.
For bootstrap, clone the helper source separately and check out a reviewed release
commit. Skip this step when a managed helper is already available.
Replace OWNER/CONFIG with your configuration repository. The standard configuration
directory is `~/.agent-configs`.

```sh
mkdir -p "$HOME/.local/share"
gh repo clone AKuederle/skills "$HOME/.local/share/manage-skills"
git -C "$HOME/.local/share/manage-skills" checkout --detach REVIEWED_SHA
gh repo clone OWNER/CONFIG "$HOME/.agent-configs"
sync_script="$HOME/.local/share/manage-skills/skills/manage-skills/scripts/agent-sync.py"
cd "$HOME/.agent-configs"
```

For a new repository, in the development checkout only, create `config.toml` with a section per machine.

```toml
[machines.dev]
agents = ["codex", "claude-code", "antigravity"]

[machines.build]
agents = ["codex"]
```

## Check before every management task

Run `uv run "$sync_script" check dev` on the corresponding machine. This read-only
check uses GitHub trees to compare the pinned skill directory with the default branch.
Report missing skills, conflicts, changed sources and unavailable checks.
A new machine without a lock needs its first selection. Do not refresh unrelated pins.

## Publish a selection

```sh
# Separate development clone, only needed on authoring computers
mkdir -p "$HOME/Documents/repos/github"
gh repo clone OWNER/CONFIG "$HOME/Documents/repos/github/agent-config"
cd "$HOME/Documents/repos/github/agent-config"
git switch -c pin-design-skill
uv run "$sync_script" add vercel-labs/agent-skills web-design-guidelines dev build
git diff -- machines
git add machines/dev/.skill-lock.json machines/build/.skill-lock.json
git diff --cached
git commit -m "Pin web design skill"
git push -u origin HEAD
gh pr create --fill
```

The helper resolves one GitHub skill in a temporary home using the global Skills
CLI. It writes that entry to each selected machine and preserves other pins.
Use the same owner/repository syntax for any GitHub repository you can read.
Review skill contents before trusting a revision. Lockfiles reveal source names
and paths, so limit access appropriately.

```sh
uv run "$sync_script" update web-design-guidelines dev
uv run "$sync_script" remove web-design-guidelines build
```

Update follows the source's default branch. Remove drops the selection only.
Report remaining local copies. Never manually install except for explicitly requested disposable tests.

Use PRs for all persistent changes. Ask before merging unless authorized.
An explicit request to install a named skill on named machines authorizes the
scoped configuration merge after review and successful checks.

## Restore on the target after merge

```sh
cd "$HOME/.agent-configs"
# Stop if dirty or on another branch. Never edit or switch branches here.
test "$(git branch --show-current)" = main && test -z "$(git status --porcelain)" || exit 1
git pull --ff-only
uv run "$sync_script" status dev
uv run "$sync_script" sync dev
```

Status prints JSON. Sync installs missing or outdated pins from commit-specific
GitHub URLs. It skips unrelated skills and reports same-name source conflicts.
It can overwrite edits to managed skills during upgrades. Status checks recorded
commits and file presence, not file contents. Use standard home paths. The CLI keeps the shared
copy in `~/.agents/skills` for Codex and links it into
[Claude Code](https://code.claude.com/docs/en/skills) at `~/.claude/skills`
and [Antigravity](https://antigravity.google/docs/skills/) at
`~/.gemini/config/skills` when selected. A missing link triggers a reinstall.
An independent directory or link to a different source reports a conflict.
Compare and back up existing copies before moving them aside.

Claude Code 2.1.277+ can read [project AGENTS.md](https://code.claude.com/docs/en/memory)
as a fallback. This does not change its personal skill directory or replace
`~/.claude/CLAUDE.md`.
The helper does not schedule pulls or manage provider settings.

For agent-assisted use, record the helper path, machine names and review policy
in your configuration repository's AGENTS.md. Keep the helper itself outside
its managed selection so that upgrades are explicit.

Run offline tests from this directory with
`uv run --python '>=3.11' --no-project python -m unittest discover -s tests`.
