# Neo Governance scroll world

Immersive **scroll-scrubbed camera flight** through the assurance spine — datacenter packets, encryption, AI agents, evidence lake, framework bindings, Trust Center.

Part of the **standalone package** (not the academy). Technique adapted from the portable scroll-scrub engine (MIT).

## Live (canonical)

**https://kfcain.github.io/Neo-Governance-GRC-Agent/**

Trust Center (same site): **https://kfcain.github.io/Neo-Governance-GRC-Agent/trust/**

Publish updates: `./scripts/publish-gh-pages.sh` · see `deploy/pages/README.md`.

## Local preview (same layout as production)

```bash
# repo root — builds world at / and trust at /trust/
./scripts/build-public-site.sh
python3 -m http.server 8765 --directory _site
# → http://localhost:8765/
```

Needs byte-range-friendly hosting for scrubbing — the engine loads clips as **Blobs**, so plain `http.server` and GitHub Pages both work.

## Story beats

See [GIST.md](./GIST.md). Config lives in `index.html`.

## Regenerate clips from stills

```bash
./scripts/encode-from-stills.sh
```

## Cinema upgrade

`pipeline/` holds Neo-specific prompts + the seam/connector method to regenerate dives with Seedance (or similar) when you want full AI camera motion instead of Ken-Burns.

## Layout

```text
world/
  index.html           # mounts scrub engine + lightning overlay
  neo-lightning.js     # packet/agent particle layer
  GIST.md              # paper/video talking points
  vendor/scrub-engine.js
  assets/stills/       # scene posters
  assets/vid/          # dive + connector mp4s
  pipeline/            # AI video upgrade prompts
  scripts/encode-from-stills.sh
```
