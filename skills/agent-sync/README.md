# agent-sync

Keep global skills at selected GitHub commits across computers. Each computer pulls
a separate configuration checkout. Only that checkout contains machine lockfiles.

## Set up a new computer

Install Git, Node.js with npx, uv and the GitHub CLI. Run `gh auth login` and
`gh auth setup-git` for restricted sources. The helper uses the GitHub CLI
credential helper for HTTPS Git operations and disables Skills telemetry.
Install the helper once on each computer after it is available on the default branch.

```sh
npx -y skills@1.11.0 add AKuederle/skills --skill agent-sync -g -a codex -y
sync_script="$HOME/.agents/skills/agent-sync/scripts/agent-sync.py"
```

Clone your configuration repository and run the following commands at its root.
For a new repository, create `config.toml` with a section per machine.

```toml
[machines.dev]
agents = ["codex", "claude-code"]

[machines.build]
agents = ["codex"]
```

## Publish a selection

```sh
uv run "$sync_script" add vercel-labs/agent-skills web-design-guidelines dev build
git diff -- machines
git add machines/dev/.skill-lock.json machines/build/.skill-lock.json
git diff --cached
git commit -m "Pin web design skill"
git push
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
Uninstall locally with `npx -y skills@1.11.0 remove NAME -g` if appropriate.

## Restore on the target

```sh
git pull --ff-only
uv run "$sync_script" status dev
uv run "$sync_script" sync dev
```

Status prints JSON. Sync installs missing or outdated pins from commit-specific
GitHub URLs. It skips unrelated skills and reports same-name source conflicts.
It can overwrite edits to managed skills during upgrades. Status checks recorded
commits and file presence, not file contents. Use standard home paths for Codex
and Claude Code. The helper does not schedule pulls or manage provider settings.

For agent-assisted use, record the helper path, machine names and review policy
in your configuration repository's AGENTS.md. Keep the helper itself outside
its managed selection so that upgrades are explicit.

Run offline tests from this directory with
`uv run --python '>=3.11' --no-project python -m unittest discover -s tests`.
