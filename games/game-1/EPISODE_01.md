# EPISODE_01 — Game 1 · PROJECT-███

**Working title: "LOW TIDE" — PROVISIONAL, not approved.**

**Status: PROPOSAL (pre-production draft, v0.4, 2026-10-29 — D-013
direction approved with conditions; restart rule and exposure channel
adopted; lethal-hazard behavior provisional pending verification).**
This
episode is drafted as **leading case A** under U-004 (the inciting
event is an open franchise decision the creator still owns). Options B
and C are registered alternatives in `games/game-1/OPEN_QUESTIONS.md`;
none of the three is canon. Read this document as: *here is what the
first episode would be, if the creator picks A.*

Cross-references: `OPENING_SEQUENCE.md`, `SCENE_REGISTER.md`
(E1-S01..E1-S06), `DIALOGUE_DRAFT.md`, `MISSION_DESIGN.md`,
`CLUE_REGISTER.md` (EP01-C1..C3), `OPEN_QUESTIONS.md`.

---

## Premise (leading case A)

The player's shift ends. Across the water at the bonded-warehouse row —
the terminal's neighbor, ordinary geography established in O-C02 — a
container stack is burning. The alarm state is early: sirens are far,
the district is a maze of lanes, and a night man of the yard's own
watch — the [GUARD] whose keyfob chirped twice at the gate that
morning — is unaccounted for behind the burning row. The player goes in the
way a groundskeeper would: through openings, along walls, against the
smoke's grain. The episode's public problem is **rescue and don't get
hurt**. Its quiet second problem — available but never required — is
that the fire is drawing more company than fire should: three men,
unhurried, dragging one particular container clear of the response
lane before the fire crews can read its face.

Nothing supernatural. No organization named. No antagonist. The men
are local criminal labor (what local criminal labor means, and which
network if any profits, is deliberately undecided — U-008/U-009 stay
untouched).

## Mission objective & structure

- **Player-facing objective (required):** reach and evacuate the
  missing worker. Simple, legible, MW-principle-readable.
- **Optional layer (the player may never touch it):** observe what the
  crew is doing; end the episode holding evidence or holding nothing.
- **Structure:** one continuous playable night with two authored
  seams: S03 (the choice triangle) and S05 (aftermath). Six scenes,
  E1-S01..E1-S06, all in `SCENE_REGISTER.md`.

## Gameplay loop

Search-and-move under sensory pressure: smoke reduces sight and
sound-realism (audio occlusion), heat and debris shape viable lanes,
and the missing worker is found by **listening** (his radio keyfob's
beep — the same two-note chirp O-C01 taught passively at the gate).
The loop is: read a lane → decide speed vs. quiet → move → gather
(evidence/eyes) → converge. Every mechanic here is mundane FPS
vocabulary, tuned slow: this episode's combat is optional and small
by design.

**No clock, anywhere (binding rule, D-013):** the episode contains no
countdown, no hidden timer, and no elapsed-time failure trigger of
any kind. Urgency is audible geography — the response's approach, the
fire's own behavior, the cough getting louder — and readable
environment, never a wall clock. Lingering to look, listen, or
reconsider is never punished: inspection buys texture (ambient barks,
readable signs), not risk ticking up. Anti-padding likewise holds:
every inspection route yields real authored content in finite sets,
so lingering never becomes an empty farming loop.

## Player choices & consequences

The episode has exactly one big fork (S03) and two small ones, all
converging at S05:

| Choice | Player act | Immediate consequence | State carried to EP02 door |
| --- | --- | --- | --- |
| Fast rescue | Ignore the crew | Least risk; the crew finishes and melts away | The crate's question is never opened; [GUARD] survives annoyed, wet, and keeps his keyfob |
| Read before rescue | Shadow the crew first (stealth) | Evidence obtained (EP01-C1/C2/C3); rescue takes longer; smoke exposure risk rises | Evidence held; the crew's faces seen; if spotted, the crew may bolt and one lane turns hostile |
| Confront | Intercept the crew (melee restraint — no firearms from Zero) | Loud; risk spikes; the pistol carrier may draw (**PROTOTYPE-FLAG escalation rules in `MISSION_DESIGN.md`**) | Mixed outcome: man saved faster; evidence harder; possible injury to crew; legal-document aftermath in S05 |
| Hand it off | Call it in at any evidence phone/point | Response becomes procedural; the player's silent night becomes paperwork | Clean record; slower episode; evidence amount depends on timing |

Forbidden stakes: no chase set piece, no shootout against a crew that
should stay small, no boss, no reveal of affiliation, no Zero monologue
about what this reminds him of. The episode ends with a man safe and a
half-burned piece of paper the player may or may not have read.
(Leaving the bond row without the man — by choice or via a setback —
hands the finding to responders: still no timer, still an ending at
S05, just colder.)

## Pacing — natural, no clock (D-013)

The episode is player-paced end to end. No completion time is targeted,
required, or implied; scenes advance on their own event logic, not on a
schedule. The two cinematic beats (S04's document overlay, S06's
transition) are authored film with fixed lengths; every playable span
runs as long as the player's attention does — inspecting, listening, and
route-reading are always safe, and the authored texture along each route
is finite (real content, no farming loop).

