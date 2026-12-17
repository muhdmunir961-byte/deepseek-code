#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${1:-}"
BRANCH="${2:-main}"
VERSION_TAG="${3:-v30.0.0}"

if [[ -z "$REPO_URL" ]]; then
  echo "Usage: bash scripts/push_github.sh <github-repo-url> [branch] [tag]"
  exit 1
fi

echo "==> Running syntax & unit test checks..."
python3 -m compileall -q .
python3 -m unittest discover -s tests -v

if [[ ! -d .git ]]; then
  git init -b "$BRANCH"
fi

echo "==> Staging files (respecting .gitignore)..."
git add .
git status --short

echo "==> Checking no obvious secrets staged..."
if git diff --cached --name-only | grep -E "(\.env$|\.agentdeep_config\.json|\.pem$|\.key$)"; then
  echo "ERROR: Sensitive file staged! Aborting."
  exit 1
fi

git commit -m "chore: release AgentDeep ${VERSION_TAG}" || echo "Nothing new to commit"
git tag -f "$VERSION_TAG"

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO_URL"
else
  git remote add origin "$REPO_URL"
fi

echo "==> Ready to push:"
echo "    git push -u origin $BRANCH --tags"
