#!/usr/bin/env bash
# Publish this folder to GitHub Pages. Safe to run after each data update.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="${SUCAI_REPO:-jobao123/sucai}"
BRANCH="${SUCAI_BRANCH:-main}"
cd "$DIR"

if ! gh auth status -h github.com >/dev/null 2>&1; then
  echo "GitHub CLI 未登录。先在本机执行: gh auth login --hostname github.com --git-protocol https --skip-ssh-key" >&2
  exit 1
fi

if [[ -f export.py ]]; then
  python3 export.py
fi

if [[ ! -d .git ]]; then
  git init -b "$BRANCH"
  git remote add origin "https://github.com/${REPO}.git" 2>/dev/null || git remote set-url origin "https://github.com/${REPO}.git"
fi

git add index.html _headers README.md publish.sh data.json export.py .nojekyll .gitignore fonts
git add -u
if git diff --cached --quiet; then
  echo "没有要发布的改动。"
  exit 0
fi
git -c user.name="素材bot" -c user.email="sucaibot@local" commit -m "sucai: $(date +%Y-%m-%dT%H:%M:%S%z)"
git push -u origin "$BRANCH"

# ensure Pages is on (idempotent)
gh api -X POST "repos/${REPO}/pages" -f "build_type=legacy" -f "source[branch]=${BRANCH}" -f "source[path]=/" >/dev/null 2>&1 || true
echo "Page: https://jobao123.github.io/sucai/"
echo "Data: https://jobao123.github.io/sucai/data.json"
