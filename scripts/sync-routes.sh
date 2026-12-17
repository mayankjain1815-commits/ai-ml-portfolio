#!/usr/bin/env bash
# Copy the SPA entry document into each real route path so GitHub Pages
# serves direct links (and the sitemap URLs) with HTTP 200.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for route in about work/btq work/shield-tower work/bynar work/map contact; do
  mkdir -p "$ROOT/$route"
  cp "$ROOT/index.html" "$ROOT/$route/index.html"
done

echo "Synced SPA route entry files."
