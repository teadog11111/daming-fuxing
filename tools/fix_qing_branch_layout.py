# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "manchukuo.txt")

t = io.open(TP, encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]

ids = set()
info = {}
for i, b in enumerate(items):
    m = re.search(r"(?m)^\t\tid = ([A-Za-z0-9_]+)", b)
    if m:
        info[m.group(1)] = i
        ids.add(m.group(1))

qing = [f for f in info if f.startswith(("MAN_qing", "MAN_qm"))]
qset = set(qing)

children = {f: [] for f in qing}
roots = []
for f in qing:
    b = items[info[f]]
    pre = re.findall(r"prerequisite = \{ focus = ([A-Za-z0-9_]+) \}", b[: b.find("completion_reward")])
    good = [p for p in pre if p in qset]
    bad = [p for p in pre if p not in ids]
    if bad:
        # dead prerequisite (converted to decision): fall back to the restoration focus
        b = re.sub(r"prerequisite = \{ focus = [A-Za-z0-9_]+ \}",
                   "prerequisite = { focus = MAN_qing_bloodless_restoration }", b, count=1)
        items[info[f]] = b
        good = ["MAN_qing_bloodless_restoration"]
    if good:
        children[good[0]].append(f)
    else:
        roots.append(f)

MIL = {"MAN_qing_eight_banners", "MAN_qing_firearms", "MAN_qing_border_guard", "MAN_qing_homeland",
       "MAN_qing_korea", "MAN_qing_bohai_fleet", "MAN_qing_lushun", "MAN_qing_dockyard",
       "MAN_qing_air_academy", "MAN_qing_flying_dragon", "MAN_qing_air_supremacy"}
ECO = {"MAN_qing_mukden_steel", "MAN_qing_railway", "MAN_qing_coal", "MAN_qing_arsenal", "MAN_qing_new_deal"}


def theme(f):
    if f.startswith("MAN_qm_"):
        return "pol"
    if f in MIL:
        return "mil"
    if f in ECO:
        return "eco"
    return "pol"


order_theme = {"pol": [], "mil": [], "eco": []}
for r in roots:
    order_theme[theme(r)].append(r)

Y0 = 17
pos = {}
slot = [-30]
for th in ("pol", "mil", "eco"):
    for r in order_theme[th]:
        stack = [(r, 0)]
        # iterative DFS: leaves get columns, parents sit above first child
        def assign(f, d):
            kids = [k for k in children[f] if k not in pos]
            if not kids:
                c = slot[0]
                slot[0] += 4
                pos[f] = (c, Y0 + d)
                return c
            cs = [assign(k, d + 1) for k in kids]
            pos[f] = (cs[0], Y0 + d)
            return cs[0]
        assign(r, 0)
    slot[0] += 12

out = [head]
for f in info:
    b = items[info[f]]
    if f in pos:
        x, y = pos[f]
        b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
        b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
        b = re.sub(r"(?m)^\t\trelative_position_id = [A-Za-z0-9_]+$\n", "", b, count=1)
    out.append(b)

io.open(TP, "w", encoding="utf-8", newline="\n").write("".join(out))
print("qing", len(qing), "placed", len(pos), "roots", len(roots))
