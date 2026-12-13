#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test -d .git || { echo "Run this from a PXLdrive Git clone." >&2; exit 1; }
git pull --ff-only
sha256sum --quiet -c SHA256SUMS
exec ./install.py --apply
