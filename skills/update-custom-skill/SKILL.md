---
name: update-custom-skill
description: Use when the user asks to edit an existing skill’s instructions, behavior, scripts or resources.
---

# Edit a skill

For a version refresh alone, use `manage-skills`.

## Find the source

Resolve the skill by name in the project’s `skills-lock.json` or the global
`~/.agents/.skill-lock.json` (`$XDG_STATE_HOME/skills/.skill-lock.json` when set).
Use the recorded repository, path and revision. A folder hash is not a commit.
If untracked, inspect symlinks and source metadata. Ask if scope or source is
ambiguous. Edit the authoring source, preserving local changes.

## Reconcile revisions

Compare the whole installed skill with its pinned baseline and upstream branch.
For tag or commit pins, also check the development branch. If the baseline is
unclear, ask which revision to use. If upstream changes are missing, summarize
differences and conflicts. Unless already decided, wait for the user to choose
all, selected changes or the installed baseline before editing.

## Publish

- Treat GitHub repos with verified read access as user-managed, including
  read-only repos. Open a PR at the original path, forking if necessary.
  Resolve authentication failures before classifying ownership. Elsewhere,
  follow the user's stated relationship to the source.
- For third-party sources, ask before customizing and confirm the private or
  public destination. If approved, copy the full skill to `skills/<name>/`,
  preserving licensing, attribution and upstream path and revision. Resolve
  name collisions with the user. Open the PR there unless directed upstream.

Validate the skill and helpers. Ask before merging unless authorized. After
merge, use `manage-skills` for requested distribution to the original targets.
Verify the lock points to the chosen source. Manual installs require an
explicit request for an isolated temporary test.
