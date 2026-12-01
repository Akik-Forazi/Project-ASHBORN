# OSM import — first extraction (2026-11-26)

Source: `/home/akik/Downloads/south-korea-261028.osm.pbf` (277 MB, full South Korea).

Loading the whole country into Blender is impractical, so extraction is done in
small areas with pyosmium. First area: **Oido / Sihwa**.

- Bbox: `126.67–126.73 E, 37.325–37.365 N`
- Category: `building` only, capped at 1,500 footprints
- Found: 19,558 nodes in bbox; 1,500 buildings written
- Output: `oido_buildings.json` (362 KB), coordinates in metres on a local
  tangent plane around `(126.74 E, 37.345 N)`: x = east, y = north.

## Tools

- Extract script (host Python): `/tmp/opencode/extract_osm.py` (template),
  `extract_osm_oido.py` (this run). pyosmium venv: `/tmp/opencode/osm-venv`.
  Node IDs/coords cached in `/tmp/opencode/osm_nodes_oido.pkl`.
  Two streaming passes over the PBF take ~7 minutes total.
- Import script (inside Blender via MCP):
  `game-1/tools/import_osm_to_blender.py`. It merges footprints into four
  height-banded meshes (`4m`, `8m`, `16m`, `30m`) so 1,500 buildings do not
  create 1,500 objects. Only 67 of the 1,500 have explicit height/levels tags;
  the rest use a 7 m default.

## Outputs

- `assets/blender/oido_osm_buildings.blend`
- `assets/models/oido_osm_buildings.glb`
- `assets/previews/oido_osm_buildings_overview.png`

Note: the overview camera needs `clip_end` > 5,000 m (set to 30,000 m) or the
render is blank. GLB export is unchanged.

## Real map with all layers (2026-11-26)

Instead of fixing the hand-built blockout, a single pass over the PBF extracted
all available layers for the same Oido bbox using the cached node map:

- 1,746 buildings, 1,573 highways, 48 water features, 125 landuse, 0 railway,
  43 piers/parking → `oido_all_layers.json` (804 KB).
- Script `game-1/tools/import_osm_all_to_blender.py` converts these into merged
  meshes with named layers: `WATER_SURFACES`, `LANDUSE_*`, `ROADS_MAJOR`,
  `ROADS_MINOR`, `PATHS`, `PIERS_PARKING`, `BUILDINGS_LOW/MID/HIGH`.
- Outputs: `assets/blender/oido_real_map.blend`,
  `assets/models/oido_real_map.glb` (2.3 MB), and three inspection renders in
  `assets/previews/oido_real_map_views/` (top, sea oblique, road eye-level).

This is the base to build on. Limitations: OSM supplies geometry and tags, not
textures or terrain elevation — materials are flat and the ground is level.
Next possible upgrades: texture/lookup materials per surface, DEM-based terrain,
and more detailed building models from `building:levels`/`roof:*` tags.

## Wider corridor (not yet done)

Ansan Wongok-dong → Jeongwang-dong → Oido: bbox
`126.66–126.82 E, 37.31–37.38 N`. Requires a fresh node-cache pass (~7 min).
