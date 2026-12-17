#!/usr/bin/env bash
# Publish the built static Atrium to the user GitHub Pages repo.
# Requires git credentials for mayankjain1815-commits.github.io.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PAGES_REPO="${PAGES_REPO:-https://github.com/mayankjain1815-commits/mayankjain1815-commits.github.io.git}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "Cloning published site repo..."
git clone -q --depth 1 "$PAGES_REPO" "$TMP"

echo "Copying static site..."
cp -R "$SRC/assets" "$SRC/fonts" "$SRC/media" "$SRC/models" "$SRC/projects" "$TMP/"
cp "$SRC/index.html" "$SRC/favicon.svg" "$SRC/apple-touch-icon.png" \
   "$SRC/repo_viewer.html" "$SRC/repo_details.json" "$SRC/robots.txt" \
   "$SRC/sitemap.xml" "$SRC/404.html" "$SRC/.nojekyll" "$TMP/"
mkdir -p "$TMP/_vercel/insights" "$TMP/scripts"
cp "$SRC/_vercel/insights/script.js" "$TMP/_vercel/insights/script.js"
cp "$SRC/scripts/sync-routes.sh" "$TMP/scripts/"

cd "$TMP"
./scripts/sync-routes.sh

git add -A
if git diff --cached --quiet; then
  echo "No site changes to publish."
  exit 0
fi

git commit -m "Publish 3D Atrium portfolio site"
git push origin main
echo "Published: https://mayankjain1815-commits.github.io/"
