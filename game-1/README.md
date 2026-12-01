# game-1 — Godot engine project (registration note)

**Added 2026-10-29 by the writing agent (note only).**

This folder is the **creator-created Godot 4.7 project** ("game-1"):
`project.godot` (Forward+ renderer, Jolt Physics, D3D12 driver), the
default `icon.svg`, engine config files, and the `.godot/` editor
cache from the first open. The writing agent did not create, modify,
or move any of it.

What this folder is — and is not — per the workspace decisions:

- It is the **engine-side placeholder** for Game 1's eventual
  implementation, kept at the workspace root beside the documentation.
- The **narrative/design documentation** for Game 1 lives in
  `games\game-1\` (do not move game docs into here; do not treat this
  folder as docs).
- Per decision **D-009**, the writing agent remains documentation-only:
  no scenes, scripts, or assets are authored or required by the agent
  at this stage. Engine-side prototyping awaits the narrative plan's
  approval and the creator's own build decisions.
- The project's own `.gitignore` already excludes `.godot/` caches, so
  a future `git init` at the workspace root stays clean.

Open watch-item (creator decision, not to be done silently):
whether the canonical engine tree should stay `game-1\`, move under
`games\game-1-engine\`, or rename — see `PROJECT_STATUS.md`
environment notes.
