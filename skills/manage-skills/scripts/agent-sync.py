#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Manage per-machine GitHub skill pins from a configuration checkout."""
import argparse
import fcntl
import shutil
import socket
import sys
from contextlib import contextmanager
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
    directory = "/".join(check(part, rf"\.?{NAME}") for part in parts[:-1])
    return f"https://github.com/{repo}/tree/{sha}/{directory}"


def install(source, name, agents, home):
    env = dict(github_env(), HOME=str(home), DISABLE_TELEMETRY="1",
               npm_config_cache=os.getenv("npm_config_cache", str(Path.home() / ".npm")),
               GH_CONFIG_DIR=os.getenv("GH_CONFIG_DIR", str(Path.home() / ".config/gh")),
               GIT_TERMINAL_PROMPT="0")
    for key in ("XDG_STATE_HOME", "XDG_CONFIG_HOME", "CODEX_HOME", "CLAUDE_CONFIG_DIR"):
        env.pop(key, None)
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
        save(path, lock)


def save(path, lock):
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
    if not local.get("commit"):
        return "conflict"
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


ROOT = Path.home() / ".agent-configs"
LOCAL = Path(".local.toml")


def github_env():
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    count = int(env.get("GIT_CONFIG_COUNT", 0))
    env[f"GIT_CONFIG_KEY_{count}"] = "credential.https://github.com.helper"
    env[f"GIT_CONFIG_VALUE_{count}"] = "!gh auth git-credential"
    env["GIT_CONFIG_COUNT"] = str(count + 1)
    return env


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=120, env=github_env()).strip()


def require_clean():
    changes = git("status", "--porcelain")
    if changes:
        raise ValueError(f"Update failed: dirty checkout at {Path.cwd()} "
                         f"(changes: {len(changes.splitlines())}). Run git status before retrying.")


def clean_main():
    if Path(git("rev-parse", "--show-toplevel")).resolve() != Path.cwd():
        raise ValueError("Run from the checkout root")
    require_clean()
    if git("branch", "--show-current") != "main":
        raise ValueError("Expected main branch")
    if git("rev-parse", "--abbrev-ref", "@{u}") != "origin/main":
        raise ValueError("Expected main to track origin/main")
    if git("rev-list", "origin/main..HEAD"):
        raise ValueError("Local commits on main. Resolve them before syncing")


def refresh(offline):
    clean_main()
    if not offline:
        git("pull", "--ff-only", "origin", "main")
        clean_main()
        if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
            raise ValueError("Local main differs from origin/main")


@contextmanager
def exclusive(scheduled=False):
    with Path(git("rev-parse", "--git-path", "agent-sync.lock")).open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if scheduled:
                yield False
                return
            raise ValueError("Another agent-sync command is running") from None
        yield True


