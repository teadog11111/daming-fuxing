# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")

t = io.open(TP, encoding="utf-8").read().rstrip()
if t.count("{") > t.count("}"):
    t += "\n" + "}" * (t.count("{") - t.count("}")) + "\n"

blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]

ids = set()
info = {}
for i, b in enumerate(items):
    m = re.search(r"id = (MING_[A-Za-z0-9_]+)\n", b)
    if not m:
        continue
    fid = m.group(1)
    ids.add(fid)
    info[fid] = i

# repoint dead prerequisites to the tree root
for f, i in info.items():
    b = items[i]
    pre = re.findall(r"prerequisite = \{ focus = ([A-Za-z0-9_]+)", b)
    bad = [p for p in pre if p not in ids]
    if bad:
        for p in bad:
            b = b.replace("prerequisite = { focus = %s }" % p, "prerequisite = { focus = MING_divine_blood }")
        items[i] = b

MIL_K = ("navy", "fleet", "ship", "marine", "carrier", "submarine", "air", "bomber", "fighter", "jet",
         "sky", "fly", "army", "artillery", "armor", "cavalry", "soldier", "war", "retake", "pacific",
         "japan", "logistics", "special", "shenji", "guard", "strategic", "invasion", "defense",
         "expedition", "dragon", "banner")
ECO_K = ("industry", "steel", "chemical", "power", "canal", "railway", "silk", "trade", "port",
         "open_seas", "maritime", "treasure", "tribute", "economy", "workshop", "factory",
         "resource", "oil", "mine", "farm", "tax")


def theme(f):
    s = f.lower()
    if any(k in s for k in MIL_K):
        return "mil"
    if any(k in s for k in ECO_K):
        return "eco"
    return "pol"


children = {f: [] for f in ids}
roots = []
for f in info:
    pre = re.findall(r"prerequisite = \{ focus = ([A-Za-z0-9_]+)", items[info[f]])
    pre = [p for p in pre if p in ids]
    if pre:
        children[pre[0]].append(f)
    else:
        roots.append(f)

zones = {"pol": 0, "mil": 30, "eco": 60}
pos = {}
slot = [0]


def assign(f, d, zx):
    kids = [k for k in children[f] if k not in pos]
    if not kids:
        c = zx + slot[0]
        slot[0] += 3
        pos[f] = (c, d * 2)
        return c
    cs = [assign(k, d + 1, zx) for k in kids]
    pos[f] = (cs[0], d * 2)
    return cs[0]


for th in ("pol", "mil", "eco"):
    slot[0] = 0
    for r in [x for x in roots if theme(x) == th]:
        assign(r, 0, zones[th])

new = []
for f in info:
    b = items[info[f]]
    if f in pos:
        x, y = pos[f]
        b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
        b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
        b = re.sub(r"(?m)^\t\trelative_position_id = [A-Za-z0-9_]+$\n", "", b, count=1)
    new.append(b)

res = (head + "".join(new)).rstrip()
if res.count("{") > res.count("}"):
    res += "\n" + "}" * (res.count("{") - res.count("}")) + "\n"
io.open(TP, "w", encoding="utf-8", newline="\n").write(res + "\n")
print("kept", len(ids), "roots", len(roots), "braces", res.count("{"), res.count("}"))
