#!/usr/bin/env bash
# usage: ./install.sh /path/to/project
set -euo pipefail
dest="$1/.claude/skills"; mkdir -p "$dest"
for s in "$(dirname "$0")"/skills/*/; do
  n=$(basename "$s"); [ -e "$dest/$n" ] && mv "$dest/$n" "$dest/$n.bak-$(date +%Y%m%d%H%M%S)"
  cp -r "$s" "$dest/$n"; echo "installed $n"
done
