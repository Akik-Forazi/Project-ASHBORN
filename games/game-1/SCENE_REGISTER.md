# SCENE_REGISTER — Game 1 opening + Episode 01

**Status: PROPOSAL (pre-production register, v0.2, 2026-10-29 — D-013
span relabel + keyfob asset).**
Candidate scene list for the opening package (`OPENING_SEQUENCE.md`,
`EPISODE_01.md`). IDs are stable; titles are provisional; durations are
production estimates pending vertical-slice timing, not promises.
Depends on: U-004 (leading case A used for E1 rows), U-035 (all proper
nouns placeholder), U-036 (cast roles placeholder).

Cross-references: `OPENING_SEQUENCE.md`, `EPISODE_01.md`,
`DIALOGUE_DRAFT.md`, `MISSION_DESIGN.md`, `franchise/CHAPTER_LIST`
mapping below.

---

## The register

| ID | Title (provisional) | Class | Depends on | Location / time | Characters present | Span (scope estimate only — non-binding) | Core new assets | Unresolved questions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O-C00 | ORDINARY LIGHT | Cinematic | — | [TERMINAL DISTRICT], pre-dawn bus, gate | Ahsan; background passengers; distant [GUARD] silhouette | ~75 s | Bus interior; gate backlot; radio-program audio; title pipeline | Radio script approval; subtitle pipeline (bilingual); U-013 era; subtitle fixed by D-010 (THE CONTRADICTION) |
| O-C01 | MORNING SHIFT | Playable | O-C00 | Terminal interior, canteen, yard | Ahsan; [GUARD]; [FOREMAN]; 3–4 background workers | ~4 min | Yard interior set; 2 NPC models; interact verb set; diegetic stamps; keyfob chirp audio (two-note passive plant); guard route-card + register-book props (D-013 approved plants) | U-035 names; U-036 cast; prop-physics prototype flag (barrel slip); consequence-flag persistence |
| O-C02 | STILL WATER | Bridge | O-C01 | Gate / yard edge, evening | Ahsan alone | ~75 s | Evening relight of yard set; manifest-corner prop; distance siren audio | U-004 option choice changes only this scene's exit beat |
| E1-S01 | ALARM | Cinematic | O-C02 | Yard view of bonded-warehouse row, night | Ahsan; distant figures | ~45 s | Bond-row backlot LOD; alarm/PA cascade audio | U-004 (whole episode premise); fire visual fallback (bloom-only) |
| E1-S02 | SMOKE LESSON | Playable | E1-S01 | Bonded-row perimeter lanes | Ahsan; distant voices | ~6–8 min | Smoke-laced variant dressing; audio occlusion; keyfob beep motif | Audio-occlusion prototype; smoke-volumetric fallback; route count final pass |
| E1-S03 | THE BOND ROW | Playable (branch core) | E1-S02 | Narrow lane behind burning containers | Ahsan; [CREW LEAD]; 2 crew; [GUARD] (heard) | ~8–10 min | Crew character models; restraint melee set; pistol prop; awareness meter UI | U-036 cast; escalation rules (prototype); enemy-AI hearing model |
| E1-S04 | PAPER AND WATER | Cinematic | E1-S03 | Shallows service trench / container face | Ahsan; [GUARD] (met) | ~60 s | Manifest prop with half-burned page; document-overlay UI | Document-legibility pipeline; U-014/U-035 paper text discipline review |
| E1-S05 | TIDE'S EDGE | Dialogue theater | E1-S04 | Shallows under response lights | Ahsan; [GUARD]; [FOREMAN] | ~3 min | Response-lights relight; dialogue anim set for 3 characters | U-036 cast; facial-anim quality target; subtitle stability |
| E1-S06 | CITY PULSE | Transition | E1-S05 | Wide city night; session end | — | ~30 s | City-pulse bg loop (reuse/flat); end-of-episode card layout | U-041 (Episode 02 direction); no next-episode content may appear |

## Dependency notes

- The chain is fully linear on its face, but E1-S03 is where branches
  live (fast rescue / shadow / confront / hand-off); E1-S04/S05 flex
  their content to the flags raised there. All branches reconverge at
  E1-S05.
- O-C00 and O-C01 are option-agnostic: they survive any U-004 choice.
- **Pacing note (D-013):** the Span column above sizes asset scope
  only. Cinematic rows are authored film lengths; playable rows run as
  long as the player's attention does. Nothing in the package
  implements a countdown or an elapsed-time failure; the episode's
  danger ladder (`MISSION_DESIGN.md`) is event- and choice-driven, and
  the episode must still be completable at any pace the player likes.
- The episode must remain completable with zero stealth use and zero
  combat events (the Confront path is optional, not required).

## Chapter-list mapping

EP01 is proposed to occupy chapter slot **C-01** once the creator
accepts an option under U-004; `CHAPTER_LIST.md` stays placeholder
until then. Scene IDs (O-*, E1-*) are scene-scoped and do not collide
with chapter IDs (C-0n).

## PROTOTYPE-FLAG systems referenced above

1. Prop physics + safety triggers (O-C01 barrel slip; has a scripted
   fallback documented in `MISSION_DESIGN.md`).
2. Consequence-flag persistence in saves (guard mood, evidence held).
3. Distance/occlusion audio (O-C02 sirens; E1-S02/S03 core).
4. Smoke volumetrics (fallback: fog volumes + sprite sheets).
5. Enemy awareness meter + hearing model (E1-S03).
6. Restraint-mechanic animation set (E1-S03; melee only, no firearms
   for Zero).
7. Document-overlay UI legibility (E1-S04).
8. Bilingual subtitle pipeline (gates O-C00 signage/audio and all
   dialogue; per `research/SOUTH_KOREA.md` language-mix leads).

None of the above is being prototyped now (docs-only directive D-009);
rows are for scoping the eventual vertical slice honestly.
