---
name: show-me
description: Only for agents deployed on a remote headless machine. Use when showing the user an artifact, web app, Android emulator, or desktop UI, or when offering a live preview would help them review work from another device.
---

# Show work from a remote machine

Assume the user cannot open your filesystem, localhost, or display. Choose the simplest
way they can actually inspect or interact with the result. Respect the host client's
instructions for rendering content directly in chat.

## Use only provisioned dependencies

Never perform one-time setup as part of a preview. Check the chosen viewer's
dependencies, permissions and configuration first. If anything is missing or
broken, stop, report the exact failure and ask the user to install or repair it
persistently on the affected machine. Name the missing tools and explain how
to verify the fix. Resume only after verification.

Do not install packages, download temporary binaries, clone clients, pull images,
change permissions or configure services to get around a failure. Never silently
switch viewers to mask a setup problem. Offer an already provisioned alternative
only after explaining the problem. Temporary preview processes and copies of
selected artifacts are expected.

## Choose a viewer

1. **Static file in T3 Code.** Use an absolute Markdown link such as
   `[Download report](/work/project/report.pdf)`. T3 can resolve it against the remote
   environment and offer Download in the file menu. Embed images with
   `![Result](/absolute/path.png)`. This remote file-link behavior is specific to T3.
   Outside T3 or when unsure, serve the selected files over Tailscale.
2. **Interactive HTML or web app.** Prefer a browser preview. For a separate browser
   always give a clickable Tailscale HTTPS URL. Use `files` for standalone artifacts or
   `proxy` for an existing loopback development server. For a site with relative assets,
   serve only a reviewed build directory on loopback and proxy it. Check symlinks,
   source maps, credentials and development endpoints before sharing. Allow only the
   actual Tailscale hostname in any development server host checks.
3. **Android in T3.** Call `device_list`, then `device_open` with the returned host
   and device IDs. Reuse an existing emulator. Verify with `device_screenshot` and
   use the returned pinned agent-device command for interaction. Point the user to
   this thread's Device panel. If access is disabled, Settings → Integrations → Devices
   needs Device hub and Agent device access enabled in a new T3 session. A subagent
   may inherit the old settings. Elsewhere, launch a windowed emulator in a native
   desktop. An already headless emulator needs a mirror such as scrcpy targeting its
   ADB serial. Avoid starting a second instance of the same AVD.
4. **Desktop app.** Choose native for a quick window, existing project runtimes, or
   Android SDK access. Use [Webtop](webtop.md) for a disposable XFCE workspace,
   multi-window demonstrations, audio or smoother motion when resources permit.
   Check available memory, storage, load and local image availability first.
   Native can also show dialogs and multiple windows. Both viewers allow user input.

## Share a temporary preview

The bundled helper targets Linux with Bash, user systemd, Python 3, curl, and Tailscale
Serve operator access. Use only a trusted tailnet where everyone allowed on the chosen
port may access the content. **Native desktop control grants access as the agent user.**
If that audience is too broad, restrict access before publishing. Never use Funnel,
bind publicly, expose a repository root, or reset global Serve configuration.

Check `tailscale serve status --json` and running preview units. Pick a free HTTPS port
8440–8499 per session and leave 443 alone. Files and native sessions also use the
loopback port 10000 higher. Resolve the skill directory from this file. Run from the
project directory with the intended runtime on PATH.

```bash
skill=/absolute/path/to/show-me
p=8451
unit=show-me-$p
host=$(tailscale status --json | python3 -c 'import json,sys; print(json.load(sys.stdin)["Self"]["DNSName"].rstrip("."))')
url="https://$host:$p"
start_preview() {
  systemd-run --user --expand-environment=no --collect --unit="$unit" --same-dir \
    -p RuntimeMaxSec=2h -p RuntimeDirectory="$unit" --setenv=PATH="$PATH" \
    bash "$skill/scripts/session.sh" "$p" "$@"
}
# Choose ONE per port
start_preview files report.html chart.png
# start_preview proxy 5173
# start_preview native ./my-app
```

Files are snapshots with distinct basenames. Link to the URL-encoded filename,
for example `$url/report.html`. For proxy use the app route. For native use the
full viewer at `$url/vnc.html?autoconnect=true&resize=scale`. On phones, open the
left toolbar and tap the keyboard icon. Keep the application process in the foreground.

Service startup is asynchronous. Check `systemctl --user is-active "$unit"`,
inspect `journalctl --user -u "$unit" -n 25` on failure, and fetch the exact URL
with curl before sending it. Verify the expected file or app, including WebSocket
connectivity where relevant. Report what actually worked, the clickable link, and
expiry. Keep the session alive for review. Reuse it for follow-up work.

Stop early with `systemctl --user stop "$unit"`. The unit owns its temporary files,
children and foreground Serve mapping. Proxy targets have independent lifetimes.
Stop any extra servers you started. Leave pre-existing apps and emulators running.

## Native prerequisites and control

Check for `labwc`, `wayvnc`, `websockify` and the target application on PATH.
The full noVNC client must already exist at `~/.local/share/show-me/novnc`
with `vnc.html`, `app/`, `core/` and `vendor/`. On Arch, ask the user for
`xorg-xwayland` for X11 apps, `grim` for screenshots, `wtype` for typing and
`wlr-randr` for display changes when needed.

The helper uses a headless software compositor and a private VNC socket. Inspect
the same display directly. Coordinate input with the user to avoid fighting for focus.

```bash
display=$(cat "$XDG_RUNTIME_DIR/$unit/display")
WAYLAND_DISPLAY="$display" grim /tmp/"$unit".png
WAYLAND_DISPLAY="$display" wtype 'Example'
```

Use app-specific automation when available, especially ADB for Android. Delete
temporary captures after review. If the GUI fails, inspect the session logs and
verify the app supports Wayland or Xwayland and report the cause to the user.
