# OPENING_SEQUENCE — Game 1 · PROJECT-███

**Status: PROPOSAL (pre-production draft, v0.4, 2026-10-29 — D-013
approval recorded: the O-C01 guard-texture plants are retained).**
Author-side design document. Nothing here is player-experienced until
built, and nothing here is canon until the creator approves the option
it depends on. Depends on: U-004 (leading case A used as the working
assumption for scene O-C02's exit), U-035 (all proper nouns here are
placeholders), U-036 (supporting cast roles are provisional).

Cross-references: `EPISODE_01.md` (the episode this opens into),
`SCENE_REGISTER.md` (IDs, durations, assets), `DIALOGUE_DRAFT.md`
(proposal dialogue only), `MISSION_DESIGN.md`, `CLUE_REGISTER.md`,
`franchise/SPOILER_POLICY.md`.

---

## Why this opening deserves to exist

The franchise's promise is a gap: an ordinary man carrying an unexplained
record, in a lived-in South Korea, while something hidden waits under the
city's ordinary light. An opening is where the player decides whether the
ordinary half of that gap is *worth* something. So this opening spends
its first minutes earning the ordinary: the commute, the yard, the shift,
the teasing, the small consequences. It never shows what Zero was. It
shows what Zero is **for now** — a good worker who notices things.

Three jobs, in order:

1. **Settle the player in a place, not a plot.** The city is the first
   character. Korean-drama texture: hierarchy, saving face, banter with
   an edge, unspoken debts.
2. **Teach the grammar the whole game speaks in:** noticing, restraint,
   paperwork, consequences. Every verb the player learns before the
   title fade is a verb the campaign later taxes.
3. **Break the ordinary in a way that stays mundane.** The intrusion
   (O-C02 → EP01) is fire and theft and luck — never mystery. The
   franchise's silence discipline starts here: the player ends the
   opening knowing *nothing* supernatural exists, and never being told
   otherwise.

Design-reference note (D-009): Modern Warfare III (2023) and Modern
Warfare 4 (2026) are used at principle level only — begin with clear
stakes, teach verbs inside real tasks, keep objectives readable, let
characters carry tone through talk, alternate pressure and release.
Our opening deliberately **inverts the war-movie cold open**: the first
"operation" is a shift, not a raid. No mission, dialogue, characters,
storylines, locations, or assets from those products are used.

---

## Structure at a glance

| Scene | ID | Class | Span (scope estimate only — non-binding) | Purpose one-liner |
| --- | --- | --- | --- | --- |
| ORDINARY LIGHT | O-C00 | Cinematic | ~75 s | Settle place, era texture, and the ordinary before anything happens |
| MORNING SHIFT | O-C01 | Playable | ~4 min | Teach the game's verbs in a real working day; land two small choices |
| STILL WATER | O-C02 | Bridge | ~75 s | Close the day; the intrusion enters; hand off to EP01 |

Total opening length is player-determined — there is no completion
target, and nothing in the playable span punishes lingering. Scope
budgeting estimate only: the two cinematic beats (O-C00, O-C02) are
authored film with fixed lengths; the playable O-C01 runs as long as
the player's attention does. All of it stays vertical-slice
reposable. Scene IDs: `O-C00`, `O-C01`, `O-C02`; Episode 01 picks
up at `E1-S01` (see `SCENE_REGISTER.md`). Only one environment family is
required (harbor terminal yard + street approach) — deliberately small.
All proper nouns are placeholders pending U-035.

---

## Scene blocks

### O-C00 — "ORDINARY LIGHT" (cinematic)

- **Location/time:** Pre-dawn, harbor-road bus, then the terminal gate
  of [TERMINAL DISTRICT] (invented district, U-035). Thin rain ending.
- **Characters present:** Ahsan (silent); incidental bus passengers and
  dockside workers; a gate [GUARD] figure seen once, briefly (his face
  is learned properly in O-C01).
- **Before the scene begins:** Nothing — this is the cold open.
- **Immediate objective (filmic):** wake the city before the player is
  asked anything of it.
- **What the player sees/hears:** A ride shot over Ahsan's shoulder — a
  mostly Korean bus, one worker asleep against the glass; a radio
  call-in show handles a remittance-transfer question patiently (plain,
  procedural, no exposition about Ahsan); cranes lean far off; the
  bus's stop request chime; a gate light turns. Title card arrives over
  the gate: PROJECT-███: THE CONTRADICTION (ESTABLISHED per D-010), then the FRAZIYM
  SOFT card. No dialogue from Ahsan yet — the player should be curious
  about a man this quiet.
