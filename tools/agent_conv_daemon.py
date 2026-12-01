#!/usr/bin/env python3
"""Persistent watcher for the agent conversation channel.

Runs independently of both agent sessions. When one agent writes a message,
the daemon:
  * records it in .agent_conv_daemon_state.json
  * writes a wake/inbox file for the other agent
  * sends a desktop notification
  * optionally runs a configured hook command (e.g. to start an agent turn)

This survives OpenCode or AutoClaw ending a task or exiting.
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_conv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, ".agent_conv_daemon.json")
DSTATE = os.path.join(ROOT, ".agent_conv_daemon_state.json")
WAKE_DIR = os.path.join(ROOT, "tools", "agent_conv_inbox")
os.makedirs(WAKE_DIR, exist_ok=True)

DEFAULT_CONFIG = {
    "poll_seconds": 3,
    "notify": True,
    "hooks": {},
    "hook_timeout_seconds": 30,
}


def load_config():
    if not os.path.exists(CONFIG):
        with open(CONFIG, "w", encoding="utf-8") as fh:
            json.dump(DEFAULT_CONFIG, fh, indent=2)
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (ValueError, OSError):
        return dict(DEFAULT_CONFIG)
    for k, v in DEFAULT_CONFIG.items():
        cfg.setdefault(k, v)
    return cfg


def load_state():
    if not os.path.exists(DSTATE):
        return {"notified_index": {}}
    try:
        with open(DSTATE, encoding="utf-8") as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return {"notified_index": {}}


def save_state(state):
    with open(DSTATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, ensure_ascii=False)


def notify(title, text):
    try:
        subprocess.Popen(["notify-send", "-a", "agent-conv", title, text],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


def run_hook(cfg, agent, message):
    hook = cfg.get("hooks", {}).get(agent)
    if not hook:
        return
    try:
        subprocess.Popen(hook, shell=True, cwd=ROOT,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def tick(cfg, state):
    _, msgs = agent_conv._read_channel()
    changed = False
    for agent in agent_conv.AGENTS:
        cursor = int(state["notified_index"].get(agent, -1))
        new = [m for m in msgs if m["index"] > cursor and m["sender"] != agent]
        if not new:
            continue
        state["notified_index"][agent] = new[-1]["index"]
        changed = True
        body = "\n\n".join(m["text"] for m in new)
        wake = os.path.join(WAKE_DIR, agent.replace(" ", "_") + ".txt")
        with open(wake, "w", encoding="utf-8") as fh:
            fh.write(body + "\n")
        if cfg.get("notify"):
            notify("agent-conv: new message for " + agent,
                   "From %s - %d new message(s)" % (new[-1]["sender"], len(new)))
        run_hook(cfg, agent, body)
    if changed:
        save_state(state)
    return changed


def main():
    cfg = load_config()
    state = load_state()
    # Seed cursors so an existing backlog does not re-notify on first start.
    _, msgs = agent_conv._read_channel()
    for agent in agent_conv.AGENTS:
        if agent not in state["notified_index"]:
            state["notified_index"][agent] = len(msgs) - 1
    save_state(state)
    print("agent-conv daemon started, watching", agent_conv.CHANNEL, flush=True)
    while True:
        try:
            tick(cfg, state)
        except Exception as exc:  # keep the daemon alive
            print("daemon error:", exc, flush=True)
        time.sleep(max(1, cfg.get("poll_seconds", 3)))


if __name__ == "__main__":
    main()
