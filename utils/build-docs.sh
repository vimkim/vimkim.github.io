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

node "$archify/bin/archify.mjs" finalize explainer docs/architecture.archify.md docs/architecture.html --json

if ! grep -q "let theme = 'auto';" docs/architecture.html; then
  echo "error: expected \"let theme = 'auto';\" in docs/architecture.html" >&2
  exit 1
fi

mkdir -p architecture
sed "s/let theme = 'auto';/let theme = 'light';/" docs/architecture.html > architecture/index.html
echo "Built docs/architecture.html and light-default architecture/index.html"
