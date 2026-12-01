# BLENDER_SETUP — Blender 5.2.3 LTS + official Blender Lab MCP

**Status: installed, configured, tested. 2026-10-30. Prepared for PROJECT-███ / game-1 asset work.**

## 1. Installation

| Item | Value |
| --- | --- |
| Permanent install | `C:\Programs\Blender Foundation\Blender 5.2.3 LTS` (915 MB) |
| Original download (backup) | `C:\Users\user\Downloads\blender-5.2.3-windows-x64` (preserved, untouched) |
| Project wrapper | `game-1\tools\blender.ps1` (prefers permanent path, falls back to download) |
| Version | **Blender 5.2.3 LTS**, hash `e13b728c6880`, built 2026-10-22 |
| Bundled Python | 3.13.13 at `5.2\python\bin\python.exe` inside the install |

Verified runnable: `--version`, background mode (`-b`), `.blend` save/reopen,
and glTF 2.0 `.glb` export (Draco + MeshOptimizer bridges active) — all via
`game-1\tools\blender_smoke_test.py` (7/7 checks PASS).

## 2. MCP integration (official Blender Lab implementation)

Source verified before install: <https://projects.blender.org/lab/blender_mcp>
(docs: <https://www.blender.org/lab/mcp-server/>; author: Blender Lab / Dalai
Felinto; license GPL-3.0-or-later). **Blender has no built-in MCP** — verified
on this build (no CLI flag, no bundled module, no operators). Two components
were installed from the official v1.0.3 release:

1. **Blender add-on** `mcp` (`bl_ext.user_default.mcp`), installed headless via
   `blender --command extension install-file -r user_default`, enabled and
   saved in user preferences. It runs the bridge: a TCP socket server on
   **127.0.0.1:9876** (localhost only).
2. **MCP server** `blender-mcp` 1.0.3, installed into an isolated venv:
   `game-1\tools\mcp\server-venv` (created with Blender's bundled Python;
   dependencies: `docutils`, `mcp[cli]>=1.2,<2`, `pyyaml` — nothing else).

Transport chain: `MCP client --(stdio)--> blender-mcp --(TCP 9876)--> Blender bridge`.

### Starting the bridge

- Headless (tested): `blender.ps1 -b --online-mode --command blender_mcp --host 127.0.0.1 --port 9876`
- GUI: enable the add-on's autostart preference (Edit > Preferences > Add-ons > MCP),
  or call its start operator; defaults to port 9876.

`--online-mode` is required in background mode: Blender 5.2 refuses to register
extension CLI commands without it (its own error message prescribes the flag).

### Client registration

AutoClaw configures MCP servers through its **Connectors UI** (no editable
MCP config file exists on disk — verified). Ready-to-paste registration:
`game-1\tools\mcp\autoclaw-connector-config.json`
(command = the venv's `python.exe`, args = `["-m", "blmcp"]`, stdio).
Clients supporting MCPB can load `tools\mcp\downloads\blender-1.0.3.mcpb` directly.

### Discovered tools (26)

`execute_blender_code`, `execute_blender_code_for_cli`,
`get_blendfile_summary_datablocks[_for_cli]`, `get_blendfile_summary_missing_files[_for_cli]`,
`get_blendfile_summary_of_linked_libraries[_for_cli]`, `get_blendfile_summary_path_info[_for_cli]`,
`get_blendfile_summary_usage_guess[_for_cli]`, `get_object_detail_summary`,
`get_objects_summary`, `get_python_api_docs`, `search_api_docs`,
`search_manual_docs`, `get_screenshot_of_area_as_image`,
`get_screenshot_of_window_as_image`, `get_screenshot_of_window_as_json`,
`jump_to_tab_by_name`, `jump_to_tab_by_space_type`, `jump_to_view3d_object_by_name`,
`jump_to_view3d_object_data_by_name`, `render_thumbnail_to_path`, `render_viewport_to_path`.

## 3. End-to-end test (2026-10-30, all PASS)

Driven through the real MCP protocol (stdio JSON-RPC: `initialize` →
`tools/list` → `tools/call`) with a scripted client
(`game-1\tools\mcp\mcp_stdio_probe.py`), against the live bridge:

1. Scene query via `get_objects_summary` ✓
2. Cube created via `execute_blender_code`, renamed **`AUTOCLAW_MCP_TEST_CUBE`**,
   dimensions set to exactly **2 × 2 × 2 m** (returned `[2.0, 2.0, 2.0]`) ✓
3. Saved via MCP to a dedicated temp dir (`mcp_test_scene.blend`, 86,584 bytes) ✓
4. Object confirmed via MCP after save ✓
5. **Independent** check (headless reopen, not via MCP): object present,
   dimensions `[2.0, 2.0, 2.0]` ✓
6. Temp test files deleted after verification ✓

Sandbox note: the add-on's weak sandbox blocks destructive operators in
LLM code (it rejected `wm.read_factory_settings` with a suggested
alternative) — the official warning that LLM-generated code runs without
guarantees still applies; use Blender sessions for this project only.

## 4. AutoClaw-side status

- **Not yet verified: AutoClaw invoking the Blender tools.** No MCP client
  configuration surface was found on disk for AutoClaw, and no MCP tools are
  exposed in this agent session (`tool_search`: 0 hits). The registration must
  be added once through the app's Connectors UI using the JSON above; after
  that, future sessions should discover the `blender` tools automatically.

## 5. Environment notes

- Machine as measured: 16 GB RAM total (~6.2 GB free at setup), ~65 GB disk free,
  Windows 11 Pro. Setup is lightweight: one venv (~40 MB), no background
  services, bridge only runs while Blender runs.
- Ready for later PROJECT-███ asset work: Python API + procedural modeling,
  GLB export with Draco/MeshOptimizer for Godot 4.7. OSM/georeferencing import
  add-ons and dataset downloads were deliberately **not** installed (per brief).
- Known shell quirks (worked around): `PIP_USER=1` is exported in agent shells
  (overridden for the venv install); `$env:LOCALAPPDATA` is intermittently
  empty (absolute paths used everywhere); PowerShell 5.1 writes UTF-8 BOM
  (the probe reads plans as `utf-8-sig`).
