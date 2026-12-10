#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

branch="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$branch" != "master" ]]; then
  echo "error: publish must run from master (current: $branch)" >&2
  exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
  echo "error: working tree is not clean; commit or stash changes first" >&2
  exit 1
fi

git fetch origin master --quiet
local_head="$(git rev-parse HEAD)"
remote_head="$(git rev-parse origin/master)"
if [[ "$local_head" != "$remote_head" ]]; then
  echo "error: master ($local_head) does not match origin/master ($remote_head); push or sync first" >&2
  exit 1
fi

just check

gh workflow run pages.yml --ref master
sleep 2
gh run list --workflow pages.yml --limit 1
