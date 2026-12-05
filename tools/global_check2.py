# -*- coding: utf-8 -*-
import io, os, re, glob, hashlib

MOD = r"<WORKSPACE>\ming-mod"
PUB = r"<MOD_DEPLOY_DIR>"
DOC = r"<USERPROFILE>\Documents\Paradox Interactive\Hearts of Iron IV\mod\1145"
GAME = r"<HOI4_DIR>"

problems = []


def fail(m):
    problems.append(m)


def read(p, enc="utf-8"):
    return io.open(p, encoding=enc, errors="ignore").read()


# ---------- encodings ----------
for p in glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True):
    raw = open(p, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf") and os.sep + "localisation" + os.sep not in p:
        fail("BOM in script: %s" % os.path.relpath(p, MOD))
for p in glob.glob(os.path.join(MOD, "localisation", "**", "*.yml"), recursive=True):
    if not open(p, "rb").read().startswith(b"\xef\xbb\xbf"):
        fail("loc without BOM: %s" % os.path.relpath(p, MOD))

# ---------- focus trees ----------
focus = {}
treefiles = [p for p in glob.glob(os.path.join(MOD, "common", "national_focus", "*.txt")) if not p.endswith("_TSR.txt")]
for p in treefiles:
    t = read(p)
    fn = os.path.basename(p)
    if t.count("{") != t.count("}"):
        fail("brace mismatch %s" % fn)
    blocks = re.split(r"(?m)^\tfocus = \{", t)[1:]
    raw = {}
    for b in blocks:
        m = re.search(r"id = ([A-Za-z0-9_]+)", b)
        if not m:
            continue
        fid = m.group(1)
        mx = re.search(r"(?m)^\t\tx = (-?\d+)$", b)
        my = re.search(r"(?m)^\t\ty = (-?\d+)$", b)
        rel = re.search(r"(?m)^\t\trelative_position_id = ([A-Za-z0-9_]+)$", b)
        pre = [x for p2 in re.findall(r"prerequisite = \{([^}]*)\}", b) for x in re.findall(r"focus = ([A-Za-z0-9_]+)", p2)]
        ex = [x for e in re.findall(r"mutually_exclusive = \{([^}]*)\}", b) for x in re.findall(r"focus = ([A-Za-z0-9_]+)", e)]
        icon = re.search(r"icon = (GFX_[A-Za-z0-9_]+)", b)
        raw[fid] = {"file": fn, "pre": pre, "ex": ex, "icon": icon.group(1) if icon else None,
                    "x": int(mx.group(1)) if mx else 0, "y": int(my.group(1)) if my else 0,
                    "rel": rel.group(1) if rel else None}
    # absolute coordinates
    memo = {}

    def ab(f, g=0):
        if f in memo:
            return memo[f]
        d = raw[f]
        if d["rel"] and d["rel"] in raw and g < 20:
            px, py = ab(d["rel"], g + 1)
            r = (px + d["x"], py + d["y"])
        else:
            r = (d["x"], d["y"])
        memo[f] = r
        return r

    pos = {}
    for f in raw:
        k = ab(f)
        pos.setdefault(k, []).append(f)
    for k, v in pos.items():
        if len(v) > 1:
            fail("coord clash %s %s: %s" % (k, fn, v[:3]))
    for f, d in raw.items():
        if f in focus:
            fail("duplicate focus id %s" % f)
        focus[f] = d

for f, d in focus.items():
    for p2 in d["pre"] + d["ex"]:
        if p2 not in focus:
            fail("focus %s -> missing %s" % (f, p2))
    if not d["icon"]:
        fail("focus %s no icon" % f)

# cycles
color = {f: 0 for f in focus}


def dfs(f, st):
    color[f] = 1
    for p2 in focus[f]["pre"]:
        if p2 not in color:
            continue
        if color[p2] == 1:
            fail("focus cycle %s" % " -> ".join(st + [p2]))
            return
        if color[p2] == 0:
            dfs(p2, st + [p2])
    color[f] = 2


for f in focus:
    if color[f] == 0:
        dfs(f, [f])

# ---------- decisions / categories ----------
cats = set()
for p in glob.glob(os.path.join(MOD, "common", "decisions", "categories", "*.txt")):
    cats |= set(re.findall(r"(?m)^([A-Za-z0-9_]+) = \{", read(p)))
dec = []
for p in glob.glob(os.path.join(MOD, "common", "decisions", "*.txt")):
    t = read(p)
    fn = os.path.basename(p)
    if t.count("{") != t.count("}"):
        fail("brace mismatch %s" % fn)
    cm = re.search(r"(?m)^([A-Za-z0-9_]+) = \{", t)
    if cm and cm.group(1) not in cats:
        fail("%s undefined category %s" % (fn, cm.group(1)))
    dec += re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", t)
    for g in re.findall(r"has_completed_focus = ([A-Za-z0-9_]+)", t):
        if g not in focus:
            fail("%s gate missing focus %s" % (fn, g))
if len(set(dec)) != len(dec):
    fail("duplicate decisions")

# ---------- ideas (mod + vanilla) ----------
idea = set()
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")) + glob.glob(os.path.join(GAME, "common", "ideas", "*.txt")):
    idea |= set(re.findall(r"(?m)^\s*([A-Za-z0-9_]+) = \{", read(p, "utf-8-sig")))

# ---------- events ----------
ev = []
for p in glob.glob(os.path.join(MOD, "events", "*.txt")):
    t = read(p)
    if t.count("{") != t.count("}"):
        fail("brace mismatch event %s" % os.path.basename(p))
    ev += re.findall(r"(?m)^\tid = ([A-Za-z0-9_.]+)$", t)
if len(set(ev)) != len(ev):
    dup = sorted({e for e in ev if ev.count(e) > 1})
    fail("duplicate event defs %s" % dup[:5])

# ---------- references ----------
allt = ""
for p in glob.glob(os.path.join(MOD, "common", "**", "*.txt"), recursive=True) + glob.glob(os.path.join(MOD, "events", "*.txt")):
    allt += read(p)
for tgt in re.findall(r"complete_national_focus = ([A-Za-z0-9_]+)", allt):
    if tgt not in focus:
        fail("complete_national_focus missing %s" % tgt)
for tgt in re.findall(r"has_completed_focus = ([A-Za-z0-9_]+)", allt):
    if tgt not in focus and not tgt.startswith("MAN_tsr_"):
        fail("has_completed_focus missing %s" % tgt)
for tgt in re.findall(r"add_ideas = ([A-Za-z0-9_]+)", allt):
    if tgt not in idea:
        fail("add_ideas missing %s" % tgt)
for tgt in re.findall(r"(?:country_event|news_event) = \{ id = ([A-Za-z0-9_.]+)", allt):
    if tgt not in ev and not tgt.startswith(("wtt_", "tsr_")):
        fail("event missing %s" % tgt)

# ---------- loc ----------
loc = {"zh": {}, "en": {}}
for lang, sub in (("zh", "simp_chinese"), ("en", "english")):
    for p in glob.glob(os.path.join(MOD, "localisation", sub, "*.yml")):
        for line in io.open(p, encoding="utf-8-sig", errors="ignore"):
            m = re.match(r'\s*([A-Za-z0-9_]+):\s*"(.*)"', line)
            if m:
                if m.group(1) in loc[lang]:
                    fail("dup loc %s" % m.group(1))
                loc[lang][m.group(1)] = m.group(2)
game_loc = set()
for _p in glob.glob(os.path.join(GAME, 'localisation', 'simp_chinese', '*.yml')):
    game_loc |= set(re.findall(r'(?m)^\s*([A-Za-z0-9_.]+):', io.open(_p, encoding='utf-8-sig', errors='ignore').read()))
for k in loc["zh"]:
    if k not in loc["en"]:
        fail("loc en missing %s" % k)
for k in loc["en"]:
    if k not in loc["zh"]:
        fail("loc zh missing %s" % k)
for f in focus:
    if f not in loc["zh"] and f not in game_loc:
        fail("focus loc missing %s" % f)
for d in dec:
    if d not in loc["zh"]:
        fail("decision loc missing %s" % d)

# ---------- sprites ----------
SPR = set()
for _root in (GAME, MOD):
    for p in glob.glob(os.path.join(_root, "interface", "**", "*.gfx"), recursive=True):
        SPR |= set(re.findall(r'name = "([A-Za-z0-9_]+)"', read(p, "utf-8-sig")))
for f, d in focus.items():
    if d["icon"] and d["icon"] not in SPR:
        fail("focus %s icon undefined %s" % (f, d["icon"]))

# ---------- sync ----------
def th(root):
    h = hashlib.md5()
    for p in sorted(glob.glob(os.path.join(root, "**", "*"), recursive=True)):
        if os.path.isfile(p):
            h.update(os.path.relpath(p, root).encode("utf-8", "ignore"))
            h.update(open(p, "rb").read())
    return h.hexdigest()


hw, hp, hd = th(MOD), th(PUB), th(DOC)
if hw != hp:
    fail("workspace != Public")
if hw != hd:
    fail("workspace != Documents")

print("focus", len(focus), "decisions", len(dec), "ideas", len(idea), "events", len(set(ev)),
      "loc", len(loc["zh"]), "problems", len(problems))
for p in problems[:40]:
    print(" -", p)
