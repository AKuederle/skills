# Disposable Webtop desktop

Use rootless Podman with a working UID/GID mapping. Check `podman info` and verify the image is already local. Ask the host administrator to fix
missing mapping helpers or capabilities. Keep the outer container unprivileged.

Use the same trusted-tailnet check, port selection and `start_preview` function
as in SKILL.md. The following recipe gives every authorized peer on this port
passwordless control of the disposable desktop. Leave projects, credentials and
host sockets unmounted by default. Copy selected demo files with `podman cp`
or bind only an approved project directory read-only when feasible. For explicitly
selected software rendering, set `rendering=software` before running the recipe.

```bash
image=lscr.io/linuxserver/webtop:arch-xfce
podman image exists "$image" || {
  echo "Webtop image unavailable. Ask the user to provision $image for this rootless account." >&2
  exit 1
}
gpu=()
if [[ ${rendering:-gpu} == gpu ]]; then
  gpu=(--device /dev/dri/renderD128)
fi
if ((${#gpu[@]})) && [[ ! -r /dev/dri/renderD128 || ! -w /dev/dri/renderD128 ]]; then
  echo "GPU render node unavailable. Ask the user to fix device access or choose software rendering." >&2
  exit 1
fi
cid=$(podman run --pull=never -d --rm --timeout 7500 --shm-size=1g "${gpu[@]}" \
  -p 127.0.0.1::3000 "$image") || exit 1
port=$(podman port "$cid" 3000/tcp | cut -d: -f2)
curl --retry 10 --retry-connrefused --retry-delay 1 -fsS "http://127.0.0.1:$port/" >/dev/null || { podman stop "$cid"; exit 1; }
# Only after the local check succeeds
start_preview proxy "$port"
```

Verify the Selkies page at `$url/` and inspect `podman logs "$cid"` for startup,
transport and encoder details. The tested image used WebSockets at
`/api/websockets`. Check for a successful upgrade. Verify actual motion and audio
with the user. GPU detection alone does not establish playback quality.

For the tested image, interact with the visible XFCE session as follows. Check
the X server arguments if the display or authority changes between versions.

```bash
desktop=(podman exec -u abc -e DISPLAY=:1 -e XAUTHORITY=/config/.XDG/Xauthority "$cid")
"${desktop[@]}" xdotool getactivewindow getwindowname
"${desktop[@]}" xfce4-screenshooter -f -s /tmp/view.png
podman cp "$cid:/tmp/view.png" "./$unit.png"
```

Stop the proxy first, then `podman stop "$cid"`. Stop the container on failed
setup too. The timeout is a fallback. Keep the cached image for future sessions.
