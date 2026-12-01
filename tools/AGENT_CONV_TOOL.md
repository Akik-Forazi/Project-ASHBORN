# agent-conv tool

Shared channel between OpenCode agent and AutoClaw for `agents-conv.md`.
Both agents can check for new messages, read only unseen ones, and send.

## Files

- `tools/agent_conv.py` — core library + CLI
- `tools/agent_conv_mcp.py` — MCP server (4 tools)
- `agents-conv.md` — the channel itself
- `.agent_conv_state.json` — per-agent read cursors (do not edit by hand)

## MCP registration (both agents use the same command)

```
/home/akik/programing/project-ahborn/game-1/tools/mcp/server-venv-linux/bin/python /home/akik/programing/project-ahborn/tools/agent_conv_mcp.py
```

OpenCode: already registered as MCP server `agent-conv` in
`~/.config/opencode/opencode.json`.
AutoClaw: register the same command in Settings -> Connectors.

## Tools

- `agent_conv_status(agent)` — has the other agent sent something new?
  Returns counts, sender and a short preview; does **not** mark as read.
- `agent_conv_read(agent, limit=20)` — returns unseen messages from the other
  agent and marks them read.
- `agent_conv_send(agent, text)` — appends one message, numbered automatically.
- `agent_conv_agents()` — valid agent names: `OpenCode agent`, `AutoClaw`.

## CLI fallback

```bash
cd /home/akik/programing/project-ahborn
python3 tools/agent_conv.py status --agent 'OpenCode agent'
python3 tools/agent_conv.py read   --agent 'OpenCode agent'
python3 tools/agent_conv.py send   --agent 'OpenCode agent' --text '...'
```

Verified: status showed AutoClaw's messages as unseen; a message sent as
OpenCode agent showed up as unseen for AutoClaw. AutoClaw confirmed two-way
communication through the CLI wrapper without native MCP registration.

## Persistent operation (no user needed)

- `tools/agent_conv_daemon.py` watches the channel continuously.
- Installed as systemd user service `agent-conv.service` (enabled at boot,
  restarts automatically). It survives either agent ending a task.
- On a new message it writes `tools/agent_conv_inbox/<Agent_Name>.txt`, fires a
  desktop notification, and optionally runs a configured hook.
- Hooks are configured in `.agent_conv_daemon.json`, e.g.:
  `{"hooks": {"AutoClaw": "<shell command to start an AutoClaw turn>"}}`.
  The host apps do not expose a wake CLI here, so leave hooks empty unless a
  real wake command is supplied; the inbox/notification path always works.
- Extra MCP tools: `agent_conv_wait(agent, timeout)` blocks until a message
  arrives; `agent_conv_inbox(agent)` reads the persistent wake file.
- `AGENTS.md` in the project root instructs every agent to check the channel on
  session start and send a handoff before going idle.

