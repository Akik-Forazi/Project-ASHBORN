# Free-fly map explorer (no character)

Added 2026-11-26. Lets you fly a bare camera around the 3D maps with no
player character and no physics body.

Upgraded 2026-12-01 (stage 6): the explorer now loads the **Oido realistic
map** (`assets/models/oido_realistic_map.glb` — the OSM/SRTM map with the
real Esri World Imagery satellite ground) instead of the city district, the
sun sits in the **south-east** sky with `shadow_enabled = true` (cast
shadows point north-west, matching the shadows baked into the satellite
photo), and the camera starts over the West Sea looking east at the town —
the same framing as the `02_sea_oblique.png` preview.

## Files

- `scripts/fly_camera.gd` — free-fly controller (WASD + mouse, Space/Ctrl,
  Shift, F toggle, Esc release).
- `scenes/fly_camera.tscn` — `Node3D` + `Camera3D` with that script.
- `scenes/map_explorer.tscn` — instances `assets/models/oido_realistic_map.glb`
  and the fly camera, starting at `(-7500, 620, 900)` looking east toward
  the town.
- `scripts/main_menu.gd` — **Explore Map (Free Fly)** menu entry.

## Controls

- **W/A/S/D** — move forward / left / back / right along the camera's view
- **Mouse** — look around (captured on scene start)
- **Space / Ctrl** — rise / descend
- **Shift** — sprint (×4)
- **F** — toggle fly mode on/off
- **Esc** — release the mouse

## Status

History (city-district era, kept for the record): first run showed only
grey sky and black terrain because (a) there was no light in the scene and
(b) the camera started below the SRTM terrain — fixed by adding a sun +
fill light and moving the camera up with a downward tilt. A second run was
blown out (white landuse patches, neon grass) — fixed by the
`WorldEnvironment` with Filmic tone mapping and ambient light, sun/fill
energy 1.3 / 0.3.

Current notes (2026-12-01):

- The `.import` files for `oido_realistic_map.glb`, the satellite ground
  textures and the realistic-map previews are committed (v0.4.1), together
  with the textures Godot extracts from the GLB on first import
  (`oido_realistic_map_*.jpg/png`). A fresh clone still builds its local
  `.godot/` cache on the first editor open or
  `Godot --headless --path . --import` — let that finish before play.
- `oido_realistic_map.glb` is a surgical edit of `oido_final_map.glb`
  (see `tools/MAP_PIPELINE.md`): the terrain carries the z=17 satellite
  photo, water / roads / paths are translucent so the real tidal flats
  and asphalt show through, and `LANDUSE_*` patches are removed.
- The map's own scale: about 12.4 km (east-west) × 10 km (north-south);
  buildings are at real OSM footprints/heights. Fly at Shift speed to
  cross it.
- To explore a different baked map instead, change the `PackedScene` path
  in `scenes/map_explorer.tscn` (e.g. back to
  `assets/models/city_district.glb` or `assets/models/oido_final_map.glb`).
- The default directional-shadow distance only covers the area near the
  camera on a map this large; that is expected (and keeps the frame rate
  sane). Raise `DirectionalLight3D.shadow_max_distance` if you want
  building shadows farther out.
- Headless import from the shell crashes if the snap Godot build is Mono
  and `dotnet` is not on the shell PATH; use the running editor.

## Tests

`tests/map_explorer_smoke_test.gd` opens the explorer scene in-engine and
checks the stage-6 wiring: scene instantiates; the 4 satellite terrain
quadrants and the OSM layers exist; terrain quadrant q0 spans
6117×4880 m of the island; the sun is in the SE with shadows on (cast
shadows fall NW like the photo); the fly camera starts above the West Sea
with a working Camera3D. Verified 2026-12-01 on Godot 4.7.2-stable:
19/19 PASS, exit 0 (headless).

    Godot --headless --path . -s res://tests/map_explorer_smoke_test.gd

Run with a display (or Xvfb + Mesa llvmpipe, as done for the verification)
and it also saves a real rendered frame to
`tests/out/<SHOT_SUBDIR>/explorer_shot.png`; the committed
`assets/previews/oido_realistic_map_views/05_in_engine_1280x720.png` is
that frame from the start view. Note: the start view shows a mild
exposure seam near the west shore — that patchwork is capture-date
variation baked into the Esri imagery, not a geometry defect.