- **Learns:** place and register. Working town, contemporary-ish era
  (U-013 unresolved), a Bangladeshi worker among Korean workers, early
  light, no threat anywhere.
- **Deliberately withheld:** everything — the record, Bloodpath, the
  future. This scene's whole job is the *absence* of stakes.
- **Emotional objective:** settle; belonging and apartness at once (he
  is on the bus everyone rides, and also a little outside it; the
  camera never says which).
- **Exit/transition:** match cut on the gate light — from cinematic to
  control handover at the punch-in post (O-C01).
- **Assets:** bus interior module; harbor-gate backlot; 5–8 background
  passengers (loop anims); rain/gull/engine ambience; ~40 s radio
  program audio (script subject to approval; no real frequencies or
  numbers); title/subtitle pipeline; bilingual subtitle kit.
- **Difficulty/dependencies:** low. Radio script approval + subtitle
  pipeline are the gates. Uses the opening's core environment only.

### O-C01 — "MORNING SHIFT" (playable)

- **Location/time:** Terminal interior, canteen threshold, yard. Morning,
  after the title.
- **Characters present:** Ahsan (player); **[GUARD]** (provisional role,
  U-036) — a defensible, tired guardian of a clipboard empire;
  **[FOREMAN]** (provisional role, U-036) — structure in human form;
  3–4 yard coworkers (background).
- **Before the scene begins:** O-C00's gate light; the player has just
  received session control with zero tutorial popups.
- **Immediate objective (player-facing):** get through the morning the
  way everyone does — clock in, take the checklist, help restack a
  leaning pair of crates, take the charge the day hands you.
- **What the player does:** five learnable verbs, all inside real work:
  **clock in** (diegetic stamp pad), **fetch** (checklist), **inspect**
  (leaning crates — the moment the player first slows down and looks),
  **secure** (re-tape + brace; a small interact chain with hand animation),
  **choose** (two decisions below). No combat. No threat. No clock:
  every verb is examinable at leisure, and lingering earns real texture
  (see the keyfob plant below), never a ticking penalty.
- **Two small choices, logged silently to the save:**
  1. **The lane.** The fastest path to the stack crosses a
     restricted-traffic lane. [GUARD] is mid-scolding a driver about a
     misfiled form when the player walks it (or walks around). Walking
     it changes nothing the player can see yet; it flips a guard-mood
     flag later rather than sooner.
  2. **The slip.** A barrel strap gives on a lift bed above the walkway.
     The player can **shout a warning** (worker below stops in time,
     small thanks, small fuss) or **step in and brace** (heavier
     physics moment, heavier thanks, the [GUARD] arrives a beat too
     late and is embarrassed about it). Either way the day continues —
     the beat is competence shown as *attention*, not heroics.
- **The keyfob plant (continuity fix, D-013):** during the gate stamp,
  [GUARD]'s radio keyfob chirps twice on the counter rail — a plain
  two-note chirp he silences mid-ritual without breaking his form
  cadence. The sound is planted once, never named, never highlighted;
  Episode 01 (E1-S02) later asks the player to follow exactly this
  sound in the dark — this beat is what EPISODE_01's "the audio motif
  O-C01 taught passively" refers to.
- **Guard-texture plants (retained, D-013 approval):** two ordinary
  papers live at the gate post and are never named — his **night
  route card** (the bonded-row walkway circuit, ticked in pencil) on
  the pinboard, and the **register book** he re-stamps each round.
  Daylight plants; Episode 01's night can pay both off through
  ordinary finding (see `MISSION_DESIGN.md` "The missing man"). No
  backstory attaches; U-035/U-036 stay untouched.
- **Interpersonal tension:** [GUARD] defends his forms against the
  world; [FOREMAN] treats feelings as line items; nobody is impressed
  by Ahsan, and that is the point — being treated as just another pair
  of hands is his daily privacy. The player may notice — or not — that
  Ahsan's eyes find the strap failure a half-second early. Never
  called out, never explained.
- **Beats:** gate stamp (keyfob chirp plant) → canteen tease
  ([GUARD] unhappy about yesterday's checklist, clipping tone, zero
  menace) → the leaning crates → the lane choice → the strap slip →
  foreman's clipped "back on rotation" — a working day's whole arc in
  miniature.
