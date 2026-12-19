---
name: manage-skills
description: Use when installing, removing, checking, upgrading, syncing or troubleshooting skills, or onboarding a machine.
---

# Manage skills

Run `uv run "$sync_script" COMMAND` from `~/.agent-configs`. See [README.md](README.md)
for the script path, bootstrap and profile registration. Keep `.local.toml`
untracked. Reserve development clones for infrastructure experiments.

## Check every time

Verify origin, Git state, active profile, provider paths and GitHub access.
Run `check` and inspect `logs --since today` on each reachable target.
Report missing skills, upstream changes, conflicts and setup issues, including
unrelated findings. Keep sensitive logs local. Never clear another task's work.

## Change selections

The agent owns Git. Branch from clean, fast-forwarded main. Use `add`, `update`
or `remove` only for requested profiles. Review generated pins and open a PR.
Never hand-edit pins. Manual installs require an explicit request for an
isolated temporary test.

A direct request to put a specific skill on specified machines authorizes
merging that selection PR after review, passing checks and required approvals.
Otherwise ask unless already authorized. Source PRs need separate authorization.

## Deliver after merge

Return your checkout to main. Immediately try affected devices via existing
authorized access. Verify the profile, run `sync`, then confirm with `status`.
Removal leaves installed copies in place.

- Offline or inaccessible devices are pending. Don't wake them or wait.
  The 15-minute timer catches up where enabled.
- Dirty checkouts fail even on feature branches. Inspect `git status` and
  report the affected device and error. Clean feature branches defer sync.
