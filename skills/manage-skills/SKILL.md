---
name: manage-skills
description: Manage installed skills across computers. Use for installation, removal, version checks, updates, synchronization, troubleshooting and onboarding. For editing skill source, use create-custom-skill or update-custom-skill.
---

# Manage skills

Use `~/.agent-configs` exclusively for production on each device. Verify the
remote, clean working tree and main branch before fast-forwarding. Never edit,
commit or switch branches there. Use a separate development checkout at
`~/Documents/repos/github/agent-config` for PRs and experiments. Verify both
remotes match. Use a reviewed helper revision in production, never a development
branch. See README.md for bootstrap and the sync_script path.

1. For every management task, check Git state, machine selection, provider paths,
   required tools and GitHub access. Run `uv run "$sync_script" check MACHINE`
   from the configuration checkout on the corresponding device before changes.
   Check accessible targets separately. Report missing skills, available upstream
   changes, conflicts, failed checks and setup problems even if unrelated to the
   request. Never infer remote installation from local files or silently update
   unrelated skills. Mark inaccessible machines unverified.
2. Use the helper's add, update or remove on a feature branch for the requested
   machines only. Review source, scope and generated diff. Preserve unrelated work.
   Never hand-edit pins or install directly. Manual installs are only for explicit
   temporary tests in a disposable home and working directory.
3. Open a PR for every persistent change. A direct instruction to put a specific
   skill on specified machines authorizes merging that scoped configuration PR
   after review, successful checks and required approvals. Otherwise ask before
   merging unless already authorized. Do not extend this to unrelated source PRs.
4. After merge, fast-forward clean checkouts and sync authorized targets. Recheck
   status. Distinguish merged selections from verified installations. Removal
   stops management only. Report remaining local copies and pending devices.
