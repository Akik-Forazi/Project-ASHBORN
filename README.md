# PROJECT-ASHBORN

Project **ASHBORN** Is the AAA story based military tactical FPS game Developed by FRAZIYM SOFT. The premise is set in South Korea. Where Ahsan K. Sunno, callsign *ZERO* as taken by the gov of Korea from a clasified facility called Project-BloodPath. Korean Gov used him as a very high capable elite soilder. With him in team every mission was done cleanly with no casualities. 

## Workspace guide — added 2026-10-29

*(The text above is the original project README, preserved verbatim. Its
facts were reviewed on 2026-10-29 and promoted to ESTABLISHED CANON — see
`decisions/DECISION_LOG.md`, entry D-003, including the noted spelling
quirk of "clasified" and "casualities", kept untouched here on purpose.)*

### What this repository is

The story development workspace for a four-game franchise published under
the public designation **PROJECT-███**, developed by FRAZIYM SOFT. The true
designation is withheld from players until Game 4 and appears in this
workspace only in author-side files.

### Read order for a new session

1. `decisions/UNRESOLVED_DECISIONS.md` — what is still open.
2. `games/game-1/OPEN_QUESTIONS.md` — the same registry, scoped to Game 1.
3. `franchise/CANON_RULES.md` — the labeling system (ESTABLISHED CANON /
   PROVISIONAL IDEA / AGENT SUGGESTION / UNRESOLVED QUESTION).
4. `franchise/SPOILER_POLICY.md` — what players may never see early.
5. `lore/AUTHOR_ONLY/` — flagged as major spoilers; avoid opening if you
   intend to experience the games unspoiled.

### Spoiler discipline

- `lore/AUTHOR_ONLY/` is excluded from any future Git repository via
  `.gitignore`. **This does not encrypt it** — anyone at this computer can
  read it. It only keeps the files out of version control.
- Player-facing Game 1 material must always call the project **PROJECT-███**,
  never the true designation.

### Engine side (game-1) — added 2026-12-01

The `game-1/` folder is the Godot engine project for Game 1. Its headline
asset is the **Oido real-ground map** — real OSM geometry, real SRTM
elevation, and the real Esri World Imagery satellite photo as the ground,
with verified previews in `game-1/assets/previews/oido_realistic_map_views/`.
See `game-1/README.md`, `game-1/tools/MAP_PIPELINE.md` and `CHANGELOG.md`
(v0.4.0) for the build history.
