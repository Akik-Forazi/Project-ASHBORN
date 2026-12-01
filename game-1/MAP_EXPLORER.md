# Free-fly map explorer (no character)

Added 2026-11-26. Lets you fly a bare camera around the real Oido map with no
player character and no physics body.

## Files

- `scripts/fly_camera.gd` — free-fly controller (WASD + mouse, Space/Ctrl,
  Shift, F toggle, Esc release).
- `scenes/fly_camera.tscn` — `Node3D` + `Camera3D` with that script.
- `scenes/map_explorer.tscn` — instances `assets/models/city_district.glb`
  (the new procedural city district with CC0 PBR textures) and the fly camera,
  starting above the waterfront at `(0, 95, 700)` looking toward the city.
- `scripts/main_menu.gd` — new **Explore Map (Free Fly)** menu entry.

## Controls

- **W/A/S/D** — move forward / left / back / right along the camera's view
- **Mouse** — look around (captured on scene start)
- **Space / Ctrl** — rise / descend
- **Shift** — sprint (×4)
- **F** — toggle fly mode on/off
- **Esc** — release the mouse

## Status

Godot is installed via snap (`/snap/godot-4/40/godot-4`) and the scene runs.
First run showed only grey sky and black terrain because (a) there was no
light in the scene and (b) the camera started below the SRTM terrain. Fixed by
adding a sun + fill light and moving the camera to `(-3000, 130, 300)` with a
downward tilt. Second run showed the map but it was blown out (white landuse
patches, neon grass) because the light energies were too high with no tone
mapping. Fixed by adding a `WorldEnvironment` with Filmic tone mapping and
ambient light, and lowering sun/fill energy to 1.0 / 0.22. Reload
`scenes/map_explorer.tscn` in the editor after external edits so `.tscn`
changes take effect.

Headless import from the shell crashes because this snap build is Mono and
`dotnet` is not on the shell PATH; use the running editor instead.

To explore a different baked map, change the `PackedScene` path in
`scenes/map_explorer.tscn`.
