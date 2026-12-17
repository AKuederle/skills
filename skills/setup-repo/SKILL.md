---
name: setup-repo
description: Use when preparing a serious code repository for agent-driven implementation, especially before the first implementation task, when the repository has no accepted backwards-compatibility policy, or when roborev is not installed or configured for the repository.
---

# Set Up a Repository

Establish the repository's backwards-compatibility policy with the user before configuring automated review. Do not infer compatibility requirements from repository age, version numbers, or code alone.

## Establish Project State

Ask the user:

1. Is the project experimental, or is it already deployed and used in production? If it is in production, how important is uninterrupted compatibility for its users?
2. Does the work have consumers outside this repository, such as downstream projects, services, packages, plugins, scripts, or third-party users?

Use the answers to select and tailor one of these positions:

- **Experimental with no external consumers:** Absolutely no backwards compatibility is required. Do not create compatibility shims, aliases, deprecation layers, dual paths, or transitional wrappers. Make hard cuts and update every consumer in the repository in the same change without asking again.
- **Experimental with downstream consumers:** Do not assume compatibility. Discuss breaking changes with the user before making them and provide concrete options so the user can decide where compatibility matters. Display every accepted breaking change prominently in user reports, pull-request descriptions, and changelogs.
- **Production with a loose user base:** Internal refactors and internal behavior changes may be made when safe, but public interfaces should remain stable. When a public break is justified, discuss it with the user, provide a clear migration path, and report it prominently in user reports, pull-request descriptions, and changelogs.
- **Important production project:** Backwards compatibility is mandatory. Do not break existing public interfaces, supported behavior, or persisted data formats without an explicit user-approved exception and migration plan.

If the answers do not fit one category cleanly, choose the stricter applicable policy and call out the ambiguity.

## Propose the Policy

Turn the selected position into exactly three short, repository-specific bullets covering:

- The backwards-compatibility guarantee
- How internal refactors and in-repository consumers must be handled
- How public interfaces, downstream consumers, migrations, and breaking-change communication must be handled

Use hard, definitive language, especially at the extremes. Say **"Absolutely no backwards compatibility is required"** rather than **"backwards compatibility is not required"**, or **"Backwards compatibility is mandatory"** when that is the selected policy.

Present the three bullets to the user for review. Stop and wait for explicit acceptance. If the user requests changes, revise all affected bullets and ask again. Do not write policy files, install software, or initialize roborev before acceptance.

## Record the Accepted Policy

After acceptance, create `./.agents/refactor-policy.md` and write the accepted three bullets under a concise heading. Preserve their meaning and strength; do not soften them while converting them into the file.

## Record Repository-Wide Agent Guidance

Create or update `./AGENTS.md` without removing or rewriting unrelated guidance. Ensure it contains exactly one section with the following rules; if an equivalent section already exists, update it instead of appending a duplicate:

```md
## Repository-local skills and refactoring

- Before editing code, load `implement-code-change`, including when discussion or review turns into implementation. The delivery owner commits each verified unit, checks RoboRev and opens a draft PR or updates the existing PR after the first commit when a remote exists. Respect explicit task limits and publication permissions.
- When the same skill name is available from multiple locations, always use the repository-local skill under `$REPO_ROOT/.agents/skills/`. Repository-local skills take precedence over user-global skills. Do not load or apply the corresponding skill from `$HOME/.agents/skills/` when a repository-local version exists.
- Consider the repository's current publication state and backwards-compatibility requirements recorded in `.agents/refactor-policy.md` in all interactions.
```

Keep these rules concise and definitive. Do not copy the full refactor policy into `AGENTS.md`; `.agents/refactor-policy.md` remains its source of truth.

## Install and Initialize Roborev

Check whether the `roborev` CLI is available. If it is not installed, instruct the user to install it by following the official [roborev installation guidance](https://www.roborev.io/installation/). Do not download or run the installer on the user's behalf. Stop and wait for the user to confirm that installation is complete before continuing setup.

After installation is confirmed, verify the CLI:

```bash
roborev version
```

Before initializing the repository, inspect its machine-readable setup state:

```bash
roborev quickstart --json
```

Treat the repository as already initialized only when the `checks` entries with IDs `post_commit_hook`, `repo_registered`, and `repo_config` all have `status: "ok"`. These checks correspond to the repository-level work performed by `roborev init`. Do not use the presence of `.roborev.toml`, historical reviews, or a running daemon alone as evidence that initialization is complete.

If all three checks are `ok`, preserve the existing initialization and do not run `roborev init` again. Otherwise initialize the repository once:

```bash
roborev init
```

After initialization, run `roborev quickstart --json` again and require all three repository checks to be `ok`. If installation, verification, initialization, or the follow-up check fails, stop setup and report the concrete failure. Do not claim that the repository is ready.

## Configure Review Guidance

Create or update `.roborev.toml` in the repository root. Preserve existing settings and ensure there is exactly one top-level `review_guidelines` key. Add or update this section:

```toml
# Project-specific review guidelines
review_guidelines = """
<additional guidance>
"""
```

Replace `<additional guidance>` with a brief reviewer-facing version of the accepted refactor policy. State what roborev must flag or permit; do not paste generic setup prose. Keep the wording consistent with `.agents/refactor-policy.md`, including whether compatibility shims are forbidden, optional by explicit decision, or required.

Validate the resulting configuration and confirm the CLI can operate in the repository:

```bash
roborev config list --local
roborev list --status running --status queued --status done --open
```

No review jobs is a valid result during initial setup. A command or configuration failure is not. Report the accepted policy, files created or changed, roborev version, and verification result when setup completes.
