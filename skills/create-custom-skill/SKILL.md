---
name: create-custom-skill
description: Use when the user asks to create a custom skill. Confirm project, private or public source before authoring. Publish reusable skills through PRs.
---

# Create a custom skill

## Choose the source before writing files

Check the user's instructions and local configuration for their private and public
skill repositories. A private configuration repository can also host skill source.
Verify the candidate remotes and visibility. Do not assume the publisher of this
skill owns the user's destinations.

If the user already named the destination, use it. If they chose project-only
scope, follow that project's guidance and open a PR there. Otherwise ask once
and wait for the answer before creating files. Include known repository names
in the question. For example, “Should this skill go in your private configuration
repository or your public skills repository?” Offer the current project as a
third option if scope is unclear.

User-wide installation or reuse across projects does not imply public visibility.
If a destination is missing, ask for it. Never silently fall back to a public repo.
Keep private repository names, local paths and personal examples out of public
files and PR descriptions.

## Author reusable source

Reuse a checkout of the selected repository or clone it. Read its guidance,
preserve unrelated changes and work on a feature branch.

Create `skills/<name>/SKILL.md` and any needed resources. Use available system skill-authoring guidance for the content and validation. Keep instructions focused on the requested capability. The installer lockfile records source provenance; do not require duplicate source metadata in the skill.

Validate the skill and any executable helpers. Run `npx -y skills@latest add . --list` from the source repository to check discovery. Update the selected repository's catalog if it has one.

## Publish and distribute

Validate the source and helpers, review the diff, push a feature branch and open a PR.
Link it when supported. Ask before merging source changes unless explicitly authorized.
For requested distribution, hand off to `manage-skills` after source merge. Preserve
the intended scope. If unsupported, report the gap instead of installing directly.
Manual installs are allowed only for explicitly requested temporary tests in a
disposable home and project. Report publication and confirmed installation separately.
