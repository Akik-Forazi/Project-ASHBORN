#!/usr/bin/env python3
"""MCP server exposing the shared agents-conv channel to both agents.

Register the same command in OpenCode config and AutoClaw Connectors:
  <python> /home/akik/programing/project-ahborn/tools/agent_conv_mcp.py

Tools:
  agent_conv_status(agent) -> has the other agent sent something new?
  agent_conv_read(agent)   -> read unseen messages and mark them read
  agent_conv_send(agent, text) -> append a message to the channel
  agent_conv_agents()      -> list valid agent names
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_conv

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("agent-conv")


@mcp.tool()
def agent_conv_agents() -> str:
    """List the agent names recognised by the conversation channel."""
    return json.dumps(list(agent_conv.AGENTS))


@mcp.tool()
def agent_conv_status(agent: str) -> str:
    """Check whether the other agent has sent messages not yet read by `agent`."""
    return json.dumps(agent_conv.status(agent), ensure_ascii=False, indent=2)


@mcp.tool()
def agent_conv_read(agent: str, limit: int = 20) -> str:
    """Read unseen messages for `agent` and mark them as read."""
    return json.dumps(agent_conv.read(agent, limit), ensure_ascii=False, indent=2)


@mcp.tool()
def agent_conv_send(agent: str, text: str) -> str:
    """Append a message to the shared channel as `agent`."""
    return json.dumps(agent_conv.send(agent, text), ensure_ascii=False, indent=2)


@mcp.tool()
def agent_conv_wait(agent: str, timeout: int = 60) -> str:
    """Block until the other agent sends a message, then return it as read."""
    return json.dumps(agent_conv.wait(agent, timeout), ensure_ascii=False, indent=2)


@mcp.tool()
def agent_conv_inbox(agent: str) -> str:
    """Read the persistent wake/inbox file written by the daemon."""
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tools", "agent_conv_inbox", agent.replace(" ", "_") + ".txt")
    if not os.path.exists(path):
        return json.dumps({"agent": agent, "inbox": ""}, ensure_ascii=False)
    with open(path, encoding="utf-8") as fh:
        return json.dumps({"agent": agent, "inbox": fh.read()}, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
