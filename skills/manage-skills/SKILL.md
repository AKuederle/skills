---
name: manage-skills
description: Manage installed skills across computers. Use for installation, removal, version checks, updates, synchronization, troubleshooting and onboarding. For editing skill source, use create-custom-skill or update-custom-skill.
---

# Manage skills

Use `~/.agent-configs` for routine selection PRs and applying merged changes.
Reserve separate development clones for infrastructure experiments. See README.md
for the reviewed bootstrap URL, installed sync_script path and onboarding.
Use init to clone and select an existing profile. For a new one, register it on
a branch with profile register NAME --inherit BASE and publish before init.
Never stage .local.toml. Offer import preview when adopting existing installations.

1. For every management task, check Git state, machine selection, provider paths,
   required tools and GitHub access. Run `uv run "$sync_script" check`
   from the configuration checkout on the corresponding device before changes.
   Check accessible targets separately. Report missing skills, available upstream
   changes, conflicts, failed checks and setup problems even if unrelated to the
   request. Never infer remote installation from local files or silently update
   unrelated skills. Mark inaccessible machines unverified.
2. Verify origin, clean main and fast-forward before branching. The agent owns
   branch creation, selective staging, committing, pushing, PRs and review.
   Use the helper's add, update or remove on a feature branch for the requested
   machines only. Review source, scope and generated diff. Preserve unrelated work.
   Never hand-edit pins or install directly. Manual installs are only for explicit
   temporary tests in a disposable home and working directory.
3. Open a PR for every persistent change. A direct instruction to put a specific
   skill on specified machines authorizes merging that scoped configuration PR
   after review, successful checks and required approvals. Otherwise ask before
   merging unless already authorized. Do not extend this to unrelated source PRs.
4. Return your checkout to main after merge. Run explicit sync on authorized
   targets only. It pulls automatically. Never stash, reset or switch another
   task's branch to bypass a busy checkout. Recheck
   status. Distinguish merged selections from verified installations. Removal
   stops management only. Report remaining local copies and pending devices.
