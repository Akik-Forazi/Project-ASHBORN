# CHANGELOG — PROJECT-███ story workspace

All notable changes to the story development workspace are recorded here.
Canon changes must ALSO be recorded in `decisions/DECISION_LOG.md`. This file
tracks the workspace itself; it does not replace canon decisions.

Format: ISO date — version — summary. Newest entries first.

---

## 2026-12-01 — v0.4.4 — "The Walk" storyboard re-issued as GAME production material

**Source: creator feedback on v0.4.3 ("this is a game, not movie") — the
v0.4.3 panels were film-style images with no engine grounding. Visual
reference asset only; story/canon untouched.**

### What changed
- Every panel now carries a **game production slate** (shot ID, timing
  at 60 fps with frame numbers, camera rig, plate type, UI/audio/VFX
  notes) — panels re-issued at 1344x848 (image + slate bar).
- **Engine-truth location plates** added: `eng_cam_01_street.png` /
  `eng_cam_02_approach.png` — the actual `oido_realistic_map.glb`
  rendered at dawn (low eastern sun, cool ambient, 4.2 km fog) through
  the current `tools/render_real_ground_previews.py` v3 pipeline, with
  exact eye/target/fov recorded for Godot Camera3D reproduction.
- **`THE_WALK_SHOTLIST.md`**: 30 s / 1800-frame timeline, flicker spec
  (exactly 1 frame = 16.7 ms @ 60 fps, driven off frame counters), Godot
  implementation sketch (AnimationPlayer, PathFollow3D camera, dual-rig
  visible-swap flickers + cold LUT, CanvasLayer title cards, D-013
  keyfob chirp audio, fade → cut to black → playable O-C01 handover),
  and the asset gap list (Ahsan/Zero rigs, market set, NPC models,
  gate + corridor sets all pending).
- Found + fixed while rendering the engine plates: the sandbox renderer
  copy in `scripts/oido_render_previews.py` is stale (pre-v3) — it places
  the camera ~8 m UNDER the SRTM terrain along Oido-ro (road surface
  y ≈ 10 m) and renders the ground's underside ("inside-out" sky-below
  images). The engine plates import the repo v3 pipeline instead; the
  approach plate keeps minor software-pre-viz artifacts (noted in the
  shotlist). `tools/storyboard/` updated (adds `the_walk_engine_views.py`).

---

## 2026-12-01 — v0.4.3 — Game 1 opening storyboard "The Walk" (6 panels)

**Source: the creator's brief (Korean thriller opening cutscene "The
Walk": Ahsan through the Oido immigrant market at dawn, over-the-shoulder
third-person, two 1-frame flickers, side title cards, gate ending).
Visual reference asset only — story/canon untouched, no decision records.**

### What was added
- **`game-1/assets/storyboard/the_walk/`** — 6 photorealistic panels
  (1344x768): 01 normal market walk; 02 FLICKER 1 (Zero in black tactical
  gear, blood stain on the wet asphalt); 03 the Ajumma title card
  ("jjajangmyeon cart owner") beside the steaming noodle cart; 04 FLICKER
  2 (Zero in a dark corridor, rifle held by its stock, figures on the
  floor); 05 Mateo + Foreman Kim title cards near the containers; 06 the
  yard gate (Guard Yoon nods; keyfob chirps once, in pocket) fading to
  black. `raw/` keeps the AI base plates; `README.md` documents design
  rules and the regeneration pipeline; scripts copied to
  `tools/storyboard/`.
- Title cards rendered by PIL (tracked caps + rule + role line over a
  soft scrim) — exact spelling, no AI-generated text on panels.
- Flicker panels graded as cold editorial flashes (desaturate, contrast,
  cold shift) — explicitly NOT supernatural; Ahsan never reacts.
- Every panel vision-verified (subject, camera, composition, defects)
  and the title-card text read back letter-for-letter; panel 04 needed
  an SDK image-edit pass to add the rifle (two base generations omitted
  it — documented honestly in the README).
