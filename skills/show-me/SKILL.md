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

## Desktop apps with Screen Relay

Share only with trusted tailnet peers. The viewer link grants control. Native apps run
as the agent. Prefer a disposable desktop when the app can run inside it.

Choose a free Tailscale HTTPS port (`https_port`) as above. Set `origin` to
`https://<machine-tailnet-DNS-name>:<https_port>` without a trailing slash.
Use one of these pre-provisioned modes. Never accept a first-run install prompt.

**Native** for a single app that needs the host runtime. Check `screen-relay doctor`
for the engine and X11 dependencies. Use a unique `name` and free local `port`.
Replace `myapp` with the app command.

```bash
screen-relay up -d --name "$name" --desktop none --mic off --port "$port" --public "$origin"
screen-relay run --name "$name" -- myapp
screen-relay screenshot --name "$name" preview.png
target="127.0.0.1:$port"
```

**Rootless Podman** for a full XFCE desktop. The local image starts Screen Relay
on container port 8080 as an unprivileged user. Copy only the files needed for the
demo. Run apps via `podman exec "$cid" screen-relay run -- myapp`.

```bash
cid=$(podman run --pull=never --rm -d --timeout 7200 --shm-size=512m \
  -p 127.0.0.1::8080 localhost/screen-relay:xfce --public "$origin")
target=$(podman port "$cid" 8080/tcp)
podman logs "$cid"
```

Wait for the Viewer URL and inspect the desktop before sharing. For XFCE, use
`podman exec "$cid" screen-relay screenshot /tmp/preview.png` then
`podman cp "$cid":/tmp/preview.png preview.png`.

Publish with `tailscale serve --bg --https="$https_port" "http://$target"`.
Verify HTTPS and share the full Viewer URL including its private `#token=…`
fragment only with the requester. Keep the microphone off unless requested.

Schedule cleanup before sharing and report the expiry (at most two hours for
the container). On failure or expiry, verify the route still points to your
target, remove it with `tailscale serve --https="$https_port" off`, then run
`screen-relay down --name "$name"` or `podman stop "$cid"` as appropriate.