def sync_checkout(scheduled=False, offline=False):
    require_clean()
    if scheduled and git("branch", "--show-current") != "main":
        print("Pending: clean checkout is not on main")
        return
    name = active()
    stamp = Path(git("rev-parse", "--git-path", "agent-sync.applied"))
    if scheduled:
        clean_main()
        remote = git("ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0]
        if remote == git("rev-parse", "HEAD"):
            if stamp.exists() and stamp.read_text() == f"{name} {remote}":
                print("Already applied")
                return
            # A previous pull may have succeeded before installation failed.
            offline = True
    refresh(offline)
    name = active()
    revision = git("rev-parse", "HEAD")
    inspect_profile(profiles(), name, "sync")
    stamp.write_text(f"{name} {revision}")


def profiles():
    return tomllib.loads(Path("config.toml").read_text())["machines"]


def selection(config, name, new=False):
    check(name)
    if name not in config:
        raise ValueError(f"Unknown profile {name}. Run profile list")
    agents = config[name]["agents"]
    if not isinstance(agents, list) or not agents or any(a not in PROVIDERS for a in agents):
        raise ValueError(f"Invalid providers for {name}")
    path = Path("machines") / name / LOCK.name
    if not new and not path.is_file():
        raise ValueError(f"No lock for {name}")
    lock = read(path)
    for skill, entry in lock["skills"].items():
        pinned(skill, entry)
    return path, lock


def active():
    if not LOCAL.exists():
        raise ValueError("No local profile. Run init --repo OWNER/REPO --profile NAME")
    if LOCAL.is_symlink() or not git("check-ignore", "--", str(LOCAL)):
        raise ValueError("Expected an ignored local profile")
    return check(tomllib.loads(LOCAL.read_text())["profile"])


def select(name):
    if LOCAL.is_symlink() or git("ls-files", "--", str(LOCAL)):
        raise ValueError("Refusing tracked or linked local settings")
    if subprocess.run(["git", "check-ignore", "-q", str(LOCAL)]).returncode:
        with Path(git("rev-parse", "--git-path", "info/exclude")).open("a") as out:
            out.write("\n/.local.toml\n")
    with tempfile.NamedTemporaryFile("w", dir=".", delete=False) as out:
        out.write(f'profile = "{check(name)}"\n')
    Path(out.name).replace(LOCAL)


def init(args):
    repo = check(args.repo, f"{NAME}/{NAME}")
    for tool in ("git", "gh", "node", "npx", "uv"):
        if not shutil.which(tool):
            raise ValueError(f"Missing prerequisite: {tool}")
    subprocess.run(["gh", "auth", "status", "--active", "--hostname", "github.com"],
                   check=True, stdout=subprocess.DEVNULL)
    if ROOT.is_symlink():
        raise ValueError("Expected a dedicated checkout")
    if not ROOT.exists():
        git("clone", f"https://github.com/{repo}.git", str(ROOT))
    os.chdir(ROOT)
    url = git("remote", "get-url", "origin").removesuffix(".git").lower()
    if url not in (f"https://github.com/{repo.lower()}", f"git@github.com:{repo.lower()}"):
        raise ValueError("Existing checkout has a different origin")
    with exclusive():
        refresh(False)
        config = profiles()
        existing = active() if LOCAL.exists() else None
        name = existing or args.profile or socket.gethostname()
        if existing and args.profile and existing != args.profile:
            raise ValueError("Profile already selected. Use profile switch instead")
        if name not in config:
            raise ValueError(f"Choose --profile from {list(config)} or register a new profile via PR")
        selection(config, name)
        if not existing:
            select(name)
        print(f"Selected {name}. Run check, then explicit sync when ready.")


def register(args, config):
    name = check(args.name)
    if name in config or (Path("machines") / name).exists():
        raise ValueError("Profile already exists")
    source, _ = selection(config, args.inherit)
    agents = json.dumps(config[args.inherit]["agents"])
    updated = Path("config.toml").read_text() + f'\n[machines."{name}"]\nagents = {agents}\n'
    tomllib.loads(updated)
    target = Path("machines") / name
    target.mkdir()
    shutil.copyfile(source, target / LOCK.name)
    Path("config.toml").write_text(updated)
    print("Review both files and publish via PR before selecting this profile")


def inspect_profile(config, name, action):
    _, lock = selection(config, name)
    agents = config[name]["agents"]
    home = Path.home()
    entries = lock["skills"]
    result = {key: state(home, key, entry, agents) for key, entry in entries.items()}
    if action == "check":
        result = {key: {"local": result[key], "upstream": upstream(entry)}
                  for key, entry in entries.items()}
    elif action == "sync":
        if "conflict" not in result.values():
            # Replace our own files last. This process has loaded all its code.
            for key in sorted(entries, key=lambda item: item == "manage-skills"):
                if result[key] != "current":
                    entry = entries[key]
                    install(pinned(key, entry), key, agents, home)
                    result[key] = state(home, key, entry, agents)
        if any(value != "current" for value in result.values()):
            print(json.dumps(result, indent=2))
            raise ValueError("Incomplete sync. Resolve conflicts before retrying")
    print(json.dumps(result, indent=2))


def import_local(config, name, apply):
    path, lock = selection(config, name, new=True)
    home = Path.home()
    installed = read(home / LOCK)["skills"]
    report = {}
    changed = False
    for skill, entry in installed.items():
        if skill in lock["skills"]:
            report[skill] = "already selected"
            continue
        try:
            pinned(skill, entry)
            # Never transfer user preferences, local paths or credential-bearing URLs.
            safe = {k: entry[k] for k in ("commit", "source", "sourceType", "skillPath",
                                          "skillFolderHash")}
            check(safe["skillFolderHash"], "[0-9a-f]{40,64}")
            safe["sourceUrl"] = f"https://github.com/{safe['source']}.git"
        except (ValueError, KeyError):
            report[skill] = "review source or missing pin"
            continue
        if not (home / ".agents/skills" / skill / "SKILL.md").is_file():
            report[skill] = "missing locally"
            continue
        report[skill] = "imported" if apply else "would import"
        lock["skills"][skill] = safe
        changed = True
    for agent in config[name]["agents"]:
        for file in (home / PROVIDERS[agent]).glob("*/SKILL.md"):
            if file.parent.name not in installed:
                report[file.parent.name] = "untracked"
    if changed and apply:
        save(path, lock)
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    logs = commands.add_parser("logs", help="Read the agent-sync user service journal")
    logs.add_argument("-n", "--lines", type=int, default=50)
    logs.add_argument("--since")
    setup = commands.add_parser("init")
    setup.add_argument("--repo", required=True)
    setup.add_argument("--profile", "--machine")
    profile = commands.add_parser("profile").add_subparsers(dest="operation", required=True)
    profile.add_parser("list")
    profile.add_parser("show")
    switch = profile.add_parser("switch")
    switch.add_argument("name")
    switch.add_argument("--confirm", action="store_true")
    new = profile.add_parser("register")
    new.add_argument("name")
    new.add_argument("--inherit", required=True)
    for action in ("add", "update", "remove"):
        sub = commands.add_parser(action)
        if action == "add":
            sub.add_argument("repo")
        sub.add_argument("skill")
        sub.add_argument("machines", nargs="*")
        sub.add_argument("--all", action="store_true")
    importer = commands.add_parser("import")
    importer.add_argument("--apply", action="store_true")
    mode = commands.add_parser("sync").add_mutually_exclusive_group()
    mode.add_argument("--no-pull", action="store_true")
    mode.add_argument("--scheduled", action="store_true")
    for action in ("status", "check"):
        commands.add_parser(action)
    args = parser.parse_args()
    if args.command == "logs":
        if args.lines < 1:
            parser.error("--lines must be positive")
        cmd = ["journalctl", "--user", "--unit=agent-sync.service", "--no-pager",
               "--output=short-iso", f"--lines={args.lines}"]
        if args.since:
            cmd.append(f"--since={args.since}")
        subprocess.run(cmd, check=True)
        return
    if args.command == "init":
        return init(args)
    if args.command == "sync" or getattr(args, "operation", "") == "switch":
        if ROOT.is_symlink() or Path.cwd() != ROOT.resolve():
            raise ValueError(f"Run from {ROOT} only")
    with exclusive(getattr(args, "scheduled", False)) as acquired:
        if not acquired:
            return print("Pending: another command is running")
        if args.command == "sync":
            return sync_checkout(args.scheduled, args.no_pull)
        config = profiles()
        if args.command == "import":
            return import_local(config, active(), args.apply)
        if hasattr(args, "machines"):
            if args.all and args.machines:
                parser.error("Choose explicit machines or --all")
            names = list(config) if args.all else args.machines or [active()]
            locks = dict(selection(config, n, args.command == "add") for n in names)
            return change(args, locks)
        if args.command == "profile":
            if args.operation == "list":
                return print(json.dumps(list(config)))
            if args.operation == "register":
                return register(args, config)
            if args.operation == "show":
                name = active()
                selection(config, name)
                return print(name)
            clean_main()
            inspect_profile(config, args.name, "status")
            if args.confirm:
                select(args.name)
                print("Profile selected. Run sync separately to apply.")
            else:
                print("Preview only. Repeat with --confirm to select.")
            return
        inspect_profile(config, active(), args.command)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
