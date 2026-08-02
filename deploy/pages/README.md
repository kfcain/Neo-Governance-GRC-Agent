# Public site (GitHub Pages)

Canonical host for the scroll world + Trust Center — **not** localhost.

| URL | Content |
|---|---|
| `https://kfcain.github.io/Neo-Governance-GRC-Agent/` | Scroll world (site root) |
| `https://kfcain.github.io/Neo-Governance-GRC-Agent/trust/` | Trust Center |

## Publish

From repo root (no Actions workflow required — OAuth apps often cannot write `.github/workflows`):

```bash
./scripts/publish-gh-pages.sh
```

That builds `_site/` (`./scripts/build-public-site.sh`) and force-pushes it to the `gh-pages` branch.

## Enable Pages (once)

Repo → **Settings → Pages** → Source: **Deploy from a branch** → Branch: `gh-pages` / `/` (root).

Or via API:

```bash
gh api -X POST repos/kfcain/Neo-Governance-GRC-Agent/pages \
  --input - <<'EOF'
{"build_type":"legacy","source":{"branch":"gh-pages","path":"/"}}
EOF
```

## Local preview of the *same* tree

```bash
./scripts/build-public-site.sh
python3 -m http.server 8765 --directory _site
# → http://localhost:8765/  (world) and /trust/
```

Do not point people at `http://localhost:8765/world/` as the product experience — that path layout differs from the public site (`trust/` is a sibling of the world at `/`).
