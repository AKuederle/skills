---
name: documentation
description: Write or review project documentation, READMEs, tutorials, API references, docstrings, and changelogs. Use when deciding what to document and where it belongs during a code change.
---

# Documentation

Write for someone encountering the current project, module, or function for the first time.
Help readers understand its purpose and use it correctly without knowing any previous version.
Describe behavior directly. Write “The client retries twice” instead of “The client now retries
twice.” Reserve comparisons with earlier versions for changelogs and migration guides.

## Choose a home for the information

Before editing, search the docs and examples for the feature or API by name. Check how
comparable features use docstrings, generated references, and tutorials. Follow the project's
placement, style, and level of detail. Identify the question a reader needs answered.
If the existing material already answers it accurately, leave it alone. When several pages
touch on the same topic, explain it once where readers act on it and link there as needed.

- Keep the project README focused on purpose, getting started, and project-wide guidance.
  A change to a component's behavior rarely needs a README edit.
- Explain the contract at the point of use. Include details that affect how callers use the
  API, and skip implementation history and exhaustive feature lists.
  When API docs need to address migration, describe the supported approach and link to the
  migration guide or changelog. Keep removed names and replacement steps in that guide or entry.
- If a tutorial or gallery example covers the API, extend it there and link to it from the
  docstring. This applies even to a two-line usage example. Keep the docstring focused on the
  contract unless the user or repository specifically requires inline examples.

## Record changes

Follow the project's established changelog process. Lead with the user impact. For a feature,
say what it lets readers do. For a fix, name the symptom and when it occurred. For a breaking
change, identify affected users and give the migration steps. Keep entries short by linking to
details in the docs. Include relevant issue references.

Every changelog entry associated with a PR must link to that PR. If the entry comes first,
track the missing link and add it as soon as the PR opens. Follow the repository's link style.

## Review the diff

Read each changed passage without the PR description. Would a first-time reader understand
it, and would they look for it here? Cut details that only explain the patch. Check that each
affected changelog entry makes sense on its own and links to the PR.
