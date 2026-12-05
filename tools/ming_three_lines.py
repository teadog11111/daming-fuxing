# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")

t = io.open(TP, encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]

info, order = {}, []
for i, b in enumerate(items):
    m = re.search(r"id = (MING_[A-Za-z0-9_]+)\n", b)
    if not m:
        continue
    fid = m.group(1)
    pre = re.findall(r"prerequisite = \{ focus = ([A-Za-z0-9_]+)", b)
    exl = [x for e in re.findall(r"mutually_exclusive = \{([^}]*)\}", b) for x in re.findall(r"focus = ([A-Za-z0-9_]+)", e)]
    info[fid] = {"i": i, "pre": pre, "ex": exl, "block": b}
    order.append(fid)

mset = set(order)
depth = {}


def dep(f, g=0):
    if f in depth:
        return depth[f]
    if g > 30:
        depth[f] = 0
        return 0
    ps = [p for p in info[f]["pre"] if p in mset]
    d = 0 if not ps else max(dep(p, g + 1) for p in ps) + 1
    depth[f] = d
    return d


for f in order:
    dep(f)

MIL = ("navy", "fleet", "ship", "marine", "carrier", "submarine", "air", "bomber", "fighter", "jet",
       "sky", "fly", "army", "artillery", "armor", "cavalry", "soldier", "war", "retake", "pacific",
       "japan", "logistics", "special", "shenji", "guard", "strategic", "invasion", "defense",
       "expedition", "dragon", "banner", "terracotta", "heavenly", "review", "borders", "weishuo")
ECO = ("industry", "steel", "chemical", "power", "canal", "railway", "silk", "trade", "port",
       "open_seas", "maritime", "treasure", "tribute", "economy", "workshop", "factory",
       "resource", "oil", "mine", "farm", "tax", "expand", "five_year", "great_leap", "world_factory",
       "qi_industry", "star", "moon", "lunar", "buzhou", "tiangong", "yongle", "academy")


def theme(f):
    s = f.lower()
    if any(k in s for k in MIL):
        return "mil"
    if any(k in s for k in ECO):
        return "eco"
    return "pol"


groups = {"pol": [], "eco": [], "mil": []}
for f in order:
    groups[theme(f)].append(f)
for k in groups:
    groups[k].sort(key=lambda f: (depth[f], order.index(f)))

ROOT = "MING_divine_blood"
groups["pol"].remove(ROOT)
groups["pol"].insert(0, ROOT)

zone_x = {"pol": -26, "mil": 0, "eco": 26}
pos = {}
parent = {}

for th, seq in groups.items():
    n = len(seq)
    trunk_len = max(1, int(n * 0.62))
    trunk = seq[:trunk_len]
    branch = seq[trunk_len:]
    # trunk is one vertical line
    prev = None
    for i, f in enumerate(trunk):
        if i == 0:
            if f != ROOT:
                parent[f] = ROOT
            pos[f] = (zone_x[th], 0 if f == ROOT else 2 * i)
        else:
            parent[f] = prev
            pos[f] = (zone_x[th], 2 * i)
        prev = f
    # branches hang off trunk nodes, alternating sides
    side = 1
    for j, f in enumerate(branch):
        host = trunk[j % len(trunk)]
        parent[f] = host
        hx, hy = pos[host]
        col = 1 + j // max(1, len(trunk))
        pos[f] = (hx + side * 2 * col, hy + 2 + 2 * (j % 2))
        side = -side

# write prerequisites + positions
for f in order:
    b = info[f]["block"]
    par = parent.get(f, ROOT)
    if re.search(r"prerequisite = \{[^}]*\}", b):
        b = re.sub(r"prerequisite = \{[^}]*\}", "prerequisite = { focus = %s }" % par, b, count=1)
    elif f != ROOT:
        b = b.replace("\t\tcost =", "\t\tprerequisite = { focus = %s }\n\t\tcost =" % par, 1)
    x, y = pos[f]
    b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
    b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
    info[f]["block"] = b

res = (head + "".join(info[f]["block"] for f in order)).rstrip()
if res.count("{") > res.count("}"):
    res += "\n" + "}" * (res.count("{") - res.count("}")) + "\n"
io.open(TP, "w", encoding="utf-8", newline="\n").write(res + "\n")
print("trunk sizes", {k: (len(v), max(1, int(len(v) * 0.62))) for k, v in groups.items()})
