# THE WALK — shot list (Game 1 opening cinematic, Godot 4.7)

Working document for the opening cutscene concept from the creator's
brief (2026-12-01): Ahsan walks through the Oido immigrant market at
dawn to the yard gate, with two one-frame flickers and Korean-drama
side title cards. **Concept material — not canon; scene IDs pending**
(hangs off the O-C00/O-C01 framework in `games/game-1/SCENE_REGISTER.md`;
working names subject to U-035; cast subject to U-036).

## Timeline — 30.0 s total, 60 fps (1800 frames)

| Shot | Panel | In → Out | Frames | Beat |
| --- | --- | --- | --- | --- |
| 01 | `01_the_walk_normal_market.png` | 0:00.0 → 0:09.0 | 0–540 | OTS follow: Ahsan walks into the market (steam carts, crates, laundry lines, bilingual signage) |
| 02 | `02_the_walk_flicker1_zero_market.png` | 0:04.20 (inside shot 01) | 252 (1 frame) | FLICKER 1: Ahsan → Zero in tactical gear, blood stain on wet asphalt |
| 03 | `03_the_walk_ajumma_titlecard.png` | 0:09.0 → 0:16.0 | 540–960 | the Ajumma's noodle cart; side title card |
| 04 | `04_the_walk_flicker2_zero_corridor.png` | 0:12.60 (inside shot 03) | 756 (1 frame) | FLICKER 2: corridor + Zero, rifle held by its stock, figures on floor |
| 05 | `05_the_walk_mateo_kim_titlecards.png` | 0:16.0 → 0:24.0 | 960–1440 | containers: Mateo / Foreman Kim side title cards |
| 06 | `06_the_walk_gate_cut_to_black.png` | 0:24.0 → 0:30.0 | 1440–1800 | gate: Guard Yoon nods; 0:27.5 keyfob chirps once (in pocket); 0.6 s fade → cut to black |

A flicker is exactly **1 frame = 16.7 ms @ 60 fps** — editorial flash,
NOT supernatural; Ahsan never reacts, camera never cuts. If the game
runs unlocked fps, drive flickers off frame counters, not wall clock.

## Engine reference cameras (oido_realistic_map.glb, same coordinates)

Software pre-viz, dawn relight (low eastern sun, cool ambient, fog
4.2 km) — rendered by `tools/storyboard/the_walk_engine_views.py` via
the current `tools/render_real_ground_previews.py` v3 pipeline
(elevation-aware `street_camera`; the Oido-ro road surface there sits
at y ≈ 10 m, so never hardcode eye height):

| Plate | eye (x, y, z) | target (x, y, z) | FOV |
| --- | --- | --- | --- |
| `eng_cam_01_street.png` | (-3278.8, 11.32, -95.1) | (-3273.6, 13.69, -91.1) | 68° |
| `eng_cam_02_approach.png` | (-3302.4, 11.24, -113.6) | (-3297.3, 13.61, -109.6) | 68° |

In Godot: Camera3D at eye, `look_at(target)`, `fov = 68`, 1344×768
(aspect 1.75). These are the shot-01/06 street positions on Oido-ro;
the walk spline runs along Oido-ro toward the built-up cluster.

Known pre-viz caveats (software rasterizer, not engine output): sparse
ground texturing in places, and a bottom-corner sky bleed under the
road band on the approach plate. The in-engine Godot render replaces
these plates once the cutscene camera path exists.

## Godot implementation sketch

- **Cutscene scene:** `AnimationPlayer` drives one 30 s timeline
  (camera path along Oido-ro, UI track, audio track, fade track).
  Input locked; skip button disabled (opening is unskippable per
  O-C00 fixed-length authored film).
- **Camera:** one Camera3D on a `PathFollow3D` spline down Oido-ro,
  eye 1.9 m above road surface, fov 68, ~1.4 m/s dolly; hold at the
  gate for shots 01→06 continuity (no cuts between shots).
- **Flickers:** two Node3D rigs — Ahsan (civilian) and Zero (tactical)
  — animated identically; swap `visible` for exactly 1 frame at
  F252 and F756. Flicker grade: WorldEnvironment color correction
  (saturation 0.72, contrast 1.10, brightness 1.05) toggled on the
  same frame. Zero variant A: blood decal under boots; variant B:
  swap to interior corridor set + bodies as dim silhouettes.
- **Title cards:** `CanvasLayer` side cards — tracked caps name, thin
  rule, role line, soft scrim; slide-in 0.4 s, hold 2.5 s, slide-out
  0.3 s. Exact strings: `THE AJUMMA — jjajangmyeon cart owner`;
  `MATEO — Filipino coworker`; `FOREMAN KIM — yard boss`. PIL-rendered
  reference typography lives on the panels (DejaVu Sans; swap for the
  game font once chosen).
- **Audio:** dawn ambience bed; steam walla; F252/F756 sub-bass dip
  (1 frame); keyfob two-note chirp at F1650 (0:27.5) — the D-013
  approved passive plant, fob stays IN POCKET (never shown).
  No dialogue anywhere in the cutscene.
- **End:** 0.6 s fade to black → hard cut to black → match cut on the
  gate light → hand over to playable O-C01 at the punch-in post.

## Asset gap list (what exists vs pending)

| Asset | Status |
| --- | --- |
| Oido street/terrain (oido_realistic_map.glb) | EXISTS (v0.4.2 photoreal textures) |
| Dawn relight / cold flicker LUT | pending (WorldEnvironment presets) |
| Ahsan 3P rig (civilian) | pending |
| Zero tactical rig (plate carrier, boots) | pending |
| Market set dressing (steam carts, crates, laundry lines, signage) | pending |
| The Ajumma NPC + jjajangmyeon cart | pending |
| Mateo / Foreman Kim / Guard Yoon NPC models | pending (U-036 cast) |
| Yard gate set + corridor interior set | pending (O-C00 harbor-gate backlot) |
| Keyfob two-note chirp SFX | pending (D-013) |

Panel plates are AI concept art (z-ai image + image-edit, vision-
verified) except the two engine reference plates above; base plates
in `raw/`, generation pipeline in `tools/storyboard/`.
