#!/usr/bin/env bash

set -euo pipefail

# Define user-specific variables
USER_ID="$(id -u)"
USER_NAME="$(id -un)"
HOME_DIR="$HOME"
APP_DIR="$HOME_DIR/Downloads/sea/opt/CodeTantraSEA"
APP_EXEC="codetantra-sea"

# Socket paths
XSOCK="/tmp/.X11-unix"
WAYLAND_SOCK="/run/user/$USER_ID/wayland-0"
PULSE_SOCK="/run/user/$USER_ID/pulse/native"
PIPEWIRE_SOCK="/run/user/$USER_ID/pipewire-0"

# Check if app is already running
if pgrep --uid "$USER_ID" -f "$APP_EXEC" > /dev/null; then
    echo "$APP_EXEC is already running"
    exit 0
fi

# Launch app in a sandbox using bubblewrap
exec bwrap \
  --ro-bind "$APP_DIR" /app \
  --ro-bind /usr /usr \
  --ro-bind /bin /bin \
  --ro-bind /lib /lib \
  --ro-bind /lib64 /lib64 \
  --proc /proc \
  --dev /dev \
  --tmpfs /run \
  --tmpfs /tmp \
  --ro-bind /etc/passwd /etc/passwd \
  --ro-bind /etc/group /etc/group \
  --ro-bind /etc/hostname /etc/hostname \
  --ro-bind /etc/hosts /etc/hosts \
  --ro-bind /etc/localtime /etc/localtime \
  --ro-bind-try /etc/resolv.conf /etc/resolv.conf \
  --ro-bind-try /etc/xdg /etc/xdg \
  --ro-bind-try /etc/pulse /etc/pulse \
  --ro-bind-try /etc/pipewire /etc/pipewire \
  --bind-try "$XSOCK" "$XSOCK" \
  --ro-bind-try "$WAYLAND_SOCK" "$WAYLAND_SOCK" \
  --ro-bind-try "$PULSE_SOCK" "$PULSE_SOCK" \
  --ro-bind-try "$PIPEWIRE_SOCK" "$PIPEWIRE_SOCK" \
  --dev-bind-try /dev/snd /dev/snd \
  --dev-bind-try /dev/video0 /dev/video0 \
  --dev-bind-try /dev/video1 /dev/video1 \
  --setenv DISPLAY "${DISPLAY:-}" \
  --setenv WAYLAND_DISPLAY "${WAYLAND_DISPLAY:-wayland-0}" \
  --setenv PULSE_SERVER "unix:${PULSE_SOCK}" \
  --unsetenv DBUS_SESSION_BUS_ADDRESS \
  --unshare-pid \
  --unshare-ipc \
  --unshare-uts \
  --unshare-cgroup \
  --share-net \
  --hostname "$USER_NAME" \
  /app/$APP_EXEC
