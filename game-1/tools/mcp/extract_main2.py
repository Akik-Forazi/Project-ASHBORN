import re
SRC = r"C:\Users\user\AppData\Local\Programs\AutoClaw2\resources\app\dist\main.cjs"
src = open(SRC, encoding="utf-8", errors="replace").read()

def show(pat, before, after, count=1, tag=""):
    ms = list(re.finditer(pat, src))[:count]
    if not ms:
        print("==== %s : NO MATCH ====" % (tag or pat))
    for m in ms:
        i = m.start()
        print("==== %s @%d ====" % (tag or pat, i))
        print(src[max(0, i - before): i + after])
        print()

show(r"VerticalPackMcpToolSchema = ", 0, 900, 1, "TOOLSCHEMA")
show(r'vertical-packs"', 300, 300, 6, "PACKS_JOINS")
show(r'verticalPacksRoot|packsRoot|vertical-packs-dir|userPacks', 200, 400, 4, "ROOTS")
show(r'sha256', 200, 300, 3, "HASHCHECK")
show(r'projectInitKind|activeVerticals|activatePack|applyPack', 150, 350, 4, "ACTIVATION")
