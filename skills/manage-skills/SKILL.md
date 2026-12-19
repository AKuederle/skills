---
name: manage-skills
description: Manage installed skills across computers. Use for installation, removal, version checks, updates, synchronization, troubleshooting and onboarding. For editing skill source, use create-custom-skill or update-custom-skill.
---

# Manage skills

Use `~/.agent-configs` for the configuration checkout and
`~/Documents/repos/github/skills` for this tool's source. Verify remotes before
using either. Respect explicit overrides. Reuse an existing checkout and flag any
path mismatch instead of moving it or making a second copy. See README.md for setup.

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
