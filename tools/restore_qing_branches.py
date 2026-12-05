# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "manchukuo.txt")
DP = os.path.join(MOD, "common", "decisions", "MING_qing_minor_decisions.txt")


def find_block(s, start):
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1


# ---------- pull decisions apart ----------
d = io.open(DP, encoding="utf-8").read()
cats = []
for m in re.finditer(r"(?m)^(MING_qd_\w+_cat) = \{", d):
    b = d.find("{", m.start())
    e = find_block(d, b)
    body = d[b + 1:e]
    decs = []
    pos = 0
    while True:
        mm = re.search(r"(?m)^\s*(MAN_qd_\d+) = \{", body[pos:])
        if not mm:
            break
        s0 = pos + mm.start()
        bb = body.find("{", s0)
        ee = find_block(body, bb)
        inner = body[bb + 1:ee]
        gate = re.search(r"has_completed_focus = ([A-Za-z0-9_]+)", inner)
        gate = gate.group(1) if gate else "MAN_qing_bloodless_restoration"
        eff = []
        for ln in inner.split("\n"):
            t = ln.strip()
            if not t or t in ("{", "}"):
                continue
            if t.startswith(("icon =", "cost =", "available =", "visible =", "ai_will_do =", "complete_effect =", "set_country_flag =")):
                continue
            eff.append(t)
        decs.append((mm.group(1), gate, eff))
        pos = ee + 1
    cats.append((m.group(1), decs))

allpairs = [(c, dd) for c, decs in cats for dd in decs]
print("decisions total", len(allpairs))

restore_idx = set(range(0, len(allpairs), 3))
restore = [allpairs[i] for i in sorted(restore_idx)]
keep = [allpairs[i] for i in range(len(allpairs)) if i not in restore_idx]
print("restore", len(restore), "keep as decisions", len(keep))

# ---------- rebuild decisions file ----------
by_cat = {}
for c, dd in keep:
    by_cat.setdefault(c, []).append(dd)
out = []
for cat, _ in cats:
    decs = by_cat.get(cat, [])
    blocks = []
    for did, gate, eff in decs:
        block = ["\t%s = {" % did,
                 "\t\ticon = GFX_decision_generic_political_discourse",
                 "\t\tcost = 25",
                 "\t\tavailable = { has_completed_focus = %s NOT = { has_country_flag = %s_done } }" % (gate, did),
                 "\t\tcomplete_effect = {",
                 "\t\t\tset_country_flag = %s_done" % did] + ["\t\t\t" + x for x in eff] + ["\t\t}", "\t\tai_will_do = { factor = 0 }", "\t}"]
        blocks.append("\n".join(block))
    out.append("%s = {\n%s\n}" % (cat, "\n".join(blocks)))
io.open(DP, "w", encoding="utf-8", newline="\n").write("\n\n".join(out) + "\n")

# ---------- restore some as focuses ----------
flag_pool = []
import glob
GAME = r"<HOI4_DIR>"
dec = io.open(os.path.join(GAME, "interface", "decisions.gfx"), encoding="utf-8-sig", errors="ignore").read()
for sp in re.findall(r'name = "(GFX_idea_AST_union_control_[a-z0-9_]+)"', dec):
    flag_pool.append(sp)
flag_pool = sorted(set(flag_pool)) or ["GFX_idea_AST_union_control_brm_1"]
print("icon pool", len(flag_pool))

t = io.open(TP, encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]

# map restore index -> original qing2 number (order of conversion was qing2_01..60)
new_blocks = []
for k, (cat0, (did, gate, eff)) in enumerate(restore):
    n = int(did.split("_")[-1])
    fid = "MAN_qing2_%02d" % n
    icon = flag_pool[k % len(flag_pool)]
    body = "\n".join("\t\t\t" + x for x in eff)
    blk = (
        "\tfocus = {\n"
        "\t\tid = %s\n"
        "\t\ticon = %s\n"
        "\t\tx = 0\n"
        "\t\ty = 0\n"
        "\t\tdynamic = yes\n"
        "\t\tprerequisite = { focus = %s }\n"
        "\t\tcost = 6\n"
        "\t\tai_will_do = { factor = 1 }\n"
        "\t\tcompletion_reward = {\n%s\n\t\t}\n"
        "\t}\n"
    ) % (fid, icon, gate, body)
    new_blocks.append(blk)

# insert before shared_focus
t = head + "".join(items)
m = re.search(r"(?m)^\tshared_focus = ", t)
t = t[:m.start()] + "".join(new_blocks) + "\n" + t[m.start():]

# ---------- relayout all Qing focuses into themed branches ----------
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]
info, order = {}, []
for b in items:
    m = re.search(r"(?m)^\t\tid = ([A-Za-z0-9_]+)", b)
    if not m:
        continue
    fid = m.group(1)
    pre = re.findall(r"prerequisite = \{ focus = ([A-Za-z0-9_]+) \}", b[: b.find("completion_reward")])
    info[fid] = {"pre": pre, "i": len(order)}
    order.append(fid)

qing = [f for f in order if f.startswith(("MAN_qing", "MAN_qm"))]
qset = set(qing)
children = {f: [] for f in qing}
roots = []
for f in qing:
    pre = [p for p in info[f]["pre"] if p in qset]
    if pre:
        children[pre[0]].append(f)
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


# layout each theme band separately: each root = one column, children below
BANDS = {"pol": -26, "mil": 2, "eco": 16}
Y0 = 18
pos = {}
for th, bx in BANDS.items():
    rs = [r for r in roots if theme(r) == th]
    slot = 0
    for r in rs:
        col = bx + slot
        slot += 2
        stack = [(r, 0)]
        while stack:
            f, d = stack.pop()
            pos[f] = (col, Y0 + d)
            for c in children[f]:
                stack.append((c, d + 1))

# reattach band offsets after layout: shift each column so bands don't drift
out = [head]
for f in order:
    b = items[info[f]["i"]]
    if f in pos:
        x, y = pos[f]
        b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
        b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
        b = re.sub(r"(?m)^\t\trelative_position_id = [A-Za-z0-9_]+$\n", "", b, count=1)
    out.append(b)

io.open(TP, "w", encoding="utf-8", newline="\n").write("".join(out))
print("tree qing", len(qing), "placed", len(pos))
