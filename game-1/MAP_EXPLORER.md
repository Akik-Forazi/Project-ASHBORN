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

- On the first editor open after the stage-6 upgrade, Godot imports the
  new 65 MB `oido_realistic_map.glb` (no `.import` file is committed; the
  editor generates it) — let the import finish before pressing play.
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
