# LOW TIDE — yard blockout (v0, 2026-11-26)

First rough 3D environment for Episode 01. Built via Blender MCP (Blender 5.3.0).

- `low_tide_yard_blockout.blend` — editable source, 40 objects, metric units.
- `../models/low_tide_yard_blockout.glb` — Godot-ready export (glTF 2.0, Y-up).
- `../previews/low_tide_yard_blockout.png` — first-person view from player start.
- `../previews/low_tide_yard_overview.png` — overhead layout.

## Layout (metres, Z up, +Y inland)

- Yard ground: 80 × 62, centred at (0, 15).
- Sea: south of the seawall at y = -2.2; access road runs north along x = -8.
- Warehouse main at (14, 27), small office at (-20, 32).
- Six container stacks around (2–11, 9–18) — one is the optional evidence thread.
- Gate at y = 3 on the road; four street lamps; bus stop shelter at (-22, 5).

## Collections

`01_TERRAIN`, `02_BUILDINGS`, `03_PROPS`, `04_LIGHTS`, `05_STORY_MARKERS`.

## Story markers (empties — hook for Godot scripts)

- `PLAYER_START_G1` (-8, 4, 1.7)
- `KEYFOB_GATE_G1` (-8, 3, 1.2) — the twice-chirping keyfob
- `FIRE_ORIGIN_G1` / `FIRE_ORIGIN_VIS` (9, 15, 1.6)
- `MISSING_WORKER_LAST_SEEN_G1` (13, 20, 1.7)
- `CONTAINER_EVIDENCE_G1` (9, 10, 2.0)

Blockout only: simple box geometry, flat materials. Replace with authored assets later.
