#!/usr/bin/env bash
# Explicit integration test. Never install into the caller's home.
set -euo pipefail
cd "$(dirname "$0")/.."
reviewed=${1:?Pass the reviewed commit SHA}
home=$(mktemp -d)
trap 'rm -rf -- "$home"' EXIT
export HOME="$home" XDG_CONFIG_HOME="$home/.config" XDG_STATE_HOME="$home/.local/state"
mkdir -p "$HOME/.config/"{hypr,omarchy}
echo '{}' >"$HOME/.config/omarchy/shell.json"
echo '-- test' >"$HOME/.config/hypr/hyprland.lua"
./install.py --apply --commit "$reviewed"
./install.py --verify-native --commit "$reviewed"
