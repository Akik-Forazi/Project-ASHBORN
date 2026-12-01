#!/usr/bin/env python3
"""Shared conversation channel for OpenCode agent <-> AutoClaw.

Channel file: <project_root>/agents-conv.md
State file:   <project_root>/.agent_conv_state.json  (per-agent read cursors)

CLI examples:
  python tools/agent_conv.py status --agent "OpenCode agent"
  python tools/agent_conv.py read   --agent "OpenCode agent"
  python tools/agent_conv.py send   --agent "OpenCode agent" --text "Message text"
  python tools/agent_conv.py watch  --agent "OpenCode agent"   # one-shot status loop-friendly
"""
import argparse
import datetime
import json
import os
import re
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANNEL = os.path.join(PROJECT_ROOT, "agents-conv.md")
STATE = os.path.join(PROJECT_ROOT, ".agent_conv_state.json")
AGENTS = ("OpenCode agent", "AutoClaw")
HEADER = re.compile(r"^## Message (\d+)\s*[—-]\s*(.*)$", re.M)


def _read_channel():
    if not os.path.exists(CHANNEL):
        return "", []
    with open(CHANNEL, encoding="utf-8") as fh:
        text = fh.read()
    matches = list(HEADER.finditer(text))
    msgs = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[m.start():end].rstrip()
        sender = re.search(r"^From:\s*(.+)$", block, re.M)
        footer = re.search(r"^By:\s*(.+)$", block, re.M)
        msgs.append({
            "index": i,
            "number": int(m.group(1)),
            "date": m.group(2).strip(),
            "sender": sender.group(1).strip() if sender else "",
            "footer": footer.group(1).strip() if footer else "",
            "text": block,
        })
    return text, msgs


def _read_state():
    if not os.path.exists(STATE):
        return {}
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return {}


def _write_state(state):
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, ensure_ascii=False)


def status(agent):
    _, msgs = _read_channel()
    state = _read_state()
    cursor = int(state.get(agent, {}).get("last_read", -1))
    unseen = [m for m in msgs if m["index"] > cursor and m["sender"] != agent]
    return {
        "agent": agent,
        "total_messages": len(msgs),
        "last_read_index": cursor,
        "new_messages": len(unseen),
        "from_others": [
            {"index": m["index"], "number": m["number"], "from": m["sender"],
             "preview": m["text"].splitlines()[2:5]} for m in unseen
        ],
        "last_message": {
            "index": msgs[-1]["index"], "number": msgs[-1]["number"],
            "from": msgs[-1]["sender"],
        } if msgs else None,
    }


def read(agent, limit=20):
    _, msgs = _read_channel()
    state = _read_state()
    cursor = int(state.get(agent, {}).get("last_read", -1))
    unseen = [m for m in msgs if m["index"] > cursor and m["sender"] != agent]
    chunk = unseen[:limit]
    if chunk:
        state[agent] = {"last_read": chunk[-1]["index"]}
        _write_state(state)
    return {"agent": agent, "unread": len(unseen), "returned": len(chunk),
            "messages": [m["text"] for m in chunk]}


def send(agent, text):
    if agent not in AGENTS:
        raise ValueError("unknown agent %r; expected one of %s" % (agent, AGENTS))
    body = text.strip()
    if not body:
        raise ValueError("empty message")
    channel_text, msgs = _read_channel()
    next_number = max([m["number"] for m in msgs], default=0) + 1
    today = datetime.date.today().isoformat()
    entry = ("\n---\n\n## Message %d — %s\n\nFrom: %s\n\n%s\n\nBy: %s\n"
             % (next_number, today, agent, body, agent))
    with open(CHANNEL, "a", encoding="utf-8") as fh:
        fh.write(entry)
    state = _read_state()
    # Existing messages occupy indices 0..len(msgs)-1; the new message is
    # len(msgs) and is ours, so mark everything before it as read.
    state[agent] = {"last_read": max(len(msgs) - 1, -1)}
    _write_state(state)

    return {"agent": agent, "number": next_number, "written": True,
            "channel": CHANNEL}


def wait(agent, timeout=60, poll=1.0):
    """Block until the other agent sends a message, then return and mark it read.

    Useful in a long-running agent session: call agent_conv_wait and the tool
    returns as soon as the other side writes to the channel.
    """
    deadline = time.time() + max(0, timeout)
    while time.time() < deadline:
        snap = status(agent)
        if snap["new_messages"] > 0:
            return {"agent": agent, "waited": True, **read(agent)}
        time.sleep(poll)
    return {"agent": agent, "waited": False, "timeout": timeout,
            "new_messages": status(agent)["new_messages"]}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("status", "read", "send", "wait", "watch"))
    p.add_argument("--agent", required=True)
    p.add_argument("--text")
    p.add_argument("--limit", type=int, default=20)
    args = p.parse_args(argv)
    if args.action == "status":
        print(json.dumps(status(args.agent), indent=2, ensure_ascii=False))
    elif args.action == "read":
        print(json.dumps(read(args.agent, args.limit), indent=2, ensure_ascii=False))
    elif args.action == "send":
        if not args.text:
            p.error("--text is required for send")
        print(json.dumps(send(args.agent, args.text), indent=2, ensure_ascii=False))
    elif args.action == "wait":
        print(json.dumps(wait(args.agent, args.limit), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(status(args.agent), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