- Canon guards respected: keyfob stays in the pocket (D-013 two-note
  passive audio plant); working names (the Ajumma, Mateo, Foreman Kim,
  Guard Yoon) remain subject to U-035.

---

## 2026-12-01 — v0.4.2 — AI photoreal building textures ("no more toy boxes")

**Source: the creator's feedback that the map still looked fake
("whatever you made gave some shits"). Asset-side pass only; story/canon
untouched, no decision records.**

### What changed
- **`game-1/assets/textures/ai/`** — 3 photoreal 1024×1024 textures
  generated with the z-ai image tool from orthographic Korean-building
  prompts: `facade_kr_apartment.png` (beige/grey apartment facade with
  window grid, balconies, AC units), `roof_kr_flat.png` (grey rooftop
  membrane, gravel, vents), `concrete_industrial.png` (weathered
  industrial wall with stains and seams).
- **`tools/ai_texture_apply.py`** — surgical GLB edit: swaps the embedded
  `facade` / `roof` / `concrete` PNGs for the AI set by appending fresh
  bufferViews, so geometry and the satellite quadrants stay
  byte-identical. The three textures dress every building-facing
  material: M_Real_Building; M_Roof_Texture + M_Parapet; M_Real_Other +
  M_Land_Industrial. `oido_realistic_map.glb` is now 68.5 MB.
- Previews re-rendered (01_top / 02_sea_oblique / 03_city_aerial /
  04_street_level) and a fresh in-engine frame committed as 05
  (Godot 4.7.2 under Xvfb). `verify_real_ground_renders.py`: ALL RENDER
  CHECKS PASS; map explorer smoke test: 19/19 PASS, exit 0 (headless and
  software GL) on the new GLB.
- Known limitation, kept honestly for a later pass: window rows scale
  with each building's height (per-face 0..1 UVs), so tall towers
  stretch the facade texture; fixing that needs per-floor UV tiling
  surgery in the GLB geometry.

---

## 2026-12-01 — v0.4.1 — map explorer verified in-engine (Godot 4.7.2)

**Source: the creator's follow-up ("have you made the game play in this
map? the test?"). Engine-side verification only; story/canon files
untouched, no decision records opened or changed.**

### The answer, verified in-engine
- **`game-1/tests/map_explorer_smoke_test.gd`** — new smoke test that
  instantiates `scenes/map_explorer.tscn` and verifies the stage-6 wiring
  in-engine: the 4 satellite terrain quadrants (`TERRAIN_SRTM_q0..3`) and
  OSM layers present, terrain quadrant q0 spanning 6117×4880 m, the SE
  sun with `shadow_enabled` (cast shadows fall NW like the photo), and
  the fly camera starting above the West Sea. **19/19 PASS, exit 0** on
  Godot 4.7.2-stable, both headless and under Xvfb + Mesa software GL.
- **`game-1/assets/previews/oido_realistic_map_views/05_in_engine_1280x720.png`**
  — an actual Godot-rendered frame of the explorer start view (satellite
  ground, translucent water, buildings), captured by the test under
  Xvfb/llvmpipe (`gl_compatibility`).
- Committed the generated `.import` files for the realistic map,
  satellite textures and previews, plus the textures Godot extracts from
  the GLB (`oido_realistic_map_*.jpg/png`), so a fresh clone imports
  cleanly without re-extraction surprises.
