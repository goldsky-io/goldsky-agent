#!/usr/bin/env bash
# Bump the plugin version and sync it across every host manifest.
# Run this whenever you change anything under skills/ — CI enforces it on PRs,
# because Claude Code / Cursor plugin users only receive updates when the
# plugin `version` changes. It also rebuilds plugins/goldsky, the Claude directory
# copy. Then commit the four modified manifest files and plugins/goldsky/.
#
# NOTE: bumping delivers updates automatically on Claude Code (the directory pins a
# commit SHA and advances it from main). Cursor does NOT auto-update — every release
# needs a manual re-review and a re-index request to marketplace-publishing@cursor.com.
#
# Usage:
#   npm --prefix tools run bump              # patch (default): 1.2.3 -> 1.2.4
#   npm --prefix tools run bump -- minor     # minor:           1.2.3 -> 1.3.0
#   npm --prefix tools run bump -- major     # major:           1.2.3 -> 2.0.0
# (or call ./scripts/bump-version.sh [patch|minor|major] directly)
set -euo pipefail
cd "$(dirname "$0")/.."

level="${1:-patch}"
current=$(jq -r .version .claude-plugin/plugin.json)

case "$level" in
  major) new=$(echo "$current" | awk -F. -v OFS=. '{$1 += 1; $2 = 0; $3 = 0; print}') ;;
  minor) new=$(echo "$current" | awk -F. -v OFS=. '{$2 += 1; $3 = 0; print}') ;;
  patch) new=$(echo "$current" | awk -F. -v OFS=. '{$3 += 1; print}') ;;
  *) echo "Unknown bump level '$level'. Use: patch (default) | minor | major" >&2; exit 1 ;;
esac

for f in .claude-plugin/plugin.json .cursor-plugin/plugin.json .claude-plugin/marketplace.json gemini-extension.json; do
  # -i.bak works on both GNU (Linux) and BSD (macOS) sed; drop the backup after
  sed -i.bak -E "s/\"version\": \"[0-9]+\.[0-9]+\.[0-9]+\"/\"version\": \"$new\"/" "$f"
  rm -f "$f.bak"
done

python3 scripts/build-claude-plugin.py

echo "Bumped $current -> $new ($level) across all manifests. Commit:"
echo "  .claude-plugin/plugin.json .cursor-plugin/plugin.json .claude-plugin/marketplace.json gemini-extension.json plugins/goldsky/"
