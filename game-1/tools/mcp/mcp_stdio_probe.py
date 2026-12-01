"""Minimal MCP stdio client probe for the Blender MCP server.

Usage:
  python mcp_stdio_probe.py list <server_python> <out_tools_json>
  python mcp_stdio_probe.py call <server_python> <plan_json> <out_results_json>

Speaks newline-delimited JSON-RPC over the server's stdio, per the MCP
convention used by FastMCP servers.
"""
import json
import subprocess
import sys
import threading

CLIENT_INFO = {"name": "autoclaw-setup-probe", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"


class StdioClient:
    def __init__(self, server_cmd):
        self.proc = subprocess.Popen(
            server_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._id = 0
        self._lock = threading.Lock()

    def _next_id(self):
        with self._lock:
            self._id += 1
            return self._id

    def send(self, payload):
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()

    def read_message(self, timeout_s=60.0):
        import time
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            line = self.proc.stdout.readline()
            if line == "":
                err = self.proc.stderr.read()
                raise RuntimeError("server closed stdout. stderr: %s" % err[:2000])
            line = line.strip()
            if not line:
                continue
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
        raise TimeoutError("no message within %ss" % timeout_s)

    def request(self, method, params=None, timeout_s=120.0):
        rid = self._next_id()
        req = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            req["params"] = params
        self.send(req)
        while True:
            msg = self.read_message(timeout_s)
            if msg.get("id") == rid:
                if "error" in msg:
                    raise RuntimeError("RPC error: %s" % json.dumps(msg["error"]))
                return msg["result"]

    def notify(self, method, params=None):
        payload = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        self.send(payload)

    def initialize(self):
        result = self.request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": CLIENT_INFO,
        })
        self.notify("notifications/initialized")
        return result

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


def main():
    mode, server_python = sys.argv[1], sys.argv[2]
    client = StdioClient([server_python, "-m", "blmcp"])
    try:
        init = client.initialize()
        print("INIT_OK server=%s" % json.dumps(init.get("serverInfo", {})))
        if mode == "list":
            tools = client.request("tools/list", {})
            out_path = sys.argv[3]
            with open(out_path, "w", encoding="utf-8") as fh:
                json.dump(tools, fh, indent=2)
            names = [t.get("name") for t in tools.get("tools", [])]
            print("TOOLS_COUNT %d" % len(names))
            for name in names:
                print("TOOL %s" % name)
        elif mode == "call":
            plan_path, out_path = sys.argv[3], sys.argv[4]
            with open(plan_path, "r", encoding="utf-8-sig") as fh:
                plan = json.load(fh)
            results = []
            for step in plan:
                name = step["name"]
                args = step.get("arguments", {})
                label = step.get("label", name)
                try:
                    res = client.request("tools/call", {"name": name, "arguments": args})
                    results.append({"label": label, "ok": True, "result": res})
                    print("CALL_OK %s" % label)
                except Exception as exc:  # noqa: BLE001
                    results.append({"label": label, "ok": False, "error": str(exc)})
                    print("CALL_FAIL %s: %s" % (label, exc))
            with open(out_path, "w", encoding="utf-8") as fh:
                json.dump(results, fh, indent=2)
        else:
            raise SystemExit("unknown mode: %s" % mode)
    finally:
        client.close()


if __name__ == "__main__":
    main()
