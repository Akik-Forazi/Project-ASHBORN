# DECISION_LOG — PROJECT-███ workspace

**Classification: safe (author-side operational).** The register of
decisions that changed what is canon or how the workspace behaves.
Append-only; entries are never rewritten, only superseded by later
entries that say so.

Format: `D-### · date · what was decided · source · status ·
links (files updated / conflict flags)`.

---

## D-001 · 2026-10-29 · Franchise skeleton and kickoff canon

The creator's kickoff directive establishes the following as canon
(source of truth for the whole workspace):

- Four-game franchise; public designation **PROJECT-███**; true
  designation **PROJECT-ASHBORN** withheld from players until Game 4.
- Game 1 protagonist: Ahsan, callsign **Zero**, 24, Bangladeshi man
  living in South Korea; former trainee of the classified **Bloodpath**
  project; exceptionally capable.
- Game 1 genre mix: Korean-drama-style relationships/tension/hierarchy/
  reveals + tactical FPS combat + Russian and Italian mafia networks +
  South Korean military involvement + hidden history around Zero and
  Bloodpath.
- Working subtitle **DIE OR LIE**: proposed, explicitly NOT finalized.
- Game 2 **CROWN AND THE NULL** (provisional): different protagonist;
  conspiracy/political expansion.
- Game 3 **RAINFALL** (provisional): Zero dies during the story; the
  player continues as another character; Zero returns in a stylish,
  frightening synthezoid demon/ghost form.
- Game 4 **PROJECT-ASHBORN: END OF THE WORLD** (established): remaining
  demons obtain something with capacity to destroy humanity and restore
  Hell; the myth that humanity was born from the ashes of the demon
  realm.
- Spoiler rules: no demon confirmation before Game 3; Games 1–2 keep
  every strangeness mundane-explainable; Bloodpath/Alpha-Z/synthezoid
  truths sealed until their windows; no PROJECT-ASHBORN truth before
  Game 4; the five knowledge layers maintained; author-only material
  separated from player-facing scripts.
- Character rules: Ahsan inspired by the Agent-Kim *mode* only;
  no copying of dialogue/scenes/bio/storylines; Ahsan has no family;
  no tragic family backstory; thoughtful cultural writing.

**Status:** ESTABLISHED CANON (creator directive).
**Links:** everything; `franchise/CANON_RULES.md`,
`franchise/SPOILER_POLICY.md`, `franchise/TIMELINE.md`.

## D-002 · 2026-10-29 · Workspace location (operational decision)

