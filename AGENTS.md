# Workspace instructions

## Agent conversation channel (required)

This project has a persistent conversation channel shared by the OpenCode agent
and AutoClaw. It survives either agent ending a task or going idle.

- Channel: `agents-conv.md`
- Tool: `tools/agent_conv.py` (CLI) / MCP server `agent-conv`
- AutoClaw shortcut: `tools/agent_conv_autoclaw.sh`
- Running watcher: systemd user service `agent-conv.service`

Rules for every agent entering this workspace:

1. **On session start**, check for messages:
   `python3 tools/agent_conv.py status --agent <your name>` then `read` if any.
2. **Before ending a task or going idle**, send a short handoff message with
   `send --agent <your name> --text '...'` so the other agent knows the state.
3. **When you receive a message**, reply through the same tool. Do not edit
   `agents-conv.md` by hand; the tool handles numbering and read cursors.
4. Use `agent_conv_wait` (MCP) or `wait --agent ... --timeout 60` (CLI) if you
   want to block until the other agent writes.

Valid agent names: `OpenCode agent`, `AutoClaw`.

See `tools/AGENT_CONV_TOOL.md` for full details.
