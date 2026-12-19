#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Manage per-machine GitHub skill pins from a configuration checkout."""
import argparse
from functools import cache
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

LOCK = Path(".agents/.skill-lock.json")
PROVIDERS = {
    "codex": ".agents/skills",
    "claude-code": ".claude/skills",
    "antigravity": ".gemini/config/skills",
}
CLI = ["npx", "-y", "skills@1.11.0"]
NAME = r"[a-zA-Z0-9][a-zA-Z0-9_.-]*"


def check(value, pattern=NAME):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError(f"Invalid value: {value!r}")
    return value


def read(path):
    if not path.exists():
        return {"version": 3, "skills": {}}
    data = json.loads(path.read_text())
    if data["version"] != 3 or not isinstance(data["skills"], dict):
        raise ValueError(f"Unsupported lock: {path}")
    return data


def pinned(name, entry):
    check(name)
    repo = check(entry["source"], f"{NAME}/{NAME}")
    sha = check(entry["commit"], "[0-9a-f]{40}")
    parts = entry["skillPath"].split("/")
    if parts[-1] != "SKILL.md" or entry["sourceType"] != "github":
        raise ValueError(f"Unsupported source for {name}")
    directory = "/".join(check(part) for part in parts[:-1])
    return f"https://github.com/{repo}/tree/{sha}/{directory}"


def install(source, name, agents, home):
    env = dict(os.environ, HOME=str(home), DISABLE_TELEMETRY="1",
               npm_config_cache=os.getenv("npm_config_cache", str(Path.home() / ".npm")),
               GH_CONFIG_DIR=os.getenv("GH_CONFIG_DIR", str(Path.home() / ".config/gh")),
               GIT_TERMINAL_PROMPT="0")
    for key in ("XDG_STATE_HOME", "XDG_CONFIG_HOME", "CODEX_HOME", "CLAUDE_CONFIG_DIR"):
        env.pop(key, None)
    count = int(env.get("GIT_CONFIG_COUNT", 0))
    env[f"GIT_CONFIG_KEY_{count}"] = "credential.https://github.com.helper"
    env[f"GIT_CONFIG_VALUE_{count}"] = "!gh auth git-credential"
    env["GIT_CONFIG_COUNT"] = str(count + 1)
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([*CLI, "add", source, "--skill", name, "-g", "-a", *agents, "-y"],
                       cwd=work, env=env, check=True)
    entry = read(home / LOCK)["skills"][name]
    pinned(name, entry)
    return entry


def resolve(repo, name):
    check(name)
    check(repo, f"{NAME}/{NAME}")
    with tempfile.TemporaryDirectory() as tmp:
        return install(repo, name, ["codex"], Path(tmp))


def change(args, locks):
    name = check(args.skill)
    entries = [lock["skills"].get(name) for lock in locks.values()]
    if args.command != "add" and not all(entries):
        raise ValueError("Skill must exist on each selected machine")
    if args.command != "remove":
        repo = args.repo if args.command == "add" else entries[0]["source"]
        if any(e and e["source"] != repo for e in entries):
            raise ValueError("Conflicting skill sources")
        entry = resolve(repo, name)
    for path, lock in locks.items():
        skills = lock["skills"]
        if args.command == "remove":
            del skills[name]
        elif not skills.get(name) or any(
            skills[name].get(key) != entry[key]
            for key in ("skillFolderHash", "skillPath")
        ):
            skills[name] = entry
        else:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as out:
            json.dump(lock, out, indent=2, sort_keys=True)
            out.write("\n")
        Path(out.name).replace(path)


def state(home, name, entry, agents):
    local = read(home / LOCK)["skills"].get(name)
    folder = home / ".agents/skills" / name
    if folder.is_symlink():
        return "conflict"
    if local and (local.get("source"), local.get("skillPath")) != (
        entry["source"], entry["skillPath"]
    ):
        return "conflict"
    missing = False
    for agent in agents:
        target = home / PROVIDERS[agent] / name
        if target.is_symlink() or target.exists():
            if target.resolve() != folder.resolve():
                return "conflict"
        else:
            missing = True
    if not local:
        return "conflict" if folder.exists() else "missing"
    if local.get("commit") != entry["commit"]:
        return "outdated"
    if not (folder / "SKILL.md").is_file():
        return "missing"
    if missing:
        return "missing"
    return "current"


@cache
def tree(repo, ref):
    try:
        data = json.loads(subprocess.check_output(
            ["gh", "api", f"repos/{repo}/git/trees/{ref}?recursive=1"], timeout=30
        ))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    if data.get("truncated"):
        return None
    paths = {item["path"]: item["sha"] for item in data["tree"]}
    paths[""] = data["sha"]
    return paths


def upstream(entry):
    repo = entry["source"]
    current = tree(repo, "HEAD")
    if current is None:
        return "unknown"
    path = entry["skillPath"]
    if path not in current:
        return "missing upstream"
    directory = path.rpartition("/")[0]
    baseline = tree(repo, entry["commit"])
    if baseline is None or path not in baseline:
        return "unknown"
    return "current" if baseline[directory] == current[directory] else "changed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("add", "update", "remove", "sync", "status", "check"):
        sub = commands.add_parser(action)
        if action == "add":
            sub.add_argument("repo")
        if action in ("add", "update", "remove"):
            sub.add_argument("skill")
            sub.add_argument("machines", nargs="+")
        else:
            sub.add_argument("machine")
    args = parser.parse_args()
    config = tomllib.loads(Path("config.toml").read_text())["machines"]
    machines = args.machines if hasattr(args, "machines") else [args.machine]
    locks = {}
    for machine in machines:
        agents = config[check(machine)]["agents"]
        if not agents or not isinstance(agents, list):
            raise ValueError("Set agents for each machine")
        for agent in agents:
            if agent not in PROVIDERS:
                raise ValueError(f"Unsupported agent: {agent}")
        path = Path("machines") / machine / LOCK.name
        if not path.exists() and args.command != "add":
            raise ValueError(f"No lock for {machine}")
        locks[path] = read(path)
    if hasattr(args, "machines"):
        change(args, locks)
        return
    home = Path.home()
    result = {}
    for name, entry in locks[path]["skills"].items():
        url = pinned(name, entry)
        status = state(home, name, entry, agents)
        if args.command == "sync" and status in ("missing", "outdated"):
            install(url, name, agents, home)
            status = state(home, name, entry, agents)
        if args.command == "check":
            result[name] = {"local": status, "upstream": upstream(entry)}
        else:
            result[name] = status
    print(json.dumps(result, indent=2))
    if args.command == "sync" and any(v != "current" for v in result.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
