# AI video upgrade pipeline (scroll-world method)

Ship today with Ken-Burns dives from `assets/stills/`. When you want **true camera flights** (Seedance / Kling with frame-locked seams), follow this Neo-specific brief.

Do **not** invent a framework — use a scrub engine + frame-identical connectors.

## Architecture

Use **dive-in + connector** (diorama / god’s-eye) for this miniature world:

1. Still per scene (already in `assets/stills/`)
2. Dive clip per scene (`--start-image` = still; camera descends into interior)
3. Connector clip between scenes: endpoints must be the **actual last/first frames** of neighbouring dives — never the raw stills alone
4. Encode: 1080p, crf~20, `-g 8`, no audio, `+faststart`
5. Wire paths in `world/index.html` `sections[].clip` + `connectors[]`

## Neo scene prompts (image)

Shared art direction: isometric charcoal miniature diorama, teal `#2dd4bf` + electric lime `#d8ff3e`, cinematic volumetric light, no logos, no readable UI text.

| ID | Prompt gist |
|---|---|
| edge | Cyber campus exterior, agents as light figures approaching a translucent datacenter dome |
| datacenter | Server racks, fiber light trails, luminous packet cubes racing between cabinets |
| encrypt | Vault of crystalline data locking into cipher lattices, holographic shields |
| agents | Luminous agent silhouettes woven by teal threads through open/closed tool gates |
| lake | Hashed crystal cubes sinking into a teal evidence reservoir |
| frameworks | Control-graph constellation with orbiting framework rings |
| trust | Command room with holographic pass boards and continuous monitoring streaks |

## Dive video prompts (image-to-video)

“Continuous forward dive from outside establishing view into the miniature interior; settle into a slow forward drift in the final second; no cuts; match start frame exactly.”

## Connector prompts

“Pull up from the end frame of scene A, fly across charcoal void with teal particle streaks, arrive exactly on the start frame of scene B; frame-lock both ends.”

## Local stills path (no paid APIs)

```bash
./scripts/encode-from-stills.sh
```

## QA

Screenshot just before/after each seam. Composition must match. Engine crossfade (~0.12–0.14) hides residual shimmer — it cannot hide a wrong endpoint.