## Failure states (D-013 approved with conditions — full ladder in `MISSION_DESIGN.md`)

- **Immediate (death = single restart point, never story canon):**
  the mission has exactly one restart point — its start (E1-S01). A
  death offers **Restart Mission** / **Return to Main Menu** only; no
  lane-entrance or mid-mission checkpoints exist, and restarting
  resets the mission's gameplay state consistently to that snapshot
  (hazard staging, crew awareness ladder, evidence set, routes — all
  included). Three named lethal states, all optional to enter and
  each readable from its standing condition (no cue-sequences to
  memorize): the **flashover module** (the customs inspection box
  burning with its door ajar — an enclosure fire must; the drafted
  open-pair version could not), the **stack-shift crush** (a pair
  whose footing fire is undermining), and the **dead-air pocket**
  (the oxygen-deficient tone of the sunken trench run). Nothing
  lethal ever originates off-screen; the crew's sidearm never kills
  Zero (no-shot design preserved). A player death is a retry
  mechanic, and the *recorded* night is untouched.
- **Recoverable setbacks:** smoke exposure (channel ADOPTED — audio-
  first with environmental support; the cough is never the sole
  warning of lethal exposure; the optional vignette fallback stays
  PROVISIONAL until usability/accessibility testing; never sudden,
  never advancing while the player stands and thinks), being spotted
  by the crew (PANIC: they run, evidence worsens), and forced-exit
  events that push the player to the perimeter with re-entry open
  through another lane.
- **Alternate outcomes, not failures:** if the player leaves the bond
  row without reaching the missing man — by choice or via a setback —
  responders find him instead (triggered by that exit, never by
  elapsed time); the episode still ends at S05, colder.
- **The missing man never dies by player action. Ever.** The episode's
  canonical outcome always ends at E1-S05 with him found — by Zero or
  by responders. Zero's canonical death remains only the Game 3
  established event; nothing in any ending of this episode states,
  implies, or foreshadows it.

## Combat / exploration / stealth / dialogue requirements

- **Combat (optional, capped):** improvised restraint melee only; one
  firearm *threat* exists (the crew lead's sidearm). By default no
  shots are fired in the episode; a discharge can occur only if the
  player escalates — and that outcome is a worse ending, not a
  rewarded one.
- **Exploration:** the smoke bars honest walking; every route requires
  reading (gate gaps, container faces, standing water at low tide
  exposing a service trench lip).
- **Stealth (optional):** the episode must be completable with zero
  stealth. Shadowing is a bonus path, therefore all its rewards are
  evidence, not power.
- **Dialogue:** proposal blocks `D-O-C01.1`, `D-E1-S03.1`,
  `D-E1-S05.1` in `DIALOGUE_DRAFT.md`; ambient crew barks are authored
  placeholders. AI-assisted dialogue (if later adopted) may fill only
  ambient barks and may never gate progression, evidence, or combat
  timing — policy note in `DIALOGUE_DRAFT.md` production section.

## Mission conclusion & transition (E1-S05/S06)

The missing worker — the [GUARD] from O-C01, the man with the keyfob
and the forms — is alive: embarrassed, reddened by smoke, standing in
the shallows with his clipboard held above water like it matters more
than his shoes. The [FOREMAN] arrives with the real mower-hum of the
response finally at the gates. The dialogue says exactly three things:
he is safe; the night was stupid; tomorrow the shift happens again.
No gratitude ceremony (the franchise's earned-recognition rule). The
episode's last shot is the recovery crews' lamps coming on across the
water — **no cliffhanger, no
mystery tease**: a working night ending, and one small object in
Ahsan's pocket if the player earned it. (Player-death retries inside
the smoke are mechanics, not canon — see **Failure states** above.)

E1-S06 hands the session to the city pulse with **Episode 02
deliberately unwritten** (U-041): the next episode's design waits for
the creator's decisions on U-004 acceptance, U-005 (exit terms),
and U-007 (antagonist).

## Explicit non-goals (this episode will not contain)

1. Any mafia network named or implied (U-008/U-009 untouched).
2. Any Bloodpath trace — the name stays off-screen (U-014).
3. Any supernatural seam; every odd thing stays explicable
   (`CLUE_REGISTER.md` discipline).
4. Any statement of who the crew works for; the *question* is the
   product, not the answer.
5. Any reward for lethal play; the no-casualties legend (U-006) is
   honored by the tools offered, not by punishing players who use
   them poorly.

## Why this episode deserves to exist

It makes the player *feel* the franchise's central bargain once, at
small scale: the world will hand Zero ordinary trouble, and quietly
offer him extraordinary tools he has no business carrying in public.
Choosing not to use them — or using them too freely — is the whole
game in miniature. It also plants the campaign's mundane criminal
floor (theft, paperwork, insurance) so Games 2–3's larger frames
arrive as escalation, not genre-swap.

**Alternates (registered under U-004):** Option B — a summons from
someone in Zero's past pulls him across the city (uses location
count one smaller, but spends "his past" early); Option C — a
document/name surfaces during ordinary work (cheapest scope, but
underplays the episode's capability showcase). Recommendation
recorded in `OPEN_QUESTIONS.md`; approval belongs to the creator.
