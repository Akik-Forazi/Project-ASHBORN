# game-1 — Godot engine project (registration note)

**Added 2026-10-29 by the writing agent (note only).**

This folder is the **creator-created Godot 4.7 project** ("game-1"):
`project.godot` (Forward+ renderer, Jolt Physics, D3D12 driver), the
default `icon.svg`, engine config files, and the `.godot/` editor
cache from the first open. The writing agent did not create, modify,
or move any of it.

What this folder is — and is not — per the workspace decisions:

- It is the **engine-side placeholder** for Game 1's eventual
  implementation, kept at the workspace root beside the documentation.
- The **narrative/design documentation** for Game 1 lives in
  `games\game-1\` (do not move game docs into here; do not treat this
  folder as docs).
- Per decision **D-009**, the writing agent remains documentation-only:
  no scenes, scripts, or assets are authored or required by the agent
  at this stage. Engine-side prototyping awaits the narrative plan's
  approval and the creator's own build decisions.
- The project's own `.gitignore` already excludes `.godot/` caches, so
  a future `git init` at the workspace root stays clean.

Open watch-item (creator decision, not to be done silently):
whether the canonical engine tree should stay `game-1\`, move under
`games\game-1-engine\`, or rename — see `PROJECT_STATUS.md`
environment notes.

---

## Asset state (2026-12-01) — the Oido real-ground map

The headline asset of this project is now
[`assets/models/oido_realistic_map.glb`](assets/models/oido_realistic_map.glb)
(~65 MB): the Oido map built from real OSM buildings/roads, real SRTM
elevation, and the **real Esri World Imagery satellite photo as the
ground** (z=17, ~0.95 m/px, four quadrant textures). Water, roads and
paths are translucent so the actual tidal flats and asphalt show
through. Verification and build history:
[`tools/MAP_PIPELINE.md`](tools/MAP_PIPELINE.md),
[`RECOVERY_STATUS.md`](RECOVERY_STATUS.md).

Previews (software-rendered, statistically verified — see
[`assets/previews/oido_realistic_map_views/`](assets/previews/oido_realistic_map_views/)):

| Top view (north up) | Sea oblique (looking east at the town) |
| --- | --- |
| ![top view](assets/previews/oido_realistic_map_views/01_top.png) | ![sea oblique](assets/previews/oido_realistic_map_views/02_sea_oblique.png) |

| City aerial | Street level on Oido-ro |
| --- | --- |
| ![city aerial](assets/previews/oido_realistic_map_views/03_city_aerial.png) | ![street level](assets/previews/oido_realistic_map_views/04_street_level.png) |

Open the project in the Godot 4 editor and run **Explore Map (Free
Fly)** (`scenes/map_explorer.tscn`) — on first open the editor imports
the new GLB and satellite textures (let the ~65 MB import finish), then
you fly over the real Oido coastline with the sun in the south-east
casting north-west shadows, like the satellite photo. Controls:
[`MAP_EXPLORER.md`](MAP_EXPLORER.md).

Ground texture attribution: Esri World Imagery — Esri, Maxar, Earthstar
Geographics. Geometry: © OpenStreetMap contributors (ODbL). Elevation:
SRTM (NASA/USGS).
