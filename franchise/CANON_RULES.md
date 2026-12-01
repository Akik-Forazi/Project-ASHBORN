# CANON_RULES — PROJECT-███

**Classification: AUTHOR-SIDE.** The rules of evidence for this workspace.
Every file in this project is expected to obey them.

---

## 1. The status labels

Every non-trivial claim in the workspace is carried by one of four labels:

| Label | Meaning | Who proposes | Approving voice |
| --- | --- | --- | --- |
| **ESTABLISHED CANON** | Fixed. Downstream writing must obey it. A change to it requires a logged reversal decision. | Creator, or the creator's explicit approval of a proposal | Creator only |
| **PROVISIONAL IDEA** | Named in plans but not approved (e.g., CROWN AND THE NULL, RAINFALL). Usable as scaffolding; write nothing downstream that depends on its exact survival. | Creator (as idea) or agent (marked) | Creator, at final-approval time |
| **AGENT SUGGESTION** | A concrete option surfaced by the narrative agent, clearly marked, never adopted until approved. | Agent | Creator |
| **UNRESOLVED QUESTION** | A gap that materially blocks or shapes writing. Recorded in the relevant OPEN_QUESTIONS and in `decisions/UNRESOLVED_DECISIONS.md` with why it matters. | Anyone | Creator, eventually |

Rules of use:

- **Never silently turn an idea into canon.** If a file's working outline
  quietly starts treating an AGENT SUGGESTION as truth, that is a bug.
- Labels attach at *sentence scale* when possible ("PROVISIONAL IDEA: the
  title CROWN AND THE NULL"), not at file scale.
- ESTABLISHED CANON items carry a source reference: the decision log entry
  that anchors them.

## 2. Conflict handling

If two facts in the workspace conflict:

1. Both are preserved, each with its source and label.
2. The conflict is flagged in `decisions/DECISION_LOG.md` with an open entry.
3. No guessing. The conflict resolves only by a decision.

Current example (carried since 2026-10-29): legacy canon says Ahsan's
missions complete "cleanly, with no casualties"; the writing standards say
Zero must not be flawless and must not always be right. Both stand until a
decision shows how they reconcile (see UNRESOLVED_DECISIONS U-006).

## 3. Knowledge tiers

For every story element, exactly five layers are distinguishable, and
writing must say which layer a given beat operates in:

1. **Author-only truth** — what is true.
2. **What individual characters know** — differing per character, per scene.
3. **What the player has observed** — shown, played, heard in-game.
4. **What the player can reasonably infer** — implied by valid evidence.
5. **What remains unconfirmed** — intentionally left open.

Anti-patterns: collapsing 1 into 3 (spoiling), collapsing 4 into 3
(overexplaining), letting 4 drift toward 1 by implication stronger than
planned (uncontrollable spoilage). The CLUE_REGISTER files exist to steer
this.

## 4. Redaction and designation convention

- Player-facing script referencing the franchise uses the literal string
  **PROJECT-███** — including the block characters. Never the true name.
- The true designation (PROJECT-ASHBORN) appears in this workspace only in
  author-side files, and in Game 4's title and reveal material.
- Folder names, UI strings, filenames, and everything that could reach
  players or marketing follow this rule. (`project-ahborn` on disk exists
  as a deliberate redaction choice: the "s" is left out.)

## 5. The supernatural seal (Games 1–2)

Through Games 1 and 2 there is **no player-facing confirmation of demons,
Hell, any supernatural being, or the true metaphysical history.** Strange
material must remain plausibly explainable through: classified technology,
human experimentation, misinformation, corruption, trauma, or unreliable
records. The true nature of Bloodpath, Alpha-Z, and synthezoids stays
concealed per the reveal calendar in `franchise/SPOILER_POLICY.md`.
Operational checklist lives there.

## 6. Character rules

- Ahsan "Zero" is an original character. Do not copy dialogue, scenes,
  biography, or specific storylines from Agent Kim or the Manager Kim
  property; the sanctioned influence is the *mode of presence* only (calm,
  understated, quietly dangerous).
- Agent Kim exists in this universe; whether he and Ahsan know each other
  is unresolved. Never write scenes that assume prior acquaintance.
- Ahsan has no family in this story. No tragic family backstory may be
  invented to motivate him.
- Ahsan's Bangladeshi identity and South Korean life are written with
  specificity and care, not as generic "foreigner in Korea" shorthand.
- Not every character is impressed by Zero. He is not invincible and not
  always right, within the constraints of his canon record.

## 7. File roles

| Class | Label | Contains |
| --- | --- | --- |
| AUTHOR-SIDE / spoilers | `lore/AUTHOR_ONLY/*` | Deep truth, unavailable to players in Games 1–2 |
| Author-side, careful | franchise/, characters/, factions/, games/, decisions/, research/ | Working material; each file states what leaks are acceptable |
| Player-facing | script text in `games/*/SCRIPT.md` | The only class that ships. Obey §4 and §5 strictly |

## 8. Change protocol

1. Propose → record in the relevant OPEN_QUESTIONS or directly as a
   suggestion.
2. Approve → write the decision into `decisions/DECISION_LOG.md` (new entry).
3. Propagate → update the affected files (this franchise file map tells
   which: TIMELINE, TITLE_REGISTER, lore knowledge files, character dossiers,
   faction files, game overviews).
4. Note it in `CHANGELOG.md`.
5. Only then, if applicable, write new scenes.
