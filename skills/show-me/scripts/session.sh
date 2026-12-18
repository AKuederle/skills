#!/usr/bin/env bash
# Run as the main process of a transient systemd user service (see SKILL.md).
set -euo pipefail
https=$1 mode=$2
shift 2
[[ $https =~ ^84[4-9][0-9]$ ]] || exit 2
http=$((https + 10000))

bind=127.0.0.1
runtime=${RUNTIME_DIRECTORY:?Use systemd-run with RuntimeDirectory}
umask 077

missing=()
required=(tailscale python3 curl)
if [[ $mode == native ]]; then
  client=$HOME/.local/share/show-me/novnc
  required+=(labwc wayvnc websockify "${1:?Expected an application command}")
  for asset in vnc.html app core vendor; do
    [[ -r $client/$asset ]] || missing+=("$client/$asset")
  done
fi
for tool in "${required[@]}"; do
  command -v -- "$tool" >/dev/null || missing+=("$tool")
done
if ((${#missing[@]})); then
  printf 'Missing preview dependency: %s\n' "${missing[@]}" >&2
  echo 'Ask the user to install or repair these dependencies before retrying.' >&2
  exit 1
fi

# Never replace another Serve handler, including foreground sessions.
tailscale serve status --json | python3 -c '
import json, sys
def occupied(config):
    return str(sys.argv[1]) in (config.get("TCP") or {}) or any(
        occupied(child) for child in (config.get("Foreground") or {}).values())
if occupied(json.load(sys.stdin)):
    sys.exit("HTTPS port already in use")
' "$https"

case $mode in
  files)
    (($#)) || exit 2
    mkdir "$runtime/www"
    for file in "$@"; do
      [[ -f $file && ! -L $file ]] || exit 2
      name=$(basename -- "$file")
      [[ ! -e $runtime/www/$name ]] || exit 2
      cp -- "$file" "$runtime/www/$name"
    done
    python3 -m http.server "$http" -b "$bind" -d "$runtime/www" &
    ;;
  proxy)
    [[ $1 =~ ^[1-9][0-9]{0,4}$ && $1 -le 65535 ]] || exit 2
    http=$1
    ;;
  native)
    (($#)) || exit 2
    mkdir "$runtime/www"
    cp -r "$client"/{app,core,vendor,vnc.html} "$runtime/www/"
    export WLR_BACKENDS=headless WLR_RENDERER=pixman
    unset DISPLAY WAYLAND_DISPLAY
    # labwc sets the correct Wayland and Xwayland display names for its session.
    export SHOW_SESSION="$runtime"
    # Preserve the command and arguments without interpolating them into shell code.
    printf '%s\0' "$@" > "$runtime/argv"
    cat > "$runtime/start" <<'START'
set -eu
mapfile -d '' -t cmd < "$SHOW_SESSION/argv"
printf '%s\n' "$WAYLAND_DISPLAY" > "$SHOW_SESSION/display"
wayvnc -u "$SHOW_SESSION/vnc.sock" &
exec "${cmd[@]}"
START
    labwc -C "$runtime" -S "bash ${runtime}/start" &
    for _ in {1..100}; do
      [[ -S $runtime/vnc.sock ]] && break
      sleep .1
    done
    [[ -S $runtime/vnc.sock ]] || {
      echo "wayvnc socket unavailable. Check labwc and wayvnc logs." >&2
      exit 1
    }
    websockify --web "$runtime/www" --unix-target="$runtime/vnc.sock" "$bind:$http" &
    ;;
  *) exit 2 ;;
esac

# Fail closed if a service exited during startup. systemd owns the whole group.
for _ in {1..100}; do
  if curl -s -o /dev/null --max-time 1 "http://$bind:$http/"; then break; fi
  sleep .1
done
curl -sS -o /dev/null --max-time 2 "http://$bind:$http/"
if [[ $mode != proxy ]]; then
  sleep .2
  kill -0 "$!"
fi
tailscale serve --https="$https" "http://$bind:$http" &
wait -n
