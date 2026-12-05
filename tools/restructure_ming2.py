# -*- coding: utf-8 -*-
import io, os, re, glob, shutil

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
DP = os.path.join(MOD, "common", "decisions", "MING_minor_decisions.txt")
BACKUP = r"<WORKSPACE>\build\art\MING_backup.txt"

# restore the full 156-focus tree
shutil.copyfile(BACKUP, TP)
# drop previous conversion artefacts
for p in (DP,
          os.path.join(MOD, "common", "decisions", "categories", "MING_minor_categories.txt"),
          os.path.join(MOD, "localisation", "simp_chinese", "MING_minor_l_simp_chinese.yml"),
          os.path.join(MOD, "localisation", "english", "MING_minor_l_english.yml")):
    if os.path.exists(p):
        os.remove(p)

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
    exl = []
    for e in re.findall(r"mutually_exclusive = \{([^}]*)\}", b):
        exl += re.findall(r"focus = ([A-Za-z0-9_]+)", e)
    info[fid] = {"i": i, "pre": pre, "ex": exl, "block": b}
    order.append(fid)

mset = set(order)
children = {f: [g for g in order if f in info[g]["pre"]] for f in order}
mutex = set()
for f in order:
    if info[f]["ex"]:
        mutex.add(f)
        mutex.update(info[f]["ex"])

depth = {}


def dep(f):
    if f in depth:
        return depth[f]
    ps = [p for p in info[f]["pre"] if p in mset]
    d = 0 if not ps else max(dep(p) for p in ps) + 1
    depth[f] = d
    return d


for f in order:
    dep(f)

leaves = [f for f in order if not children[f] and f not in mutex and depth[f] >= 1]
leaves.sort(key=lambda f: (-depth[f], order.index(f)))
conv = leaves[:40]
convset = set(conv)
kept = [f for f in order if f not in convset]
ks = set(kept)
print("leaves", len(leaves), "convert", len(conv), "keep", len(kept))


def gate_of(f, guard=0):
    for p in info[f]["pre"]:
        if p in ks:
            return p
    for p in info[f]["pre"]:
        if p in mset and guard < 30:
            g = gate_of(p, guard + 1)
            if g:
                return g
    return kept[0]


zh_loc, en_loc = {}, {}
for f in glob.glob(os.path.join(MOD, "localisation", "simp_chinese", "*.yml")):
    for line in io.open(f, encoding="utf-8-sig", errors="ignore"):
        m = re.match(r"\s*(MING_[A-Za-z0-9_]+):\s*\"(.*)\"", line)
        if m:
            zh_loc.setdefault(m.group(1), m.group(2))
for f in glob.glob(os.path.join(MOD, "localisation", "english", "*.yml")):
    for line in io.open(f, encoding="utf-8-sig", errors="ignore"):
        m = re.match(r"\s*(MING_[A-Za-z0-9_]+):\s*\"(.*)\"", line)
        if m:
            en_loc.setdefault(m.group(1), m.group(2))


def body_of(b):
    i = b.find("completion_reward = {")
    if i < 0:
        return ""
    j = b.find("{", i)
    d = 0
    for k in range(j, len(b)):
        if b[k] == "{":
            d += 1
        elif b[k] == "}":
            d -= 1
            if d == 0:
                return b[j + 1:k]
    return ""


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


cats = {"mil": [], "pol": [], "eco": []}
zh_out = ["l_simp_chinese:"]
en_out = ["l_english:"]
for th, cn, en in (("mil", "军事国策", "Military Policy"), ("pol", "政治国策", "Political Policy"), ("eco", "经济国策", "Economic Policy")):
    zh_out.append(' MING_%s_dec_cat: "%s"' % (th, cn))
    en_out.append(' MING_%s_dec_cat: "%s"' % (th, en))

for n, f in enumerate(conv, 1):
    th = theme(f)
    di = "MING_md_%02d" % n
    gate = gate_of(f)
    lines = [ln.strip() for ln in body_of(info[f]["block"]).split("\n") if ln.strip()]
    blk = ["\t%s = {" % di, "\t\ticon = GFX_decision_generic_political_discourse", "\t\tcost = 25",
           "\t\tavailable = { has_completed_focus = %s NOT = { has_country_flag = %s_done } }" % (gate, di),
           "\t\tcomplete_effect = {", "\t\t\tset_country_flag = %s_done" % di]
    blk += ["\t\t\t" + ln for ln in lines]
    blk += ["\t\t}", "\t\tai_will_do = { factor = 0 }", "\t}"]
    cats[th].append("\n".join(blk))
    zh_out += [' %s: "%s·实行"' % (di, zh_loc.get(f, "国策")), ' %s_desc: "完成前置国策后，可以决议形式推行此策。"' % di]
    en_out += [' %s: "%s (Implement)"' % (di, en_loc.get(f, "Policy")), ' %s_desc: "Available after its prerequisite focus."' % di]

out = []
for th in ("mil", "pol", "eco"):
    out.append("MING_%s_dec_cat = {\n%s\n}" % (th, "\n".join(cats[th])))
io.open(DP, "w", encoding="utf-8", newline="\n").write("\n\n".join(out) + "\n")
io.open(os.path.join(MOD, "common", "decisions", "categories", "MING_minor_categories.txt"), "w", encoding="utf-8", newline="\n").write(
    "MING_mil_dec_cat = {\n\ticon = GFX_decision_generic_army_support\n\tallowed = { tag = CHI }\n\tvisible = { has_country_flag = MING_restored }\n}\n"
    "MING_pol_dec_cat = {\n\ticon = GFX_decision_generic_political_discourse\n\tallowed = { tag = CHI }\n\tvisible = { has_country_flag = MING_restored }\n}\n"
    "MING_eco_dec_cat = {\n\ticon = GFX_decision_generic_industry_support\n\tallowed = { tag = CHI }\n\tvisible = { has_country_flag = MING_restored }\n}\n")
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_minor_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(zh_out) + "\n")
io.open(os.path.join(MOD, "localisation", "english", "MING_minor_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(en_out) + "\n")

# relayout
children = {f: [] for f in kept}
roots = []
for f in kept:
    ps = [p for p in info[f]["pre"] if p in ks]
    if ps:
        children[ps[0]].append(f)
    else:
        roots.append(f)

zones = {"pol": 0, "mil": 34, "eco": 68}
pos = {}
slot = [0]


def assign(f, d, zx):
    kids = [k for k in children[f] if k not in pos]
    if not kids:
        c = zx + slot[0]
        slot[0] += 1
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
for f in kept:
    b = info[f]["block"]
    x, y = pos[f]
    b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
    b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
    new.append(b)

res = (head + "".join(new)).rstrip()
if res.count("{") > res.count("}"):
    res += "\n" + "}" * (res.count("{") - res.count("}")) + "\n"
io.open(TP, "w", encoding="utf-8", newline="\n").write(res + "\n")
print("kept", len(kept), "roots", len(roots), "braces", res.count("{"), res.count("}"))