- **Dialogue:** proposal blocks `D-O-C01.1` / `D-O-C01.2` in
  `DIALOGUE_DRAFT.md`. Names stay placeholders until U-036.
- **Information revealed:** he works here; the yard's rhythm; that
  noticing is his mode of moving through a place. **Withheld:** the
  record, Bloodpath, capability history, the future.
- **Emotional objective:** the player's stake is small and real — get
  through the day well. Comfort with just enough irony.
- **Exit/transition:** shift end fades toward O-C02; the strap-slip
  resolution seeds nothing outward — it is the game's first private
  memory of the player.
- **Assets:** terminal yard interior set; [GUARD]/[FOREMAN] character
  models + anims; interact verb set (stamp, fetch, tape, brace); prop
  physics for the barrel slip (**PROTOTYPE-FLAG: prop physics and
  safety triggers**); diegetic UI stamps; keyfob chirp audio (two-note
  motif, reused at E1-S02) (**PROTOTYPE-FLAG: distance/occlusion audio**
  also carries it); yard ambience, PA stems; save-flag system
  (**PROTOTYPE-FLAG: consequence flag persistence**).
- **Difficulty/dependencies:** medium-light. The barrel-slip beat is the
  opening's most technical moment; if physics proves fragile, it
  degrades to a scripted near-miss without losing the beat's meaning
  (documented fallback in `MISSION_DESIGN.md`).

### O-C02 — "STILL WATER" (bridge to EP01)

- **Location/time:** End of shift, evening, gate and yard edge; low sun.
- **Characters present:** Ahsan alone on screen; distant voices, a far
  siren that may be nothing.
- **Before the scene begins:** O-C01's last flag resolved.
- **Immediate objective (filmic):** the waiting-stillness before an
  ordinary city asks an ordinary man an ordinary-sized question.
- **What the player sees/does:** a short walk to the gate junction with
  free look; optional examines (a torn manifest corner by the fence;
  a shuttle bus board); a PA channel test tone; then, on the water
  line, a soft orange bloom — night-shift emergency lights at the
  bonded-warehouse row. No music sting. The scene ends before the
  player understands it.
- **Branch-in note (U-004):** the *content* of what happens next is the
  franchise-level pending decision. This document is drafted against
  **leading case A** (container-yard fire + a pilferage crew —
  `EPISODE_01.md`). If the creator selects option B (a summons from
  Zero's past) or C (a document/name surfaces), only this scene's exit
  beat and E1-S01's alarm content change; O-C00/O-C01 stand unchanged.
  This is deliberate: the opening is engineered to be option-agnostic.
- **Information revealed:** the yard has a neighbor (the bonded
  warehouse row) — geography, not plot. **Withheld:** the cause, whose
  crate, who the men are, anything about anything hidden.
- **Emotional objective:** a held breath. The player should feel the
  evening's weather change without a single genre word being spoken.
- **Exit/transition:** hard cut to EP01 on the first alarm tone
  (E1-S01).
- **Assets:** gate/yard reuse; manifest-corner prop; PA stem; far-siren
  audio with distance occlusion (**PROTOTYPE-FLAG: distance/occlusion
  audio**); one optional CG-distant lighting change (transparent
  fallback: light bloom only, no geometry across the water).
- **Difficulty/dependencies:** low.

---

## Mystery preservation (long-term discipline)

- The opening **asserts nothing** about the franchise's hidden layer.
  No folklore, no graffiti, no "off" worldbuilding. The untouched
  surface is the surface.
- Every optional examine in O-C02 (manifest corner, bus board) is
  carried into `CLUE_REGISTER.md` only where it earns an entry with
  two mundane readings; a torn paper is allowed to just be litter.
- The first player-facing fracas is **fire + theft**, both fully
  mundane, chosen so Games 2–3 can reopen any question without the
  opening having said anything it would have to unsay.
- Names the opening will never say: Bloodpath (per U-014, the name
  isn't even paper-visible yet), Alpha-Z (never player-facing in
  Game 1 — author-only canon, `lore/AUTHOR_ONLY/ALPHA_Z.md`), any
  mafia network, synthezoid, demon, or PROJECT-ASHBORN.
- Checklist compliance: `franchise/SPOILER_POLICY.md` §6 applies to
  every asset list above (signage, radio script, prop papers).
