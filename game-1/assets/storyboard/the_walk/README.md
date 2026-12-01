# "The Walk" — Game 1 opening cinematic storyboard

Six-panel photorealistic storyboard for the Game 1 opening cutscene:
Ahsan walking through the Oido immigrant market at dawn, shot
over-the-shoulder third-person (walking away from camera), with two
one-frame "flickers" and Korean-drama-style side title cards.

**Visual reference only — NOT a canon change.** Panel content follows
the existing opening framework (`games/game-1/SCENE_REGISTER.md` O-C00 /
O-C01, D-013) and uses working names pending U-035 naming.

## Panels

| # | File | Beat |
| --- | --- | --- |
| 01 | `01_the_walk_normal_market.png` | NORMAL — Ahsan (dark green work jacket, backpack) walks into the market; steam from food carts, crates, laundry lines, Bengali/Korean signage, cool blue-grey dawn mist. |
| 02 | `02_the_walk_flicker1_zero_market.png` | FLICKER 1 (1-frame flash) — same shot; Ahsan briefly replaced by Zero in black tactical gear, boots on wet asphalt, blood stain on the ground. |
| 03 | `03_the_walk_ajumma_titlecard.png` | NORMAL + title card — "THE AJUMMA — jjajangmyeon cart owner" beside the steaming noodle cart. |
| 04 | `04_the_walk_flicker2_zero_corridor.png` | FLICKER 2 (1-frame flash) — Zero in a dark corridor, rifle held by its stock, muzzle down, figures on the floor. |
| 05 | `05_the_walk_mateo_kim_titlecards.png` | NORMAL + title cards — "MATEO — Filipino coworker" and "FOREMAN KIM — yard boss" standing near the containers. |
| 06 | `06_the_walk_gate_cut_to_black.png` | FINAL — Ahsan reaches the yard gate; Guard Yoon nods; the keyfob chirps once (in his pocket — audio, not visible); fade to black. |

## Design rules

- The flickers read as **brief editorial flashes, not supernatural**:
  the flash panels carry a cold, desaturated, slightly lifted grade.
  Ahsan never reacts to them.
- **No dialogue is visible** anywhere; the only on-screen text is the
  title cards.
- Title cards are PIL-rendered (tracked caps name, thin rule, role line
  over a soft scrim) — spelling is exact by construction; the AI only
  paints the plate, never text.
- The keyfob stays **in the pocket** — its two-note chirp is the D-013
  approved passive audio plant, so the final panel does not show it.

## Pipeline (how to regenerate)

`raw/` holds the AI base plates (z-ai image, 1344x768). Scripts are
copied to `tools/storyboard/` in this repo (originals in the workspace
scripts sandbox):

1. `the_walk_gen.sh` — generates the 6 bases (sequential, with retries;
   content-filter-safe wording on panel 04).
2. `the_walk_p4_edit.mjs` — SDK image-edit pass that adds the rifle to
   the panel 04 base (two base generations omitted it; the z-ai CLI's
   image-edit drops local files, so the SDK is called directly via
   base64 data URL).
3. `the_walk_post.py` — unified film grain, flicker grade (02/04),
   PIL title cards (03/05), fade-to-black (06); writes the final panels.

Every panel was vision-verified (subject, camera angle, composition,
defects) and the title-card text was read back letter-for-letter by the
vision model before delivery.
