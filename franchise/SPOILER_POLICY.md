# SPOILER_POLICY — PROJECT-███

**Classification: AUTHOR-SIDE.** The policy that keeps the franchise's
central secret working. Breakage here is unrecoverable — a player cannot
unsee the reveal.

---

## 1. The one rule above all

**The player must not learn that demons exist until Game 3 (RAINFALL,
provisional title).** Through Games 1 and 2:

- No explicit confirmation of demons, Hell, supernatural beings, or the
  true metaphysical history — in dialogue, in documents the player finds,
  in threat design, in marketing, in UI copy, nowhere.
- The seal covers the words as well as the things: avoid naming the sealed
  entities at all, rather than naming them and claiming "it's ambiguous".
- Ambiguity must be built from mundane material, not from quasi-exotic
  hints that merely await a label swap.

## 2. The interpretive menu Games 1–2 may use

Every strange incident stays plausibly explainable as:

1. Classified technology
2. Human experimentation
3. Misinformation (deliberate)
4. Corruption
5. Trauma (a character's perception)
6. Unreliable records (paperwork that lies)

A beat exploits the menu when the player can walk away with at least one of
these six readings complete and entire.

## 3. Sealed natures (do not expose prematurely)

| Element | Player-facing truth in G1 | In G2 | In G3 | In G4 |
| --- | --- | --- | --- | --- |
| Existence of demons / Hell | Sealed | Sealed | Confirmed (the reveal game) | Full-scale |
| Bloodpath's true nature | Sealed | Sealed (name-surface cadence UNRESOLVED) | Partial surfacing owed; degree UNRESOLVED | Owed honestly |
| Alpha-Z | Sealed entirely | Sealed entirely | UNRESOLVED | Owed honestly |
| Synthezoids | Sealed | Sealed | The word may or may not be spoken on-screen (UNRESOLVED); the form itself is confirmed | Canon |
| True designation (PROJECT-ASHBORN) | Sealed | Sealed | Sealed | Revealed (via the title itself) |
| Myth: humanity born from the ashes of the demon realm | Sealed | Sealed | Sealed (folkloric rumor at most, always with a mundane frame) | Confirmed |

## 4. The five knowledge layers (from CANON_RULES §3)

1. Author-only truth
2. What individual characters know
3. What the player has observed
4. What the player can reasonably infer
5. What remains unconfirmed

Policy requirements:

- Layer 1 must never share a sentence with layer 3 in any shipped artifact
  including subtitles, surface UI, achievements, trophies, icons, and the
  loading-screen quotes.
- Layer 4 may only drift toward layer 1 as far as a script scene
  deliberately pushes it. Playtesters should be interviewed against layer
  5 to catch drift: did they find something the writers think is only in
  layer 4? What did they conclude beyond it?
- Scene-keyed knowledge tables (who knows what) are kept for major
  characters in `characters/` dossiers — a scene that turns on knowledge
  must be checkable.

## 5. The clue discipline

- Every clue designed into Games 1–2 is registered in
  `games/game-1/CLUE_REGISTER.md` (and Game 2's equivalent when it exists)
  with a mandatory **workable mundane interpretation** (see §2 menu). A
  clue with no mundane reading is a policy break and must be reworked or
  cut.
- Clues are allowed to be *weird*, not *unexplainable*. Weird keeps
  a mundane door open; unexplainable forecloses it.
- Recurrence discipline: a clue's second appearance escalates the pressure
  without adding confirming evidence. Keep the anticlimax honest: some
  strangeness must resolve mundanely, or the mundane readings stop holding
  weight.

## 6. Pre-release breach checklist

Before **any** Game 1 or Game 2 manuscript, press build, trailer, demo, or
store copy ships, check:

- [ ] Does any line state or let stand an explicit supernatural fact?
- [ ] Does the true designation appear anywhere? Search for
      "ASHBORN" and "ash-born" in all shipped strings and filenames.
- [ ] Does any on-screen, spoken, or written piece confirm Bloodpath's,
      Alpha-Z's, or the synthezoids' true nature?
- [ ] Does the interpretive menu still work for every remaining clue?
- [ ] Did marketing copy quietly import author-side metaphysics?

A "yes" anywhere is a breach; it gets fixed before release, not patched by
explanation.

## 7. If a breach ever happens publicly

- Do not explain it away in public communications (never confirm).
- The response pattern: the mundane reading is restated; the accidental
  string is acknowledged as an in-fiction artifact according to the
  interpretive menu (misinformation, propaganda art, unreliable record).
- Internally, log it in the decision log with a mitigation for future
  gatekeeping.

## 8. Enforcement inside the workspace

- Files carrying sealed truths have classification banners at the top.
- `lore/AUTHOR_ONLY/` is excluded from any future Git repository (see
  `.gitignore`); a comment there explains that exclusion ≠ encryption.
- The reveal calendar in §3 is checked whenever a Game 1 or Game 2 scene
  puts a "sealed" element on screen in any form.