- `MAP_EXPLORER.md` — test usage, updated import notes, imagery-seam note.
- Still true: gameplay today is the free-fly explorer only (the main
  menu's NEW GAME shows the "no entry scene" notice); no character or
  mission gameplay exists yet — that awaits the narrative phase.

---

## 2026-12-01 — v0.4.0 — Game 1 real-ground map upgrade (asset side)

**Source: the creator's repo-upgrade request. Asset-side work only:
story/canon files are untouched, no decision records were opened, moved
or closed (D-009 still governs the writing agent's story side).**

### The Oido map is now "real"
- **`game-1/assets/models/oido_realistic_map.glb` (~65 MB)** — the final
  Oido map with the real Esri World Imagery satellite photo as the
  terrain ground: `TERRAIN_SRTM` split into 4 quadrant meshes, each bound
  to a z=17 (~0.95 m/px) quadrant texture with geographic UVs; water,
  roads and paths translucent (α 0.60 / 0.62 / 0.55 BLEND) so the real
  tidal flats and asphalt show through; `LANDUSE_*` patches removed.
  Built as a surgical edit of `oido_final_map.glb` (no Blender, all other
  primitives byte-identical).
- **`game-1/assets/textures/`** — new satellite ground textures:
  `oido_satellite_z16.jpg` (7168×6144 overview mosaic + meta) and
  `oido_satellite_z17_q0..q3.jpg` (~6.7k×5.4k each, under the 8192px
  engine-safe cap) + `oido_satellite_z17_meta.json` with the exact
  geographic bounds per quadrant. Attribution: Esri, Maxar, Earthstar
  Geographics.
- **`game-1/assets/previews/oido_realistic_map_views/`** — software-
  rendered previews: `00_satellite_mosaic.png` (reference),
  `01_top.png`, `02_sea_oblique.png`, `03_city_aerial.png`,
  `04_street_level.png` — every layer samples its real material texture,
  a 4096² sun shadow map with the sun in the south-east (shadows NW,
  like the photo), 1.5–2× supersampling, tone curve.
- **`game-1/tools/`** — the whole stage-6 pipeline is now in the repo:
  `real_ground_satellite.py`, `real_ground_z17.py`,
  `real_ground_verify.py`, `real_ground_apply.py`,
  `render_real_ground_previews.py`, `verify_real_ground_renders.py`,
  `glb_io.py`, and `MAP_PIPELINE.md` (rev2 + v3 patch notes).

### Bug fixes found on the end-to-end re-run
- **Street camera was 8 m underground** (`render_real_ground_previews.py`
  v3): the eye/target heights are now sampled from the draped roads
  instead of fixed 1.9/3.0 m — along Oido-ro the road surface is
  y ≈ 10 m on the SRTM terrain, so view 04 previously rendered the
  double-sided underside of the ground.
- **`verify_real_ground_renders.py`**: stale `oido_render_previews`
  import fixed to the renamed module (the installer's rename missed it),
  and the street-floor check was recalibrated for the fixed camera
  (asphalt band + zero sky at the bottom). ALL RENDER CHECKS: PASS.
- **`scenes/map_explorer.tscn`**: sun moved to the south-east
  (rotation -51.3°/47°, `shadow_enabled = true` — light vector matches
  the preview renderer's sun), the scene now instances
  `oido_realistic_map.glb`, and the camera starts over the West Sea
  looking east at the town (see `game-1/MAP_EXPLORER.md`).

### Recovery & repo state
- `game-1/RECOVERY_STATUS.md` added with its resolution: the sandbox
  delivery was lost between sessions, but the creator's GitHub push had
  everything needed; the pipeline was re-run from the fresh clone and
  every check passes (top view reproduces the z=17 imagery through the
  exact camera geometry at r = 0.82).
- Godot `.import` files for the new GLB / satellite JPEGs / preview PNGs
  are intentionally not committed; the editor generates them on first
  open (let the 65 MB import finish before pressing play).

---

## 2026-10-29 — v0.3.2 — D-013 direction approved with conditions

**Source: the creator's D-013 approval (+conditions). Records pass
plus minimal compliance edits to the direction files; no Godot
implementation; no unresolved decision closed.**

### Approved (binding; recorded in `decisions/DECISION_LOG.md`)
- **No mission timer or elapsed-time failure** (restates the standing
  D-013 rule; unchanged).
- **Restart rule:** Episode 01 has exactly one restart point —
  **E1-S01, the mission start**; on death the client offers
  **Restart Mission** and **Return to Main Menu**; no mid-mission
  checkpoints (the draft's lane-entrance reload is superseded and
  its wording removed from the direction files).
- **Once-viewed skip:** the E1-S01 opening cinematic may be skipped
  after it has been viewed once, preserving the mission-start
  restart state.
- **Exposure feedback:** audio-first with environmental support
  adopted; the optional breath vignette stays PROVISIONAL until
  usability and accessibility testing.
- **Guard characterization retained:** the route card, the register
  book, the keyfob-as-radio characterization; the optional
  overtime/colleague-covering roster note is NOT adopted (held) and
  was removed from the proposal content.
- **Hazard geometry adopted in principle:** flashover module
  (enclosure-physical), stack-shift crush (fire-undermined footing),
  dead-air pocket (oxygen-deficient trench) — while all lethal
  *behavior* stays provisional under the verification condition.

### Conditions (binding)
1. All lethal-hazard behavior provisional until the physical
   mechanisms and warning signs are independently verified.
2. Coughing is never the sole warning of lethal exposure.
3. The player can always stop and think safely outside a hazard zone.
4. The Game 1 story and Zero's canonical Game 3 death are preserved.
5. No supernatural revelations, no new major backstory, no unrelated
   canon decisions.

### Records & compliance updates
- `decisions/DECISION_LOG.md` — D-013 amended: approval block
  (decisions 1–7 + conditions), supersession notes on the retired
  lane-entrance wording and the pre-refinement hazard names, status
  line updated to APPROVED WITH CONDITIONS.
- `PROJECT_STATUS.md` — v0.3.2; the pending list now explicitly
  carries U-005/U-007 as open alongside U-004/U-041/P0-4/P0-1.
- `games/game-1/MISSION_DESIGN.md` (v0.4) — adoption-status line in
  Failure & danger design; `[SKIP]` posture marked approved;
  roster-note proposal removed (held per decision 7); exposure
  section marked adopted-with-conditions; fairness and research-flag
  labels updated.
- `games/game-1/EPISODE_01.md` (v0.4) — failure-states heading and
  exposure wording brought to the approved state.
- `games/game-1/OPENING_SEQUENCE.md` (v0.4) — guard-texture plants
  marked retained.
- `games/game-1/SCENE_REGISTER.md` — O-C01 asset label updated to
  "D-013 approved plants".
- Unresolved and untouched: U-004, U-005, U-007, U-035, U-036, U-041,
  P0-4, P0-1/T-7 (Korean-language review gate; hard block before
  script lock), T-1..T-8 research gates.

---

## 2026-10-29 — v0.3.1 — Episode 01 natural pacing + failure-state revision (D-013)

**Source: the creator's Episode 01 pacing/failure directive. Design
revisions only; no Godot implementation; all story content stays
PROPOSAL; no open question closed (U-006 explicitly untouched).**

### Decisions added to `decisions/DECISION_LOG.md`
- **D-013:** natural pacing + failure-state design — no fixed story
  duration; no mission time limit (no countdown, hidden timer, or
  elapsed-time failure trigger); urgency from environment, character
  behavior, dialogue, and player decisions (the response and fire
  advance by the player's movement milestones); a fair, readable
  failure ladder (three named lethal states, telegraph-twice rule, no
  off-screen lethality); player death = retry mechanic, never canon;
  the missing man never dies by player action; responders find him
  only via the player's own exit/choice; authorized continuity fixes
  (missing-worker wording; O-C01 keyfob plant).

### Revised (Episode 01 direction files)
- `EPISODE_01.md` (v0.2) — premise wording fixed ("a night man of the
  yard's own watch"); binding "no clock, anywhere" rule added to the
  gameplay loop; new **Pacing** section (natural, no completion
  target) and **Failure states** section (three-tier ladder summary);
  retry-canon sentence added at the conclusion; branch note added
  (leaving without the man hands the finding to responders).
- `MISSION_DESIGN.md` (v0.2) — **Failure & danger design** section
  rebuilt: clock rules, danger ladder (recoverable exposures /
  setbacks / three named lethal states with two-telegraph rule and no
  ambush deaths), death handling with canon flag; "the smoke as a
  curtain, not a clock" (event-driven, audible geography replaces the
  response clock); explicit no-clock note on the crew's awareness
  ladder; lane pre-teaching line (every lethal sign family is met
  harmlessly first).
- `OPENING_SEQUENCE.md` (v0.2) — O-C01 keyfob chirp plant added (beats,
  new bullet, assets); "What the player does" gains the no-clock/natural-
  texture sentence; total-opening line converted from "~6-7 minutes" to
  a player-determined span (scope estimate only).
- `SCENE_REGISTER.md` (v0.2) — duration column relabeled "Span (scope
  estimate only — non-binding)"; O-C01 row gains keyfob chirp asset;
  pacing dependency note added.
- `games/game-1/REVISION_ROADMAP.md` — P2-3 (continuity wording fix)
  marked DONE via D-013.
- `PROJECT_STATUS.md` — v0.3.1.

---

## 2026-10-29 — v0.3.0 — Writers'-room mandate: review, research, proposals, sample, roadmap + title/span canon

**Source: the creator's international-level story mandate. All new
material is PROPOSED/review-labeled; no open question closed except
U-015 (by explicit decision D-010).**

### Decisions added to `decisions/DECISION_LOG.md`
- **D-010:** Game 1 subtitle established — **PROJECT-███: THE
  CONTRADICTION** (creator directive; U-015 CLOSED; DIE OR LIE
  superseded, archived in `archive/WORKING_TITLES_G1.md`; propagated
  to TITLE_REGISTER, TIMELINE, GAME_OVERVIEW, OPENING_SEQUENCE,
  SCENE_REGISTER).
- **D-011:** franchise span established — four games, more than ten
  years (span-level only; no calendar dates resolved).
- **D-012:** writers'-room mandate operationalized (deliverables A–E
  recorded; docs-only discipline reaffirmed).

### Created
- `games/game-1/REVIEW_WRITERS_ROOM.md` — A: what already meets the
  standard / what reads generic / cultural-grounding gaps, citing
  actual doc sections (crew monolith, over-clean aftermath lines,
  unanchored workplaces, unspent language texture; strengths
  confirmed too).
- `research/RESEARCH_PLAN_G1.md` — B: scene-location demands mapped
  to a verified real-anchor composite ([TERMINAL DISTRICT] proposal);
  TO-VERIFY gates T-1..T-8; method rules.
- `research/LOCATION_REFERENCES_G1.md` — the source ledger: Wongok-dong,
  Jeongwang-dong, Oido flats, Suin–Bundang/Line 4 spine, Sihwa tidal
  power station (spring ~7.8 m), Korean firearm law (validates
  EP01's no-shots default as realism), bonded-warehouse concept;
  lemma-miss honesty record (보세구역/Sihwa-complex 404s).
- `games/game-1/PROPOSAL_IMPROVEMENTS_G1.md` — C: crew humanization
  (P-1), foreman-misread persistence (P-2), quiet EP01-C3 sound echo
  (P-3), NPC life-priorities (P-4), language/register matrix (P-5),
  floor-texture pass (P-6), deliberate non-proposals (P-7).
- `games/game-1/SCENE_SAMPLE_E1-S05.md` — D: polished E1-S05 rewrite
  ("TIDE'S EDGE"), language tags + honorific placeholders, subtext,
  verified tidal anchors, ten-criterion audit + eight separate passes.
- `games/game-1/REVISION_ROADMAP.md` — E: P0..P3 priorities with
  gates, dependencies, risk notes.

### Updated
- `decisions/UNRESOLVED_DECISIONS.md` — U-015 row CLOSED (D-010);
  closures note updated.
- `franchise/TIMELINE.md` — Game 1 heading + span fact (D-011).
- `franchise/TITLE_REGISTER.md` — Game 1 row ESTABLISHED; rules 2–3
  updated; DIE OR LIE archived via `archive/WORKING_TITLES_G1.md`.
- `games/game-1/GAME_OVERVIEW.md` — title, subtitle row, out-of-scope
  note updated.
- `games/game-1/OPENING_SEQUENCE.md` — O-C00 title-card line now names
  THE CONTRADICTION (D-010).
- `games/game-1/SCENE_REGISTER.md` — O-C00 row subtitle-cell updated.
- `PROJECT_STATUS.md` — v0.3.0 snapshot.

---

## 2026-10-29 — v0.2.0 — Author-only lore expansion + Game 1 opening pre-production

**Source: the creator's pre-production brief (D-008 lore, D-009
docs-only directive). All new player-facing material is PROPOSED
labeled; nothing was promoted to canon without approval.**

### Decisions added to `decisions/DECISION_LOG.md`
- **D-008:** author-only lore additions (Hellbings created Bloodpath;
  Alpha-Z the first "alpha-z", a synthezoid demon rogue-labeled by the
  organization; demon-destruction fact with creator-reserved scope;
  handful of insiders; synthezoids incl. Zero taken by governments).
  U-016 closed (answer YES); U-017 partially resolved; residuals
  U-037..U-040 opened.
- **D-009:** pre-production-only directive — no implementation;
  MW III (2023) / MW 4 (2026) as principle-only design references;
  leading cases stay proposals.

### Created
- `games/game-1/OPENING_SEQUENCE.md` (O-C00/O-C01/O-C02 scene blocks;
  mystery-preservation section; option-agnostic design).
- `games/game-1/EPISODE_01.md` ("LOW TIDE" working label; leading case
  A; choice triangle; non-goals; alternatives B/C).
- `games/game-1/SCENE_REGISTER.md` (register + PROTOTYPE-FLAG systems).
- `games/game-1/DIALOGUE_DRAFT.md` (proposal lines; voice table; AI
  dialogue policy; attribution test).
- `games/game-1/MISSION_DESIGN.md` (objectives, routes, awareness
  ladder, consequences/reconvergence, prototype flags, research flags).
- `game-1/README.md` (registration note for the creator-created Godot
  project folder — the agent created the *note*, not the project).

### Updated
- `lore/AUTHOR_ONLY/`: MASTER_TRUTH (rows T-10..T-15; master question
  answered; sealed-windows refresh), BLOODPATH (BP-07; NOT-clause
  revision), ALPHA_Z (full rewrite under D-008), SYNTHEZOIDS (SZ-04;
  NOT-list updates; handling rule), DEMON_REALM (scarcity bridge;
  destruction↔fall adjacency flag; never-contain revision).
- `decisions/UNRESOLVED_DECISIONS.md` (U-004 proposal note; U-016
  closed; U-017 partially resolved; U-035..U-041 appended).
- `games/game-1/`: CLUE_REGISTER (EP01-C1..C3 rows + verification
  note), OPEN_QUESTIONS (pre-production section: U-004 options with
  recommendation, U-035, U-036, U-041), GAME_OVERVIEW (status row +
  v0.2 addendum: experience goals, presentation contract, references,
  reading order), STORY_OUTLINE (anchoring notes for A/B).
- `characters/AHSAN_ZERO.md` (guarded nature pointer — states no fact).
- `research/REFERENCES.md` (MW III (2023) and MW 4 (2026) principle
  rows; no-copy guardrail).

### Preserved
- The creator's Godot project at root `game-1\` (created by opening the
  engine on 2026-10-29 evening) — untouched by the agent; registered in
  `PROJECT_STATUS.md` and `game-1/README.md`.
- All v0.1.0 files unchanged except the deliberate updates above.

### Known flags carried forward
- Folder-shape watch-item: docs at `games\game-1\` vs. engine project
  at `game-1\`; canonical placement is the creator's call.
- U-004 remains the franchise-blocking decision; the EP01 draft is a
  leading case, not canon.
- `.zwork\` scratch directory at root (not workspace content).

---

## 2026-10-29 — v0.1.0 — Workspace established

**Workspace created by the narrative development agent at the creator's
direction. Franchise canon as of this date comes from two sources: the
kickoff directive, and a promoted legacy README.**

### Created
- Root: `.gitignore`, `PROJECT_STATUS.md`, `CHANGELOG.md` (this file).
- `franchise/`: FRANCHISE_OVERVIEW, TITLE_REGISTER, TIMELINE, CANON_RULES, SPOILER_POLICY.
- `lore/AUTHOR_ONLY/`: MASTER_TRUTH, BLOODPATH, ALPHA_Z, SYNTHEZOIDS, DEMON_REALM.
- `lore/PLAYER_KNOWLEDGE/`: GAME_1, GAME_2, GAME_3 KNOWN_FACTS.
- `characters/`: AHSAN_ZERO, AGENT_KIM, CHARACTER_INDEX, RELATIONSHIP_MAP.
- `factions/`: BLOODPATH, RUSSIAN_MAFIA, ITALIAN_MAFIA, SOUTH_KOREAN_MILITARY.
- `games/game-1/`: GAME_OVERVIEW, STORY_OUTLINE, CHAPTER_LIST, SCRIPT, CHARACTERS, MISSIONS, CLUE_REGISTER, OPEN_QUESTIONS.
- `games/game-2/`: GAME_OVERVIEW, STORY_OUTLINE, CHAPTER_LIST, OPEN_QUESTIONS.
- `games/game-3/`: GAME_OVERVIEW, STORY_OUTLINE, ZERO_RETURN, OPEN_QUESTIONS.
- `games/game-4/`: GAME_OVERVIEW, FINALE_CONCEPT, OPEN_QUESTIONS.
- `research/`: REFERENCES, SOUTH_KOREA, MILITARY_REALISM, CRIME_NETWORKS.
- `decisions/`: DECISION_LOG, UNRESOLVED_DECISIONS.
- `archive/`: README describing the archive's purpose (no drafts archived yet).

### Preserved
- `README.md` (the creator's legacy draft, predating this workspace) was
  kept. A clearly marked workspace guide was appended below the original
  text. The original title and paragraph were not altered.

### Decisions recorded
- D-001: Franchise skeleton and kickoff canon (see DECISION_LOG).
- D-002: Workspace location is `project-ahborn`, overriding the task's
  `project-ashborn` path. Reason: the folder already existed with prior work,
  and the folder name omits the "s" so the true designation PROJECT-ASHBORN
  is not spelled out in a directory name (consistent with the spoiler policy).
- D-003: Legacy README facts promoted to ESTABLISHED CANON: full name
  "Ahsan K. Sunno", developer "FRAZIYM SOFT", the Korean government as the
  authority that took Zero out of the classified Project-BloodPath facility,
  and the record of missions completed with no casualties.
- D-004: `.gitignore` excludes `lore/AUTHOR_ONLY/` by default; Git is not
  initialized and was not installed as part of this task.
- D-005: Spoiler-safe clue convention established (every player-facing
  ambiguity must carry a workable mundane interpretation; zero clues carry
  a scripted hidden meaning as of this date).
- D-006: The four-label status system (ESTABLISHED CANON / PROVISIONAL
  IDEA / AGENT SUGGESTION / UNRESOLVED QUESTION) adopted workspace-wide.
- D-007: Canonical unresolved-question ID registry fixed (U-001..U-034;
  see UNRESOLVED_DECISIONS). Cross-references aligned to the table.

### Known flags carried forward
- Tension between the legacy "no casualties" record and the writing standard
  that Zero must not be flawless — see UNRESOLVED_DECISIONS U-006.
- Git repository not initialized; `.gitignore` is dormant until then.
