import json
import shutil

PACK = r"C:\Users\user\AppData\Local\Programs\AutoClaw2\resources\app\dist\resources\vertical-packs\code\zwork-pack.json"
BACKUP = r"C:\Users\user\akik\programing\project-ahborn\game-1\tools\mcp\zwork-pack.backup.json"
TOOLS = r"C:\Users\user\akik\programing\project-ahborn\game-1\tools\mcp\tools.json"
CMD = r"C:\Users\user\akik\programing\project-ahborn\game-1\tools\mcp\server-venv\Scripts\python.exe"

shutil.copyfile(PACK, BACKUP)
pack = json.load(open(PACK, encoding="utf-8-sig"))
tools_doc = json.load(open(TOOLS, encoding="utf-8-sig"))

mcp_tools = []
for t in tools_doc["tools"]:
    mcp_tools.append({
        "name": t["name"],
        "description": (t.get("description") or "Blender MCP tool")[:1200],
        "inputSchema": t.get("inputSchema", {"type": "object", "properties": {}}),
    })
assert len(mcp_tools) <= 32, "pack schema caps mcp tools at 32"

server = {
    "transport": "stdio",
    "name": "blender",
    "description": "Official Blender Lab MCP server: operate a running Blender 5.2.3 instance (execute Python, scene/file summaries, screenshots, renders, API/manual docs). Requires the Blender MCP bridge (127.0.0.1:9876).",
    "command": CMD,
    "args": ["-m", "blmcp"],
    "deferred": True,
    "tools": mcp_tools,
}

existing = pack.get("mcpServers", [])
pack["mcpServers"] = [s for s in existing if s.get("name") != "blender"] + [server]

out = json.dumps(pack, indent=2, ensure_ascii=False)
with open(PACK, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(out)

check = json.load(open(PACK, encoding="utf-8-sig"))
srv = [s for s in check["mcpServers"] if s["name"] == "blender"][0]
print("WRITTEN pack=%s servers=%d blender_tools=%d deferred=%s command_ok=%s" % (
    PACK, len(check["mcpServers"]), len(srv["tools"]), srv["deferred"], srv["command"] == CMD))
