---
name: agent-sync
description: Manage GitHub skill pins across machines. Use to add, update, inspect, or restore global skills from a separate configuration checkout.
---

Run the bundled `scripts/agent-sync.py` with uv from the configuration checkout.
Read [README.md](README.md) for setup, command arguments and limitations.

1. Confirm the checkout and target machine names from `config.toml`. Check Git status and preserve unrelated edits.
2. For desired changes, use add, update or remove with explicit machines. Accept GitHub owner/repository sources only. A skill hosted in the configuration repo must already be pushed before resolution.
3. Review the selected lockfile diffs, especially repository, path and commit. Never copy a live global lock wholesale. Commit only intended configuration changes and push when authorized.
4. To apply, inspect status first and sync only the current machine. Review local edits before replacing a version. Report conflicts and any manual cleanup. Removal stops management and leaves installed copies in place.
