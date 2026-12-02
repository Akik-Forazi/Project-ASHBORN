# "The Walk" — Game 1 opening cinematic storyboard (game production set)

Six-panel storyboard for the Game 1 opening cutscene concept: Ahsan
walking through the Oido immigrant market at dawn to the yard gate,
over-the-shoulder third-person, with two ONE-FRAME flickers and
Korean-drama-style side title cards. **Every panel carries a production
slate** (shot ID, timing at 60 fps, camera rig, plate type, UI/audio/VFX
notes); `THE_WALK_SHOTLIST.md` is the working implementation doc.

**Visual reference only — NOT a canon change.** Follows the existing
opening framework (`games/game-1/SCENE_REGISTER.md` O-C00 / O-C01,
D-013); working names pending U-035, cast pending U-036.

## Panels (1344x848: image + slate)

| # | File | Beat |
| --- | --- | --- |
| 01 | `01_the_walk_normal_market.png` | NORMAL — Ahsan walks into the market; steam carts, crates, laundry lines, bilingual signage, dawn mist. |
| 02 | `02_the_walk_flicker1_zero_market.png` | FLICKER 1 (1 frame = 16.7 ms @ 60 fps) — Ahsan → Zero in black tactical gear, blood stain on wet asphalt. |
| 03 | `03_the_walk_ajumma_titlecard.png` | NORMAL + UI — "THE AJUMMA — jjajangmyeon cart owner" side card beside the steaming noodle cart. |
| 04 | `04_the_walk_flicker2_zero_corridor.png` | FLICKER 2 (1 frame) — corridor + Zero, rifle held by its stock, muzzle down, figures on the floor. |
| 05 | `05_the_walk_mateo_kim_titlecards.png` | NORMAL + UI ×2 — "MATEO — Filipino coworker" / "FOREMAN KIM — yard boss" near the containers. |
| 06 | `06_the_walk_gate_cut_to_black.png` | FINAL — gate; Guard Yoon nods; keyfob chirps once IN POCKET (D-013 audio plant); fade → cut to black. |

## Engine-truth location plates (the actual game map)

`eng_cam_01_street.png` / `eng_cam_02_approach.png` — `oido_realistic_map.glb`
rendered at dawn (low eastern sun, cool ambient, 4.2 km fog) via the
current `tools/render_real_ground_previews.py` v3 pipeline. Exact
eye/target/fov for a Godot Camera3D are in `THE_WALK_SHOTLIST.md`
(Oido-ro road surface there sits at y ≈ 10 m — never hardcode eye
height; the pre-v3 renderer put the camera 8 m under the SRTM terrain
and rendered the ground's underside).

## Design rules

- Flickers are **editorial flashes, not supernatural**: cold desaturated
  grade, exactly 1 frame, no camera cut, Ahsan never reacts.
- **No dialogue visible**; the only on-screen text is the title cards.
- Title cards are PIL-rendered (exact spelling; the AI never paints
  text); slate bars likewise.
- The keyfob stays **in the pocket** — its two-note chirp is the D-013
  approved passive audio plant.

## Pipeline (how to regenerate)

Scripts copied to `tools/storyboard/` (originals in the workspace
scripts sandbox):

1. `the_walk_gen.sh` — AI base plates (z-ai image, sequential + retries).
2. `the_walk_p4_edit.mjs` — SDK image-edit pass (panel 04 rifle).
3. `the_walk_engine_views.py` — engine-truth dawn plates from the GLB
   (repo v3 renderer, elevation-aware cameras).
4. `the_walk_post.py` — grade, title cards, slates, fade-to-black.

Every panel and plate was vision-verified (orientation, subject,
composition, defects); title-card and slate text read back by the vision
model. AI concept plates live in `raw/`.
