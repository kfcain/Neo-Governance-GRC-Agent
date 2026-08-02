# Neo Governance scroll world

Immersive **scroll-scrubbed camera flight** through the assurance spine — datacenter packets, encryption, AI agents, evidence lake, framework bindings, Trust Center.

Part of the **standalone package** (not the academy). Technique adapted from the portable scroll-scrub engine (MIT).

## Run

```bash
# repo root
python3 -m http.server 8765
open http://localhost:8765/world/
```

Needs byte-range-friendly hosting for scrubbing — the engine loads clips as **Blobs**, so plain `http.server` works.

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
