---
name: show-me
description: Only for agents on remote headless machines. Use when showing the user files, interactive previews, emulators or desktop apps from another device.
---

Assume the user cannot reach your filesystem, localhost or display. **Never bootstrap
dependencies.** If anything is missing or misconfigured, report the failure and ask
the user to provision it permanently. No temporary installs, image pulls or silent workarounds.

## T3 Code only

- Static files: use absolute Markdown links like `[Download](/work/report.pdf)` or
  `![Result](/work/result.png)`. T3 resolves remote paths and offers file downloads.
- Android: reuse the emulator via `device_list` → `device_open` → `device_screenshot`.
  Direct the user to this thread’s Device panel. Enabling Device hub and Agent device
  access requires a fresh T3 thread. A subagent can inherit the old settings.

## Browser first

Prefer **Portless with Tailscale** for web apps and interactive or non-T3 artifacts.
Use a unique app name per session. On nexus-dev keep the local proxy unprivileged:

```bash
PORTLESS_HTTPS=0 PORTLESS_PORT=1355 portless myapp --tailscale npm run dev
```

For selected files, run from an isolated preview directory and replace `npm run dev`
with `sh -c 'exec python3 -m http.server "$PORT" -b 127.0.0.1'`.
Verify and share the printed **Tailscale HTTPS** link. Only the local proxy uses HTTP.

For an already-running loopback server, use `tailscale serve --https=8443 http://127.0.0.1:5173`
after checking `tailscale serve status --json` for a free port. Leave 443 to T3.
Never use Funnel. Set and report an expiry. Stop only your own previews.

## Desktop fallback

Only share with trusted tailnet peers. Native control grants access as the agent.

- **Native** for lightweight previews or existing runtimes. Run labwc with
  `WLR_BACKENDS=headless WLR_RENDERER=pixman`. Start the app and wayvnc inside
  labwc’s session so they inherit its display. Bridge a private wayvnc socket through
  loopback websockify with the full noVNC client. Link to
  `/vnc.html?autoconnect=true&resize=scale` for the mobile keyboard toolbar.
- **Rootless Webtop** for disposable multi-window demos, audio or smoother motion
  when resources allow. Use `cid=$(podman run --pull=never --rm -d --timeout 7200 --shm-size=1g -p 127.0.0.1::3000 lscr.io/linuxserver/webtop:arch-xfce)`.
  Add `--device /dev/dri/renderD128` for GPU access. Proxy the port from
  `podman port "$cid" 3000/tcp`. For agent control inside this image, use
  `abc`, `DISPLAY=:1` and `XAUTHORITY=/config/.XDG/Xauthority`.
