#!/usr/bin/env bash
# Veröffentlicht den Ordner site/ als einzelnen Commit auf dem Branch gh-pages.
set -euo pipefail
tmp=$(mktemp -d)
cp -r site/. "$tmp/"
touch "$tmp/.nojekyll"
cd "$tmp"
git init -q -b gh-pages
git -c user.name="Vertretungsplan-Bot" -c user.email="actions@github.com" add -A
git -c user.name="Vertretungsplan-Bot" -c user.email="actions@github.com" commit -qm "Plan $(TZ=Europe/Berlin date '+%d.%m. %H:%M')"
git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" gh-pages
echo "Veröffentlicht."
rm -rf "$tmp"
