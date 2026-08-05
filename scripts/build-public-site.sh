#!/usr/bin/env bash
# Assemble the public static site: scroll world at / + Trust Center at /trust/
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-"$ROOT/_site"}"

rm -rf "$OUT"
mkdir -p "$OUT/trust"

copy_tree() {
  local src="$1" dest="$2"
  mkdir -p "$dest"
  # Prefer rsync when available; fall back to tar so agents without rsync still work.
  # Skip README (copied selectively) and encode intermediates under assets/frames/.
  if command -v rsync >/dev/null 2>&1; then
    rsync -a --exclude 'README.md' --exclude 'assets/frames/' "$src/" "$dest/"
  else
    (
      cd "$src"
      tar --exclude='./README.md' --exclude='./assets/frames' -cf - .
    ) | (
      cd "$dest"
      tar -xf -
    )
  fi
}

# World becomes the site root (canonical public experience)
copy_tree "$ROOT/world" "$OUT"
cp "$ROOT/world/GIST.md" "$OUT/GIST.md"
cp "$ROOT/PACKAGE.md" "$OUT/PACKAGE.md"
cp "$ROOT/world/README.md" "$OUT/WORLD.md"

# Trust Center sibling
copy_tree "$ROOT/trust" "$OUT/trust"
cp "$ROOT/trust/README.md" "$OUT/trust/README.md"

# No Jekyll on GitHub Pages (allow vendor/, assets/)
touch "$OUT/.nojekyll"

cat > "$OUT/404.html" <<'HTML'
<!doctype html><meta charset="utf-8" />
<title>Neo Governance</title>
<p style="font-family:system-ui;background:#0c1416;color:#e8f0ec;padding:2rem">
  Page not found. <a style="color:#2dd4bf" href="./">Return to the scroll world</a>
  · <a style="color:#2dd4bf" href="./trust/">Trust Center</a>
</p>
HTML

echo "Built public site → $OUT"
du -sh "$OUT" "$OUT/assets/vid" 2>/dev/null || true