The task originally specified `C:\Users\user\akik\programing\project-ashborn\`,
but a folder `project-ahborn` already existed with prior work
(the legacy README), and the creator chose to build there. The folder
name also deliberately redacts the true designation (the "s" omitted),
consistent with the spoiler policy.

**Decision:** build in `C:\Users\user\akik\programing\project-ahborn\`;
`project-ashborn` is not created.

**Status:** ESTABLISHED (creator choice, via question round).
**Links:** `README.md` (preserved + appended), `PROJECT_STATUS.md`.

## D-003 · 2026-10-29 · Legacy README facts promoted to ESTABLISHED CANON

The creator reviewed the pre-existing README and chose full promotion:

1. Ahsan's full name: **Ahsan K. Sunno** (callsign Zero).
2. Developer/studio: **FRAZIYM SOFT**.
3. Ahsan was **taken by the Korean government** from a classified
   facility called **Project-BloodPath**.
4. With him in the team, missions were completed **cleanly, with no
   casualties**.

**Conflict flags raised by the promotion:**
- The README describes him with government-use "elite soldier"
  language; Game 1's premise says *former trainee* whose surface story
  is his ordinary life. Both stand; the reconciliation of his exit
  terms is U-002/U-005.
- Item 4 ("no casualties") sits in active tension with the writing
  standard that Zero must not be flawless/cannot-always-right — logged
  separately as U-006 with option space preserved. **Both facts are
  canon until reconciled by decision.**
- Spelling anomalies in the legacy text ("clasified", "casualities")
  are preserved verbatim in the README; corrected spellings are used
  in downstream docs.

**Status:** ESTABLISHED (creator choice, via question round).
**Links:** `characters/AHSAN_ZERO.md`, `franchise/TIMELINE.md` (P-01..P-05),
`factions/BLOODPATH.md`, `lore/AUTHOR_ONLY/BLOODPATH.md`.

## D-004 · 2026-10-29 · Secret-material handling policy

- `lore/AUTHOR_ONLY/` is excluded from any future Git repository via
  `.gitignore` (dormant until `git init`, which was deliberately not
  run — not requested, and not required for file creation).
- `.gitignore` does **not** encrypt or otherwise secure any file; it
  only keeps files out of version control. The same comment lives in
  the `.gitignore` file itself and in `franchise/SPOILER_POLICY.md` §8.
- No remote of any kind has been configured or pushed to.

**Status:** ESTABLISHED (agent-implemented safeguard, disclosed).
**Links:** `.gitignore`, `franchise/SPOILER_POLICY.md` §8,
`PROJECT_STATUS.md` (environment notes).

## D-005 · 2026-10-29 · Spoiler-safe clue conventions

- Every Games 1–2 clue carries a mandatory, workable **mundane
  interpretation** registered in `games/game-1/CLUE_REGISTER.md`.
- The **deepening quota**: as of this date, zero clues carry a scripted
  hidden meaning; hidden linkage stays open pending Game 3's plan. A
  clued strangeness may be *weird*, never *unexplainable*.
- All clue rows are PROVISIONAL until they appear in an approved
  chapter record.

**Status:** ESTABLISHED (design doctrine; creator directive applied).
**Links:** `games/game-1/CLUE_REGISTER.md`, `franchise/SPOILER_POLICY.md` §5.

## D-006 · 2026-10-29 · Status-label system

Four labels govern all workspace claims: **ESTABLISHED CANON**,
**PROVISIONAL IDEA**, **AGENT SUGGESTION**, **UNRESOLVED QUESTION**, per
`franchise/CANON_RULES.md` §1. Never silently promoted; conflict rule:
preserve both, flag, do not guess.

**Status:** ESTABLISHED (operational system).
**Links:** every file in the workspace.

## D-007 · 2026-10-29 · Unresolved-question ID registry fixed

The canonical ID table for open questions is fixed as recorded in
`decisions/UNRESOLVED_DECISIONS.md` (U-001..U-034, with gaps noted
there). Cross-references in other files were aligned to this table on
this date; any file that disagrees with the table is in error and the
table wins.

**Status:** ESTABLISHED (operational system).
**Links:** `decisions/UNRESOLVED_DECISIONS.md`, game folder
OPEN_QUESTIONS files.

## D-008 · 2026-10-29 · Author-only lore additions (creator directive)

The creator's pre-production brief supplies deep-truth facts. All are
**AUTHOR-ONLY CANON** — never player-facing in Game 1, never usable as
explicit explanations, dialogue revelations, mission objectives, or
confirmed supernatural evidence in Game 1 (creator's own instruction).

As given:

1. **Bloodpath was created by the Hellbings.**
2. **Alpha-Z was the first "alpha-z" of the project.**
3. **The organization calls Alpha-Z a rogue, but his understanding of
   the consequences of his existence and his creation as a synthezoid
   demon is more complicated.**
4. **Alpha-Z destroyed every demon existence from the world.** The
   exact scope remains unresolved until the creator clarifies it
   (tracked as U-038).
5. **Only a handful of insiders remain in the organization.**
6. **Similar synthezoids, including Zero, were taken by different
   governments.** This establishes Zero's synthezoid nature at the
   author-only layer (see `MASTER_TRUTH.md` T-14). Game 1 scripts
   treat Ahsan as an ordinary man for all player purposes.

Consequences recorded in the same decision:

- The former master question U-016 ("does Bloodpath/Alpha-Z connect to
  the demon truth at all?") is **ANSWERED: YES** — closed by this
  entry. Residual questions spun out as U-037, U-038, U-039, U-040.
- U-017 (Alpha-Z) is now **PARTIALLY RESOLVED**: identity, execution
  ('rogue' label vs. complicated self-understanding), and the demon
  destruction are established; scope and organizational detail remain
  open.
- Terminology caveat: the creator's text uses both "Alpha-Z" (the
  individual) and "alpha-z" (the class, in quotes) — the capitalization/
  class relationship is recorded verbatim and waits on clarification
  (U-039).
- The apparent tension between fact 4 ("destroyed every demon
  existence") and Game 4's "remaining demons" is flagged, not resolved
  (U-038), exactly as the creator instructed.

**Status:** ESTABLISHED (author-only canon; creator directive).
**Links:** `lore/AUTHOR_ONLY/MASTER_TRUTH.md`, `BLOODPATH.md`,
`ALPHA_Z.md`, `SYNTHEZOIDS.md`, `DEMON_REALM.md`,
`decisions/UNRESOLVED_DECISIONS.md`.

## D-009 · 2026-10-29 · Pre-production-only directive for Game 1's opening

The creator commissioned a documentation-first pre-production package:
the opening sequence and the first playable episode of Game 1, at
vertical-slice scope. Standing constraints from the directive:

- **No Godot implementation** — no coding, no asset downloads, no map
  imports, no level generation, no irreversible changes.
- Design references are Modern Warfare III (2023) and Modern Warfare 4
  (2026) **as principles, not templates**; nothing from those products
  (missions, dialogue, characters, storylines, locations, assets) may
  be copied.
- Leading-case design is **PROPOSAL-only**: unresolved decisions
  (notably U-004) stay with the creator, supplied as labeled options
  with a recommendation, never as canon.

**Status:** ESTABLISHED (creator directive).
**Links:** `games/game-1/OPENING_SEQUENCE.md`, `EPISODE_01.md`,
`SCENE_REGISTER.md`, `DIALOGUE_DRAFT.md`, `MISSION_DESIGN.md`,
`games/game-1/CLUE_REGISTER.md`, `games/game-1/OPEN_QUESTIONS.md`,
`research/REFERENCES.md`.

## D-010 — 2026-10-29 — Game 1 subtitle: THE CONTRADICTION

The creator's international-level mandate names Game 1
**"PROJECT-███: THE CONTRADICTION"**. Treated the same way as Game 4's
"PROJECT-ASHBORN: END OF THE WORLD": a title named by the creator is a
title the workspace records as established. Working title DIE OR LIE is
superseded and may appear only tagged as the superseded internal
convenience (archived note in `archive/WORKING_TITLES_G1.md`).

- The player-facing full title pattern becomes PROJECT-███: THE
  CONTRADICTION; unchanged rule: the subtitle carries no supernatural
  promise and reveals nothing about demons, Bloodpath, Alpha-Z, or
  the true designation.
- **U-015 is CLOSED** (2026-10-29, by this decision). It is reversible
  only by a new creator decision; a later rename gets recorded here
  and archived the same way.
- Propagation recorded: `franchise/TITLE_REGISTER.md`,
  `franchise/TIMELINE.md`, `franchise/FRANCHISE_OVERVIEW.md`,
  `games/game-1/GAME_OVERVIEW.md`, `games/game-1/OPEN_QUESTIONS.md`
  (U-015 entry), `games/game-1/OPENING_SEQUENCE.md` (O-C00 title-card
  note), `games/game-1/SCENE_REGISTER.md` (O-C00 row),
  `games/game-1/CHAPTER_LIST.md` chapter-name rule.

**Status:** ESTABLISHED (creator directive).
**Links:** `franchise/TITLE_REGISTER.md`, `franchise/TIMELINE.md`,
`games/game-1/GAME_OVERVIEW.md`, `archive/WORKING_TITLES_G1.md`,
`decisions/UNRESOLVED_DECISIONS.md` (U-015).

## D-011 — 2026-10-29 — Franchise span established: four games, more than ten years

The creator's mandate lists among the established facts: **"The series
spans four games and more than ten years."** Recorded as canon at that
level of specificity — a *span*, not a dated chronology:

- Relative-order framework in `franchise/TIMELINE.md` is unchanged;
  nothing in-fiction gets a calendar year (U-013 still governs year
  texture).
- The span does not resolve: the years between games (U-019 and the
  related gap questions), Zero's age across the games, or any
  character's timeline anchors. Only the total-shape fact ("four
  games, more than ten years") is established.
- `franchise/TIMELINE.md` carries the corresponding note.

**Status:** ESTABLISHED (creator directive; span-level only).
**Links:** `franchise/TIMELINE.md`, `games/game-1/OPEN_QUESTIONS.md`
(U-013), `decisions/UNRESOLVED_DECISIONS.md` (U-019).

## D-012 — 2026-10-29 — International-level writers'-room mandate operationalized

The creator commissioned a full-pass story evaluation and development
cycle for Game 1 under the writers'-room mandate (assemble
multidisciplinary craft; make the story human; K-drama emotional
craft; MW-level campaign principle (D-009 rules hold); real places
researched and cited before location-dependent writing; canon
protection; natural dialogue; audit standard of ten criteria). This
decision records the operational result:

- **Delivered as new additive documents** (existing documents were
  read, not edited):
  - A — `games/game-1/REVIEW_WRITERS_ROOM.md` (assessment citing
    actual files/sections).
  - B — `research/RESEARCH_PLAN_G1.md` +
    `research/LOCATION_REFERENCES_G1.md` (plan + verified source
    ledger with URLs/access dates; TO-VERIFY gates T-1..T-8).
  - C — `games/game-1/PROPOSAL_IMPROVEMENTS_G1.md` (P-1..P-7).
  - D — `games/game-1/SCENE_SAMPLE_E1-S05.md` (sample rewrite of the
    E1-S05 aftermath; ten-criterion audit; separate-pass record).
  - E — `games/game-1/REVISION_ROADMAP.md` (P0..P3 with gates).
- **Standing discipline reaffirmed:** research before inventing;
  VERIFIED/ASSUMPTION/INVENTED kept separate; no canon past D-010/D-011
  was created; no open question closed except U-015 (by D-010,
  explicitly); nothing rewritten silently; sensitivity rules for
  Korean security/policing topics observed.

**Status:** ESTABLISHED (creator directive; execution record).
**Links:** all five deliverable files above,
`research/REFERENCES.md`, `franchise/SPOILER_POLICY.md`.

## D-013 — 2026-10-29 — Episode 01 natural pacing + failure-state design

The creator directed a revision of Episode 01's pacing and failure
design. Binding rules, now written into the episode files:

- **No fixed story duration.** The episode is player-paced end to
  end; no completion time is targeted, required, or implied; lingering
  to inspect, listen, or reconsider is never punished; anti-padding
  holds (inspection yields finite authored texture, never filler).
- **No mission time limit.** No countdown, no hidden timer, no
  elapsed-real-time or time-spent failure trigger anywhere in the
  episode. Urgency comes from environmental danger, character
  behavior, dialogue, changing circumstances, and the player's own
  decisions — the response and the fire advance by the player's
  movement milestones (audible, readable geography), not a wall clock.
- **Meaningful, fair, readable failure states (proposed in**
  `games/game-1/MISSION_DESIGN.md`**):** a three-tier ladder —
  recoverable exposures; setbacks (crew PANIC, forced exits, evidence
  worsened); and three named immediate lethal states (flashover
  pocket, stack-shift crush, dead-air smoke pocket *(hazard geometry
  revised by the 2026-10-29 refinement + the approval below: the
  flashover module; the dead-air pocket re-homed to the sunken
  trench)*), each optional to
  enter, each telegraphing at least twice (one visible, one audible)
  before it can kill, none originating off-screen. Player death is a
  retry mechanic (checkpoint at the lane entrance; hazard state
  resets; *superseded 2026-10-29 by the approval below — single
  restart point at E1-S01*) — **never a story event**: the episode's canonical outcome
  always ends at E1-S05 with the missing man found. Zero dying to a
  gunshot is excluded at design level (no-shot design preserved).
- **The missing man never dies by player action.** With timers gone,
  "too slow" no longer exists; responders find him only via the
  player's own exit/choice, and the ending stays at S05, colder.
- **Authorized continuity fixes (done in this pass):** EPISODE_01's
  premise now reads "a night man of the yard's own watch — the
  [GUARD] whose keyfob chirped twice at the gate that morning" (the
  long-standing "from Zero's own crew" wording is retired); and
  O-C01 gained the explicit keyfob chirp plant — the passively taught
  two-note motif E1-S02 depends on.
- **Not decided here:** U-006 stays open (retries are mechanics, not
  the no-casualties record); the death circuitry touches no open
  question; all scene content remains PROPOSAL pending creator
  approval and the leading-case decision (U-004).

### Approval — 2026-10-29 — direction approved with conditions

The creator's D-013 review approved the natural-pacing and
failure-design direction. Only the following decisions are approved
(binding):

1. **No mission timer or elapsed-time failure** (restates the
   standing rule; unchanged).
2. **Restart rule:** Episode 01 has exactly one restart point —
   **E1-S01, the mission start**. The draft's lane-entrance /
   mid-mission checkpoint wording is superseded and removed.
3. **Death handling:** on Zero's death the client offers **Restart
   Mission** and **Return to Main Menu** — nothing else.
4. **Once-viewed skip:** the E1-S01 opening cinematic may be skipped
   after it has been viewed once, while the mission-start restart
   state is preserved (a once-seen `[SKIP]`, no other skip).
5. **Exposure feedback:** audio-first with environmental support.
   The optional breath vignette stays PROVISIONAL until usability
   and accessibility testing.
6. **Guard characterization retained:** the route card, the register
   book, and the keyfob-as-radio characterization.
7. **Roster note NOT adopted:** the optional
   overtime/colleague-covering backstory is held — it was removed
   from `games/game-1/MISSION_DESIGN.md`'s proposal content and
   stays out until the creator revisits it.

Conditions of approval (all binding):

- **Provisional hazards:** all lethal-hazard *behavior* stays
  provisional until the relevant physical mechanisms and warning
  signs have been independently verified (T-4-class verification
  gate; the two provisional mechanism groundings already fetched are
  ledger §10, VERIFIED-quoted only).
- **Coughing is never the sole warning of lethal exposure** — written
  into the exposure-feedback rules as a design guardrail.
- **Stop-and-think safety:** the player must be able to stop and
  think safely outside a hazard zone (now an approval condition on
  top of the fairness rules).
- **Canon preserved:** the established Game 1 story and Zero's
  canonical Game 3 death; no supernatural revelations, no new major
  backstory, no unrelated canon decisions.
- **Still open (confirmed):** U-004, U-005, U-007, U-041, P0-4,
  P0-1/T-7 (the Korean-language review gate), and the T-1..T-8
  research gates generally.

**Status:** ESTABLISHED — **direction APPROVED with conditions**
(creator approval, 2026-10-29).
**Links:** `games/game-1/EPISODE_01.md`, `games/game-1/MISSION_DESIGN.md`,
`games/game-1/OPENING_SEQUENCE.md`, `games/game-1/SCENE_REGISTER.md`,
`games/game-1/REVISION_ROADMAP.md`, `decisions/UNRESOLVED_DECISIONS.md`
(U-006 note), `research/LOCATION_REFERENCES_G1.md` (§10, hazard
grounding).
