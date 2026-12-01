# Oido real-map pipeline (2026-11-26)

Final map: `assets/blender/oido_final_map.blend` and
`assets/models/oido_final_map.glb` (~17 MB, textures embedded).
Best views: `assets/previews/oido_final_map_views/`.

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

## Notes

- OSM supplies geometry/tags only: no textures, no elevation. Textures above
  are procedural and tileable; elevation is real SRTM.
- Coastline is approximated from building extents because true `natural=coastline`
  ways were not assembled into a filled polygon.
- The hand-built LOW TIDE blockout is a separate asset and is no longer the base.
- To rerun, open a fresh Blender MCP bridge and execute stages 2–5 in order via
  `execute_blender_code` with `exec(compile(open(<script>).read(), ..., 'exec'), globals())`.
