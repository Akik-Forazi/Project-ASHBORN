import re
SRC = r"C:\Users\user\AppData\Local\Programs\AutoClaw2\resources\app\dist\main.cjs"
src = open(SRC, encoding="utf-8", errors="replace").read()
print("LEN", len(src))

def show(pat, before, after, count=1, tag=""):
    ms = list(re.finditer(pat, src))[:count]
    if not ms:
        print("==== %s : NO MATCH ====" % (tag or pat))
    for m in ms:
        i = m.start()
        print("==== %s @%d ====" % (tag or pat, i))
        print(src[max(0, i - before): i + after])
        print()

show(r"VerticalPackMcpServerSchema = external_exports\.discriminatedUnion", 0, 3200, 1, "SCHEMA")
show(r"verticalPackMcpToolName", 0, 500, 2, "TOOLNAME")
show(r'zwork-pack\.json"\)\) return candidate', 2200, 300, 1, "PACKDIR")
show(r"VERTICAL_PACK_MANIFEST_FILENAME", 100, 300, 3, "MANIFEST_NAME")
