#!/usr/bin/env bash
# Re-fetch study clones (gitignored). Shallow only.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/research/upstream"
mkdir -p "$DEST"
clone() {
  local url="$1" name="$2"
  if [[ -d "$DEST/$name/.git" ]]; then
    echo "update $name"; git -C "$DEST/$name" pull --ff-only || true
  else
    echo "clone $name"; git clone --depth 1 "$url" "$DEST/$name"
  fi
}
clone https://github.com/jtflack-grc/grc-engineering-pipeline.git grc-engineering-pipeline
clone https://github.com/ethanolivertroy/controlbot.git controlbot
clone https://github.com/ethanolivertroy/mesh-security.git mesh-security
clone https://github.com/joeyvansommeren/journey-mapper.git journey-mapper
echo "done → $DEST"
echo "Optional (large): Graphify / Codeman / apple-container — clone manually if needed."
