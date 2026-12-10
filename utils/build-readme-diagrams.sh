#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

archify="${ARCHIFY:-/home/vimkim/.agents/skills/archify}"

if [[ -z "${ARCHIFY_CHROME:-}" ]]; then
  for candidate in "$HOME"/.cache/ms-playwright/chromium-*/chrome-linux64/chrome; do
    if [[ -x "$candidate" ]]; then
      export ARCHIFY_CHROME="$candidate"
      break
    fi
  done
fi

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir" "$repo_root/.archify"' EXIT

node "$archify/bin/archify.mjs" finalize workflow \
  assets/readme/source/how-it-works.json \
  "$tmp_dir/how-it-works.html" \
  --repo-root . \
  --quality showcase \
  --json

rm -f assets/readme/how-it-works-light.svg assets/readme/how-it-works-dark.svg
node "$archify/bin/export-svg.mjs" "$tmp_dir/how-it-works.html" assets/readme/how-it-works-light.svg light
node "$archify/bin/export-svg.mjs" "$tmp_dir/how-it-works.html" assets/readme/how-it-works-dark.svg dark
echo "Exported assets/readme/how-it-works-light.svg and assets/readme/how-it-works-dark.svg"
