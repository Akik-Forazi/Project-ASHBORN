# Recovery status (2026-12-01)

The sandbox's `download/` folder is wiped between sessions. The full
Project-ASHBORN delivery (the Godot game-1 project, both map GLBs, the
preview renders) was in that folder at the end of the last session and did
not survive the wipe. What survived — everything under the persistent
`scripts/` area — was enough to rebuild the satellite assets byte-identically.

## Restored (in this folder, verified)

- `game-1/assets/textures/oido_satellite_z16.jpg` — 7168×6144, 12.2 MB
  (z=16 Esri World Imagery overview mosaic) + `oido_satellite_z16.json`
- `game-1/assets/textures/oido_satellite_z17_q{0..3}.jpg` — the four z=17
  quadrant textures (~0.95 m/px, 6.7k×5.4k each, ~41.6 MB total)
  + `oido_satellite_z17_meta.json` (exact geographic bounds per quadrant)
- `game-1/tools/` — the whole stage-6 pipeline (satellite download, z=17
  quadrants, orientation verification, GLB apply, preview renderer, render
  verifier, glb_io) + `MAP_PIPELINE.md`
- Raw tile caches: 2,236 z=17 tiles + 672 z=16 tiles under the persistent
  `scripts/oido_tiles17/` and `scripts/oido_tiles/` (the source of truth;
  any mosaic can be rebuilt from them offline)

## Lost (cannot be rebuilt from what survived)

- `game-1/assets/models/oido_final_map.glb` — the base Oido map (OSM
  buildings/roads/terrain + procedural textures), built through Blender in
  an earlier session
- `game-1/assets/models/oido_realistic_map.glb` — derived from the above
- `game-1/assets/previews/oido_realistic_map_views/*.png` — derived
- `game-1/data/osm/oido_all_layers.json` (OSM extraction)
- The Godot project itself: `project.godot`, scenes, scripts, menus

## Two ways to get the maps back

1. **If you still have last session's delivery on your side** (the ~65 MB
   `oido_realistic_map.glb`, or best: the whole game-1 folder): upload it to
   the sandbox `upload/` folder. If the base `oido_final_map.glb` comes back,
   `tools/real_ground_apply.py` + `tools/render_real_ground_previews.py`
   recreate `oido_realistic_map.glb` and all four preview renders in a few
   minutes — all pipeline scripts are intact and were verified end-to-end
   last session.
2. **Otherwise**: the map can be rebuilt from scratch in this sandbox —
   live OSM data (Overpass API) for the same bbox (126.63–126.77 E,
   37.30–37.39 N), the SRTM `N37E126.hgt` elevation tile, and the restored
   satellite textures. The geometry pipeline (building extrusion, road
  ribbons, terrain draping, procedural textures) would be reimplemented in
   Python instead of Blender, so the result would be equivalent but not
   identical to the lost original.

## RESOLVED (2026-12-01, later the same day)

The creator pushed the full workspace to GitHub
(`2ba4587 Initial commit: Project Ashborn setup`, 11:09 +06) — so the
"lost" list above was never lost on the remote: `oido_final_map.glb`,
`oido_all_layers.json`, `oido_dem.json`, the procedural textures and the
whole Godot project were all in the repo. After re-cloning, the stage-6
pipeline was re-run end-to-end against the restored base map:

- `real_ground_verify.py` — ALL CHECKS PASS (identity orientation
  r = +0.26 vs ≤ +0.19 for every flip; terrain-y vs DEM r = +0.99).
- `real_ground_apply.py` — `oido_realistic_map.glb` rebuilt
  (65,193,448 bytes; 4 quadrant terrain meshes + satellite materials).
- `render_real_ground_previews.py` / `verify_real_ground_renders.py` —
  all four views re-rendered, ALL RENDER CHECKS PASS (top view vs z=17
  imagery r = 0.82). Includes the v3 street-camera fix — see
  `tools/MAP_PIPELINE.md` § v3.

Everything in this file is now historical record; the repo is whole again.
