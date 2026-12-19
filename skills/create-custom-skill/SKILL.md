---
name: create-custom-skill
description: Use when the user asks to create a new agent skill or turn a workflow into a skill.
---

# Create a skill

Before writing files, check the user's configured repositories. Unless already
specified, ask which destination to use and wait. Name the private and public
options. Offer the current project if scope is unclear. A configuration repo
may host private skills. Global use never implies public visibility.

Verify the destination's visibility. Keep private details out of public files
and PRs. Follow project conventions for project-only skills. For reusable skills,
use `skills/<name>/SKILL.md` and update the catalog if present.

Keep the description to trigger conditions and the body to decisions and
constraints agents would otherwise miss. Validate helpers and check discovery
with `npx -y skills@latest add . --list`.

Open a source PR. Ask before merging unless authorized. After merge, route
requested distribution through `manage-skills`. Manual installs require an
explicit request for an isolated temporary test.
