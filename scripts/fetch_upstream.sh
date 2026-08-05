#!/usr/bin/env bash
# Optional local research clones are intentionally out of band.
# This repo keeps patterns in-tree; do not vendor third-party GitHub histories.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/research/upstream"
mkdir -p "$DEST"
cat <<'EOF'
research/upstream/ is gitignored study space only.
Neo Governance absorbs patterns into practice/, evidence/, wiki/, and the Trust Center —
without citing or shipping third-party repository clones.
EOF
