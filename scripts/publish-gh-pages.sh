#!/usr/bin/env bash
# Build _site/ and force-push to the gh-pages branch (GitHub Pages source).
# Avoids needing Actions workflow scope — publishes the static tree directly.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SITE="${SITE_DIR:-"$ROOT/_site"}"
REMOTE="${REMOTE:-origin}"
BRANCH="${PAGES_BRANCH:-gh-pages}"
MSG="${1:-Publish Neo Governance public site}"

"$ROOT/scripts/build-public-site.sh" "$SITE"

TMP="$(mktemp -d)"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

# Prefer cloning only the pages branch when it exists; otherwise start orphan.
if git -C "$ROOT" ls-remote --exit-code --heads "$REMOTE" "$BRANCH" >/dev/null 2>&1; then
  git clone --depth 1 --branch "$BRANCH" --single-branch \
    "$(git -C "$ROOT" remote get-url "$REMOTE")" "$TMP/pages"
  # Clear previous published tree (keep .git)
  find "$TMP/pages" -mindepth 1 -maxdepth 1 ! -name '.git' -exec rm -rf {} +
else
  mkdir -p "$TMP/pages"
  git -C "$TMP/pages" init
  git -C "$TMP/pages" checkout -b "$BRANCH"
  git -C "$TMP/pages" remote add origin "$(git -C "$ROOT" remote get-url "$REMOTE")"
fi

# Copy built site
cp -a "$SITE"/. "$TMP/pages"/

git -C "$TMP/pages" add -A
if git -C "$TMP/pages" diff --cached --quiet; then
  echo "No changes to publish."
  exit 0
fi

git -C "$TMP/pages" -c user.email="${GIT_AUTHOR_EMAIL:-cursor-agent@users.noreply.github.com}" \
  -c user.name="${GIT_AUTHOR_NAME:-Cursor Agent}" \
  commit -m "$MSG"
git -C "$TMP/pages" push -u origin "HEAD:$BRANCH" --force

echo "Published → $BRANCH"
echo "Site (after Pages is enabled): https://kfcain.github.io/Neo-Governance-GRC-Agent/"
