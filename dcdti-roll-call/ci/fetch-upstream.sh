#!/usr/bin/env bash
# Clone Unguard at the pinned commit (upstream.env) into ./upstream/unguard.
set -euo pipefail
cd "$(dirname "$0")/.."
. ./upstream.env
dest=upstream/unguard
if [ "$(git -C "$dest" rev-parse HEAD 2>/dev/null || true)" != "$UNGUARD_COMMIT" ]; then
  rm -rf -- "$dest"
  mkdir -p "$dest"
  git -C "$dest" init -q
  git -C "$dest" fetch -q --depth 1 "$UNGUARD_REPO" "$UNGUARD_COMMIT"
  git -C "$dest" checkout -q FETCH_HEAD
fi
echo "unguard @ $(git -C "$dest" rev-parse --short HEAD)"
