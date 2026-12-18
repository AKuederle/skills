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

For interactive content or files outside T3, send a verified **Tailscale HTTPS link**.
Serve only selected artifacts from an isolated directory on loopback. Direct file
serving via Tailscale requires root on nexus-dev. Never use Funnel.

Check `tailscale serve status --json` for occupied ports, including foreground sessions.
Leave 443 to T3. Example for a free port and an existing server:

```bash
systemd-run --user --collect -p RuntimeMaxSec=2h tailscale serve --https=8443 http://127.0.0.1:5173
```

For projects already using Portless, `portless myapp --tailscale npm run dev` can
allocate both ports. Share the tailnet URL. State the expiry and clean up only your
own processes and routes.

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
