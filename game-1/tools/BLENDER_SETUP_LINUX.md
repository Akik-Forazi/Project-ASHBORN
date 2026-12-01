# BLENDER_SETUP_LINUX — Blender MCP on this Linux machine

Setup completed 2026-11-26. Equivalent of `BLENDER_SETUP.md` (Windows 5.2.3 LTS), adapted for this machine.

## 1. Blender

- Binary: `/snap/bin/blender` (snap), **Blender 5.3.0**, build hash `02f0899d78e3`.
- Headless works: `blender -b --factory-startup --python-expr "import bpy; print(bpy.app.version_string)"`.
- The project's `tools/blender_smoke_test.py` passes **7/7** on 5.3.0, including
  `.blend` save/reopen and GLB export with Draco + MeshOptimizer.

## 2. Add-on (Blender side)

Official Blender Lab MCP add-on **v1.0.3** from the recovered backup
(`tools/mcp/downloads/mcp-1.0.3.zip`, `blender_manifest.toml` requires Blender >= 5.1.0).

```bash
blender --online-mode --command extension install-file -r user_default \
  /home/akik/programing/project-ahborn/game-1/tools/mcp/downloads/mcp-1.0.3.zip
blender -b --online-mode --python-expr \
  "import bpy; bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mcp'); bpy.ops.wm.save_userpref()"
```

Installed at `~/.config/blender/5.3/extensions/user_default/mcp`, enabled and saved in
`~/.config/blender/5.3/config/userpref.blend`.

## 3. MCP server (client side)

The Windows venv in the backup (`tools/mcp/server-venv/`) is not usable on Linux.
Created `tools/mcp/server-venv-linux/` and installed the `blmcp` server from
`tools/mcp/downloads/mcpb_1_0_3` (blender-mcp 1.0.3) with dependencies from PyPI:

```bash
python3 -m venv tools/mcp/server-venv-linux
tools/mcp/server-venv-linux/bin/pip install setuptools wheel
tools/mcp/server-venv-linux/bin/pip install --no-build-isolation \
  -e tools/mcp/downloads/mcpb_1_0_3
```

`mcp` resolved to 1.30.0 (within the project's `>=1.2,<2` constraint).

## 4. Running the bridge

The add-on is a TCP bridge on `127.0.0.1:9876`. It only runs while Blender runs:

```bash
cd /home/akik/programing/project-ahborn/game-1
blender -b --online-mode --command blender_mcp --host 127.0.0.1 --port 9876
```

`--online-mode` is required in background mode for extension CLI commands.

## 5. Client registration

Registered in `~/.config/opencode/opencode.json` as MCP server `blender`
(command = Linux venv python, args = `-m blmcp`). **Restart the OpenCode session**
for the tools to be discovered. Backup of the previous config:
`~/.config/opencode/opencode.json.bak-blender-mcp`.

## 6. Verification performed

- `tools/mcp/mcp_stdio_probe.py list ...` → `INIT_OK` + **26 tools**, matching the Windows list.
- End-to-end calls through real MCP JSON-RPC: reset scene, create `MCP_LINUX_TEST_CUBE`
  (exactly `[2.0, 2.0, 2.0]`), `get_objects_summary`, save `.blend` to
  `/tmp/blender_mcp_test/mcp_test_scene.blend` — all passed.
- Independent headless reopen confirmed the cube and its dimensions.

## 7. Caveats

- Same security note as the Windows setup: LLM-generated Blender code runs largely
  unsandboxed. Use Blender sessions for this project only.
- The bridge must be running before MCP tool calls. If a call fails with a connection
  error, restart it with the command in §4.
- Blender 5.3.0 vs project docs' 5.2.3 LTS: minor API drift is possible; verify scripts
  as we go. The smoke test and MCP probe both pass.
