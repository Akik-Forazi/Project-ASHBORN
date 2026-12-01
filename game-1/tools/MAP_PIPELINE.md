# Oido real-map pipeline (2026-11-26)

Final map: `assets/blender/oido_final_map.blend` and
`assets/models/oido_final_map.glb` (~17 MB, textures embedded).
**Real-ground map (stage 6, 2026-12-01): `assets/models/oido_realistic_map.glb`
(~65 MB) — the final map with the real Esri World Imagery satellite photo as
the terrain ground (z=17, ~0.95 m/px, split into 4 quadrant textures), water /
roads / paths translucent over the photo, and real sun shadows in the
explorer scene.** Best views:
`assets/previews/oido_realistic_map_views/` (top / sea oblique / city aerial /
street level on Oido-ro).

> **Recovery note (2026-12-01, later):** the sandbox `download/` folder was
> wiped between sessions and the two GLBs above (plus the Godot project
> files, OSM layers JSON and previews) were lost. Everything under
> `tools/` and `assets/textures/` has been rebuilt from the surviving tile
> caches and is byte-identical to the originals; the GLBs need either a
> re-upload of `oido_final_map.glb` (then `real_ground_apply.py` +
> `render_real_ground_previews.py` recreate the rest in minutes) or a full
> rebuild from live OSM + SRTM. See `RECOVERY_STATUS.md`.

## Stages (scripts in this folder / `/tmp/opencode`)

1. **Extract** (`/tmp/opencode/extract_osm_all.py`) — one pyosmium pass over
   `~/Downloads/south-korea-261028.osm.pbf` using cached bbox nodes. Output
   `data/osm/oido_all_layers.json`: 1,746 buildings, 1,573 highways, 48 water
   features, 125 landuse, 43 piers/parking.
2. **Geometry** (`import_osm_all_to_blender.py`) — merged meshes by layer:
   water, landuse, roads (width by class), paths, buildings by height band.
3. **Textures** (`texture_osm_map.py`) — seamless procedural PNGs in
   `assets/textures/` (asphalt, concrete, grass, roof, sand, water, facade),
   manual UVs, facade/roof materials, 4,266 road-marking faces, 46,410 parapet
   faces, 14 trees.
4. **Terrain** (`add_terrain.py`) — SRTM tile `N37E126.hgt` ( downloads 6 MB )
   sampled to a 240×160 grid, 38,400 verts, elevation 0–113 m; every mesh
   draped onto it. Lighting rebalanced (AgX).
5. **Sea** (`add_sea.py`) — coastline derived from the western edge of OSM
   buildings, terrain lowered there, blue water surface added.
6. **Real ground** (`tools/real_ground_*.py`, 2026-12-01, rev2) — the terrain
   carries the **real satellite photo** instead of procedural grass/sand:
   - `real_ground_satellite.py` — z=16 pass (672 tiles) mosaiced to
     `oido_satellite_z16.jpg`, kept as the orientation-proof overview;
     `real_ground_z17.py` — the map texture: 2,236 Esri World Imagery tiles
     (z=17, ~0.95 m/px) mosaiced into 4 quadrant JPEGs
     `oido_satellite_z17_q{0..3}.jpg` (~6.7k×5.4k px each, under the 8192px
     engine-safe cap; split at 126.70 E / 37.345 N). Attribution: Esri,
     Maxar, Earthstar Geographics.
   - `real_ground_verify.py` — verifies the whole position→lon/lat→UV chain
     three ways before anything is written: buildings' x-range vs the OSM
     extraction bbox, road-density vs satellite-feature correlation in all
     four orientations (identity must win; it does, r=+0.26 vs ≤+0.19), and
     terrain-y vs DEM elevation (r=+0.99).
   - `real_ground_apply.py` (rev2) — surgical GLB edit of `oido_final_map.glb`
     (no Blender, no re-export; all other primitives byte-identical):
     `TERRAIN_SRTM` split into 4 quadrant meshes `TERRAIN_SRTM_q{0..3}` with
     geographic UVs + one z=17 material each (`M_Satellite_q*`), `LANDUSE_*`
     overlays removed (they would cover the photo), water `BLEND` α=0.60 and
     roads/paths `BLEND` α=0.62/0.55 so the real tidal flats and asphalt
     show through. The old single-mesh accessors stay as harmless dead bytes
     (dropping them would shift every accessor index).
   - `render_real_ground_previews.py` — pure-numpy software rasterizer v2:
     every layer samples its real material texture (perspective-correct,
     RGBA for trees/markings), a 4096² sun shadow map (SE sun so cast
     shadows point NW like the photo), 1.5× supersampling, tone curve;
     `verify_real_ground_renders.py` checks the renders statistically (top
     view reproduces the z=17 imagery through the exact camera geometry).
   - `scenes/map_explorer.tscn` — sun rotated to the south-east with
     `shadow_enabled = true` so Godot casts the same NW shadows.

## Notes

- OSM supplies geometry/tags only: no textures, no elevation. Textures above
  are procedural and tileable; elevation is real SRTM.
- Coastline is approximated from building extents because true `natural=coastline`
  ways were not assembled into a filled polygon.
- The hand-built LOW TIDE blockout is a separate asset and is no longer the base.
- To rerun, open a fresh Blender MCP bridge and execute stages 2–5 in order via
  `execute_blender_code` with `exec(compile(open(<script>).read(), ..., 'exec'), globals())`.

## v3 patch (2026-12-01, repo upgrade pass)

End-to-end re-run against `oido_final_map.glb` after the recovery (all
checks PASS; `oido_realistic_map.glb` rebuilt at 65,193,448 bytes, the
top view still reproduces the z=17 imagery through the exact camera
geometry at r = 0.82):

- **Street-camera bug fixed** (`render_real_ground_previews.py`): the eye
  and target heights are now sampled from the draped `ROADS_*` vertices
  (`_road_elev`). The old fixed `1.9 / 3.0` put the camera ~8 m UNDER the
  SRTM terrain along Oido-ro (road surface there is y ≈ 10 m), so view 04
  rendered the double-sided underside of the ground. The `layers` argument
  of `street_camera()` was there for exactly this and was never used.
- **Verifier updated** (`verify_real_ground_renders.py`): the street
  check "road-like floor at bottom" (luminance std < 35) had been
  calibrated on that broken render (a flat smush looks "smooth"); it now
  requires what a correct street view shows — an asphalt band
  (dark low-saturation share > 5%) and zero sky-like pixels at the bottom
  (above-ground camera). The stale `oido_render_previews` import is fixed
  to the renamed module (the installer's rename missed it, breaking the
  verifier when run from `tools/`).
- **`scenes/map_explorer.tscn` sun made concrete**: `rotation_degrees =
  (-51.3, 47, 0)` with `shadow_enabled = true` — the light vector
  (-0.457, -0.781, -0.426) matches the preview renderer's sun direction
  `-SUN_TO = (-0.45, -0.78, -0.42)`, i.e. the sun in the south-east sky
  and cast shadows to the north-west, like the photo. The scene now
  instances `oido_realistic_map.glb` and the camera starts over the West
  Sea at `(-7500, 620, 900)` looking east (the `02_sea_oblique` framing).
- **Godot `.import` files**: none are committed for the new GLB /
  satellite JPEGs / preview PNGs; the editor generates them on the first
  open (let the 65 MB import finish before pressing play).
- Attribution reminder for the ground textures: Esri World Imagery —
  Esri, Maxar, Earthstar Geographics (z=17, ~0.95 m/px).

