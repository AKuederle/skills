---
name: create-custom-skill
description: Use when the user asks to create a custom skill. Choose whether its source belongs in this project or the personal skills repository, and publish reusable skills through PRs.
---

# Create a custom skill

## Choose scope first

Ask the user which scope they want, unless they already chose explicitly:

1. **User-wide:** Choose the requested source repository. Keep personal skills private unless publication is authorized.
2. **Project only:** Author in the project through a PR. Preserve project scope.
3. **Reusable:** Author in the selected shared repository. Record intended targets for distribution.

## Author reusable source

For this collection the public source is `https://github.com/AKuederle/skills`. Reuse a matching local checkout when available, otherwise clone it. Read its repository guidance, preserve unrelated changes, and work on a feature branch.

Create `skills/<name>/SKILL.md` and any needed resources. Use available system skill-authoring guidance for the content and validation. Keep instructions focused on the requested capability. The installer lockfile records source provenance; do not require duplicate source metadata in the skill.

Validate the skill and any executable helpers. Run `npx -y skills@latest add . --list` from the source repository to check discovery. Add its entry to the repository's existing skill catalog.

## Publish and distribute

Validate the source and helpers, review the diff, push a feature branch and open a PR.
Link it when supported. Ask before merging source changes unless explicitly authorized.
For requested distribution, hand off to `manage-skills` after source merge. Preserve
the intended scope. If unsupported, report the gap instead of installing directly.
Manual installs are allowed only for explicitly requested temporary tests in a
disposable home and project. Report publication and confirmed installation separately.
