# MISSION_DESIGN — Game 1, Episode 01 "LOW TIDE" (leading case A)

**Status: PROPOSAL (pre-production design, v0.4, 2026-10-29 — D-013
direction APPROVED with conditions: restart rule, exposure-feedback
channel, and guard texture adopted; lethal-hazard *behavior*
provisional pending independent verification).** Design
for the first playable episode under the leading-case assumption
(U-004, option A preferred but not approved). Framework anatomy and
standing rules live in `games/game-1/MISSIONS.md` — this file does not
duplicate them; it fills the Episode 01 layer. Scene IDs per
`SCENE_REGISTER.md`.

Standing constraints honored: no lethal-reward design; no AI dialogue
gating progression; every mechanic mundane; everything scoped for a
small team's vertical slice.

---

## Objectives

- **Primary (required):** reach and evacuate the unaccounted worker
  (the [GUARD] from the opening — the man whose forms, keyfob, and
  section numbers the player already knows).
- **Secondary (optional, never advertised harder than a listen):**
  assess the crew working the container face; observe without being
  observed.
- **Evidence (optional pickups; see `CLUE_REGISTER.md`):**
  - `EP01-C1` seal-face mismatch on the crew's container (inspect or
    pass within sight of the covered seal).
  - `EP01-C2` half-burned second manifest page in the shallows trench
    (a physical fetch; only reachable after the crew moves or is moved).
  - `EP01-C3` overheard phrase "third lift" (an audio pickup with no
    UI sting — it is heard or missed; nothing forces it and no UI
    ever surfaces it as an objective.
- **Explicit non-objective:** identifying, pursuing, or defeating any
  organization. There is none on-screen this episode.

## The missing man — ordinary texture (retained by the D-013 approval)

No new canon is claimed; his name, rank, and private history stay with
U-035/U-036. What the night can show, in ordinary objects and learned
sounds:

- **Why he is out there (mundane, and not a mystery):** night rounds
  run the bonded-row walkway on a fixed circuit; his **route card** —
  a guard-tour sheet, ticked in pencil — hangs at the gate post. A
  player who finds it knows where a man on rounds would be, because it
  is where the job put him. No errand, no secret: a working man on
  his route when the row caught. (An optional roster note — covering
  a colleague's round for overtime — was drafted and deliberately
  held: not added to the proposal content, per the creator's D-013
  approval decision 7.)
- **What the player can learn, without dialogue (finite, ambient):**
  the register book knocked open at the walkway's mid-point with his
  pencil ticks stopping mid-row; his thermos set down on a rail
  exactly where he stepped toward the noise; his circuit's small
  props (chalk valve numbers, the gate log's half-stamped page —
  proposed ambient props). Nothing is narrated; everything is found.
- **The keyfob stays a work tool (anti-plot-device note):** the
  two-note chirp is what it was in O-C01 — a radio's call-alert
  answering a page. In the night it sounds because dispatch pages the
  man's belt radio, and the episode routes and occludes it like any
  other sound. It "leads" because ears lead in smoke, not because the
  story says it must; range, battery, and silence stay honest, and it
  is never presented as a tracker.
- **Why the rescue matters (small, on purpose):** he is the first
  voice of the working day — the man who counted Ahsan in with two
  taps on the form and defended his clipboard against the world.
  Finding him completes a form instead of a heroics: the player hands
  the night back to a worker, and the register's last tick gets
  filled. No family, debt, or secret is invented here; if the guard
  carries a private reason for tonight, that is the creator's line to
  write, not a proposal's.

## Failure & danger design (D-013 approved with conditions — natural pacing, no clock)

**Adoption status (D-013 approval, 2026-10-29):** the no-clock rules,
the single restart point (E1-S01) and its Restart Mission / Return to
Main Menu handling, the stop-and-think-safely fairness rule, the
audio-first exposure channel, and the missing-man texture are
**creator-approved**. The three lethal states' *behavior* stays
**provisional**: their mechanisms and warning signs must be
independently verified (T-4-class gate) before any hazard is
scripted. Approval conditions are marked **(approval condition)**
below.

**Clock rules (binding):** the episode contains no countdown, no
hidden timer, and no elapsed-time failure trigger of any kind. The
response's progress and the fire's behavior advance by the player's
own movement milestones and choices — audible geography, never a wall
clock. Standing still to listen, plan, or inspect is always safe, and
nothing the player values decays while they deliberate.

**Danger ladder (proposed):**

- **Real exposure, recoverable:** smoke exposure (dosed by the air
  the player is in; restores fast in marked clean air; never advances
  while the player stands and thinks — deliberating in even bad air
  costs discomfort, never progress), heat-shimmer missteps, and a
  soaked drop into the trench. All are telegraphed before they bite;
  none is ever sudden. *How exposure is communicated is PROVISIONAL —
  see "Exposure feedback" below; the breath vignette is a candidate,
  not a decision.*
- **Setbacks (state changes, not deaths):** being spotted by the crew
  → PANIC → they run, and the page they meant to torch may go into the
  fire first (evidence worsened; the rescue itself stays possible). A
  forced-exit event (a stack-shift alarm in a zone the player has
  already triggered) pushes the player to the perimeter — re-entry
  stays open through another lane, and the changed dressing along it
  is grounded in the readable-signs system (event-staged fire,
  smoke pooling), not in fog.
- **Immediate (single restart point: mission start; never canon):**
  three named lethal states, each optional to enter; each readable
  *from its present condition* — a state the player can read whenever
  they look, not a sequence of cues to count on the way in:

  1. **The flashover module** *(reassessed per the D-013 review: the
     drafted "flashover pocket" between open container pairs could
     not physically flash over — flashover is an *enclosure*
     phenomenon).* The hazard is re-homed to the object that
     genuinely belongs in a bonded row and can behave this way: the
     steel-clad **customs inspection module**, burning inside with
     its door ajar, ventilation-limited. **Mechanism:** a fire boxed
     in a closed compartment builds a hot smoke layer that deepens
     downward and radiates heat into every lining; as the linings
     reach auto-ignition the whole interior goes at once, and the
     door gap vents a rolling flame front well past the threshold —
     anyone at the module face is caught with an escape window
     measured in seconds (firefighters are taught roughly 7–10 s even
     in full PPE). **Readable now, nothing to memorize:** smoke
     *pushing out* of every gap under pressure and pulsing with the
     fire's own breathing; the dark layer visibly sliding down the
     door gap (the neutral plane sinking); heat on the face from
     meters out with the door effectively closed; the door skin
     glossing and scorching; a rising interior roar with metal
     ticking; tongues of flame lapping inside the gap itself. Every
     sign is a standing condition: stand, read, and walk around it.
     Nothing punishes deliberation, and nothing lethal issues from
     anywhere the player cannot see and hear.

  2. **The stack-shift crush** *(mechanism and trigger re-anchored —
     the drafted "walks its shadow after the maze-heat event" read as
     a designer's landmine; it is replaced by the fire's own
     causality.)* A true-to-life lean: a stacked pair over a lane
     shortcut, one bottom container's corner seat undermined because
     fire has been eating the timber chocks and door skin beneath
     it. **Mechanism:** stacked containers rest their loads on
     corner castings over chocks; radiant heat plus a base fire char
     and undermine the footing; the unsupported load settles with
     grit-ticks and creaks until a casting loses its seat — and
     everything in the fall line goes under the lean. **Readable
     now:** the lean itself, with light visible under one bottom
     corner; fresh grit and debris trickling from the joint while
     the player watches (it is actively moving); a deep repeating
     creak-pause-creak from the loaded joint; heat scorch chalked
     across the lower face and the fire visibly burning along its
     base — the final escalation (flame reaching the undermined
     corner) is something the player watches approach from as far
     away as they like. The kill zone is the fall line, visible on
     the ground (the yard's own keep-clear paint and scattered
     debris); the lane never requires crossing beneath the lean.

  3. **The dead-air pocket** *(re-homed: standing smoke between two
     open stacks is not a credible asphyxiant; the oxygen-deficient
     version of the idea is real — and its true home is
     below-grade.)* The hazard moves into **the sunken service
     trench run**, the episode's one hidden lane, whose still water
     and low flow make the geometry exact. **Mechanism:** cooled
     combustion gases (CO, CO2) settle into and sit still in a
     below-grade cavity, displacing breathable air where fire has
     spilled smoke into the run — an oxygen-deficient atmosphere
     that offers no margin and no warning but its own stillness
     (Japan and Korea literally define confined spaces as "oxygen
     deficient dangerous places"; the confined-space fatality record
     is dominated by asphyxiant atmospheres — and, again and again,
     by would-be rescuers). **Readable now:** at the lip, the spill
     behaves like standing water — a flat, horizontal boundary
     visible where the layer pours over the edge; the run's water
     lies uncannily still beneath it; the fire's roar cuts off as if
     a door were shut on it; your own splashes come back flat and
     near; the guard's two-note chirp thins and dulls across the
     lip. Entry at the lip is survivable and backing out is one
     stride; what kills is *continuing deeper* after every sense has
     said the air changes here — and the marked alternate route (the
     maintenance ladder up into the container maze, a few meter-marks
     in) belongs to the trench itself, so the hazard is avoided
     without abandoning the hidden lane's logic.

- **Fairness rules (binding):** every lethal state is optional to
  enter and has a marked alternate route; each is lethal only in a
  *condition* a player can read at a glance — at least two standing
  signs, one visible and one audible, present for as long as the
  danger is (a condition, not a sequence: nothing requires
  remembering which cue came when, and nothing lethal ever
  originates off-screen). **Pausing is never punished (approval
  condition):** no hazard
  advances because the player stopped to read a clue, listen, or
  decide — a decision made outside the kill zone is a safe decision
  by rule. HUD honesty: no countdown UI anywhere in the episode;
  exposure feedback per the PROVISIONAL options below (the vignette
  is no longer assumed).
- **Restart-fairness consequence (single restart point):** with no
  mid-mission checkpoint, a death costs the whole mission — which is
  exactly what makes the telegraph rules above load-bearing:
  anything that can kill must be readable from safety a full
  approach away. The design accepts that trade deliberately and
  hands it to prototyping as a bar to meet, not a hope.
- **Death handling (exactly one restart point — D-013 approval,
  decisions 2–3):** a death offers **Restart Mission** and **Return to Main
  Menu** — nothing else. There are no lane-entrance or mid-mission
  checkpoints; the only restart point is the mission's start
  (E1-S01). Restarting resets the mission's gameplay state
  consistently and fully to that snapshot: hazard staging, the
  crew's awareness ladder, the evidence set (EP01-C1..C3), route
  openings, and the guard's fob stage all return to mission-start
  condition. Character and story state established before the
  mission (O-C01's guard-mood and strap-slip flags) is not mission
  state and does not reset. Restart honors a once-viewed `[SKIP]` on
  the E1-S01 cinematic while preserving the mission-start restart
  state (approved, decision 4). **Canon flag:** death and restart are player
  mechanics, never story events — no corpse narration, no dialogue
  that remembers a retry, and the recorded night still ends at
  E1-S05 with the man found; Zero's canonical death remains only the
  Game 3 established event (never stated, implied, or foreshadowed
  here).
- **The missing man never dies by player action — ever.** With timers
  removed, "too slow" no longer exists. If the player exits the bond
  row without reaching him (by choice or via a setback), responders
  find him instead — triggered by that exit, not by elapsed minutes —
  and the episode still ends at E1-S05 with a colder, shorter
  aftermath (fewer witness lines; lower guard-mood flag; the
  personal-gratitude thread closes before it opens). The cost remains
  empathy, not a game-over.
- **Escalation penalty (the Confront path), unchanged:** if the player
  is spotted by the crew and closes to contact, the [CREW LEAD] may
  draw his sidearm. By default **no shot is fired in the episode**; a
  discharge can occur only under player aggression (blocking a retreat
  with the man still at melee range), and the outcome state is *worse*:
  injury on a crew member (paperwork chases the yard for weeks),
  legal-document aftermath in E1-S05, evidence more fragile. This is
  the "lethal play earns worse endings" norm working at smallest
  scale. Zero dying to a gunshot is deliberately excluded at design
  level (it would contradict the no-shot design and sit badly against
  U-006's reconciliation, which stays open and untouched).

### Exposure feedback — adopted with conditions (D-013 approval)

Smoke exposure is Tier 1 (recoverable; restores in marked clean air;
never advances while the player stands and deliberates). How the
player *perceives* it is an open creative decision. Three candidates,
most intrusive first:

- **(a) Breath vignette (screen-edge darkening + breath audio).**
  Most legible: graded, always readable, works with sound muted.
  Most intrusive: it permanently shades a dark yard the player is
  meant to want to *look* at; risks reading as a health bar (players
  start optimizing a meter instead of reading a world); and a
  decaying meter is one step from a soft countdown, which the
  no-clock rule forbids.
- **(b) Audio-led (Zero's breathing thickens with dose; one distinct
  hard cough marks the turn-back line; steady quiet marks clean
  air).** Native to the episode's whole grammar — hearing is the
  episode's leading sense, and the feedback becomes part of the
  fiction rather than an overlay. Diegetic; zero frame occlusion.
  Risks: headphone dependence and hearing accessibility; fuzzy
  gradation; fairness leans on the audio mix shipping exactly right.
- **(c) Environmental-only (visible smoke layering, steam and cinder
  behavior, Zero's brace-and-hack idle at threshold).** Zero UI;
  matches the "environment is the tutorial" house style. Risks: the
  player's own body state is the least readable channel of the three
  in first-person view; alone, it misses the fairness bar.

**Adopted (D-013 approval, decision 5): (b) audio-first, with (c) as
its environmental support, and (a) demoted to an optional
accessibility fallback.** The vignette stays **PROVISIONAL** until
usability and accessibility testing decide its default state (off by
default until then; surfaced in the pause menu). Reasons (recorded):
one distinct hard-cough beat is memorably *fair* without
memorization; it never occludes the frame; and clean air announces
itself as sound leaving — consistent with the night's ear-led
grammar. Binding conditions on this channel: **coughing is never the
sole warning of lethal exposure (approval condition)** — the
hard-cough beat always rides with environmental support (the marked
clean-air and layer-line readings above), and every lethal state
carries its own standing visible + audible condition signs; and
nothing decays while the player stands still, under any channel.

## Routes and tactical alternatives (E1-S02/S03)

Three lanes into the bond row, each teaching one reading skill:

1. **The gate lane (fast, loud):** straightest line; broken light field;
   the crew's lamp sweep catches movement. Trade: speed for exposure.
2. **The container maze (quiet, slow):** walls of steel occurring every
   which way; sound is the reliable sense (occlusion); the keyfob beep
   resolves direction better than sight. Trade: time; smoke pools
   longer between stacks.
3. **The service trench (hidden, conditional):** low-tide standing
   water exposes the trench lip; the container maze's floor shortens
   the route underneath sight-lines; heat stress from the pipe runs.
   Trade: exhaustion/heat damage risk — and the **dead-air pocket**
   sits in this lane's deeper run (the hidden lane carries the
   night's quietest danger); reading a map you can only see a slice
   of.

All three lanes pre-teach the night's sign language in harmless forms
on the way in: heat-shimmer on a distant stack face; a settling
creak-and-tick under load from a stack the player keeps well off (the
morning's braceable crates taught *fix-it*; the night's leaning steel
teaches *keep off* — one sign family, two lessons); a shallow cuff of
dead air at the trench mouth, where stepping back is one stride. Each
danger's sign is its condition, standing in plain view whenever the
player looks — sight-reading, not recall. No HUD coaching — the
environment itself is the tutorial.

## Enemy awareness and pacing (E1-S03)

- **Cast of the crew (3):** [CREW LEAD] (sidearm *carrier*, never by
  default a shooter); CREW 2 (flashlight + nerves); CREW 3 (pulling,
  the strong quiet one).
- **Awareness ladder:** IDLE → TENSE (a wrong-lane sound) → SEARCHING
  (both move, lamp sweep widens, one takes the high walk) → PANIC
  (only if engaged; the lead may draw; the others may run — running is
  *the* loss state for evidence): a panicked crew abandons the crate
  and the page they were going to torch. Reading before retreat is
  where evidence is won.
- **Pacing rule:** one crew encounters per lane max; ambient barks
  carry the rest. No respawn-loop enemies; if cleared, the lane stays
  clear (a rescue mission, not a shooter).
- **No clock on the crew either (D-013):** the awareness ladder is
  driven by proximity, sight, and sound events — never by elapsed
  time. A patient, quiet player who never crosses a lamp or a lane is
  never punished for taking the time to listen.

## Environmental interactions & evidence bite

- Sprinkler stubs and a burst hose hydrant (steam corridors — cover
  that both sides can't see through; the crew's lamps blind THEMSELVES
  in them).
- Forklift dead on the gate lane (loot pinata it is not; just a
  landmark and a line-of-sight anchor).
- The smoke as a *curtain, not a clock* (D-013): the playable space
  offers more light and less mystery as the player's own milestones
  trigger the response's arrival (audio only, geographic). Crew barks
  and far sirens carry the stages — hearing, not a HUD, replaces the
  clock. Evidence dies with delay; knowledge does not.

## Consequences & reconverging branches

| Path taken | Evidence state | E1-S05 aftermath texture | Flags to save |
| --- | --- | --- | --- |
| Fast rescue (no read) | None | Colder; shorter; guard's personal thread thins | guard_mood_ok; evidence=0 |
| Shadow crew (stealth) | EP01-C1/C2/C3 obtainable | Guard's aftermath in full; [FOREMAN] line intact | evidence={1,2,3}; crew_saw=false |
| Confront | Evidence poorer (page burned by fleeing crew) | Legal-document texture; paperwork bloat noted | crew_engaged=true; injury=crew |
| Hand-off (call it in early) | Dependent on when | Procedural texture; slowest but cleanest | police_called=true |

All branches reconverge at E1-S05 (dialogue flexes on flags) and E1-S06.
The design keeps branches *limited but meaningful*: one fork, four
flavors, one shared sequence.

## Prototype-flag systems (build-order notes for the eventual slice)

1. Smoke volumetrics — fallback: fog volumes + sprite sheets + light
   shafts (acceptable read for a slice).
2. Audio occlusion + reverb zones (the core of the trench/maze read).
3. AI awareness ladder + hearing model (three-actor scale only).
4. Restraint melee set (throw, pin, bind; no lethal finishers).
5. Evidence pickup UI (photo/inspect/document overlay).
6. Consequence-flag persistence (guard mood, evidence set, crew
   engaged).
7. Prop physics + safety triggers (the opening's barrel slip uses its
   scripted fallback here: a trigger fires the strap animation at a
   fixed moment; full physics only if it proves stable).
8. Fire propagation — scripted, not simulated: flame volumes on
   artist-placed anchors. A dynamic fire solver is out of slice scope.

## Research flags (before any of this is scripted)

- **Korean firearm/legality realism:** a bonded-warehouse crew
  carrying a pistol in Korea is *criminal* and *rare*; verify against
  `research/SOUTH_KOREA.md` and `research/CRIME_NETWORKS.md` leads so
  the crew reads as desperate-and-armed-for-a-day, not as a militia.
  Also verify bonded-warehouse fire-response procedure text and
  harbor district geography for prop papers.
- **Fireground sign verification (D-013 approval condition 1):** the three lethal
  states now rest on mechanism-level behavior — flashover in an
  enclosure (hot layer sinking, auto-ignition, vent-front past the
  opening), undermined stack footing, and oxygen-deficient trench
  atmospheres. Provisional grounding: English Wikipedia "Flashover"
  and "Confined space" (ledger §10, accessed 2026-10-29). The
  *readable signs* (pushing/pulsing smoke at the door gap, the spill
  layer at the trench lip, settling creaks) are fireground reading
  conventions — TO-VERIFY in a T-4-class pass before any sign is
  scripted; Korean safety vocabulary (산소결핍위험장소 and friends)
  rides the T-7 language pass.
- **Smoke/fire rendering budget:** volumetric cost at night against a
  small team's assets — the fallback needs to be an art-pass plan, not
  an apology.
- **Dialect/subtitle pipeline:** bilingual subtitles (Korean/Bengali/
  English mix) with placeholders swapping cleanly; block layout per
  `DIALOGUE_DRAFT.md` production notes.
