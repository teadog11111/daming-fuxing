# -*- coding: utf-8 -*-
"""Full static scan of the mod."""
import glob, io, os, re

MOD = r"<WORKSPACE>\ming-mod"
GAME = r"<HOI4_DIR>"
problems = []
notes = []


def read(p):
    return io.open(p, encoding="utf-8", errors="ignore").read()


def add(msg):
    problems.append(msg)


# ---------------- encodings / braces ----------------
for p in glob.glob(MOD + r"\**\*.txt", recursive=True):
    raw = open(p, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        add("BOM in script: " + os.path.relpath(p, MOD))
    t = read(p)
    if t.count("{") != t.count("}"):
        add("brace mismatch: %s (%d vs %d)" % (os.path.relpath(p, MOD), t.count("{"), t.count("}")))

# ---------------- vanilla whitelists ----------------
vanilla_effects = set()
vanilla_triggers = set()
for p in glob.glob(GAME + r"\common\national_focus\*.txt") + glob.glob(GAME + r"\events\*.txt") + \
         glob.glob(GAME + r"\common\decisions\*.txt"):
    t = read(p)
    vanilla_effects |= set(re.findall(r"(?m)^\s*([a-z][a-z0-9_]+)\s*=", t))
    vanilla_triggers |= vanilla_effects
# add known custom names used by us
custom_ok = {"MING_god_awaken", "MING_apply_god", "MING_god_level"}

# ---------------- focus trees ----------------
focus = {}
tree_files = [p for p in glob.glob(MOD + r"\common\national_focus\*.txt") if not p.endswith("_TSR.txt")]
for p in tree_files:
    fn = os.path.basename(p)
    t = read(p)
    for b in re.split(r"(?m)^(?=\tfocus = \{)", t)[1:]:
        m = re.search(r"id = ([A-Za-z0-9_]+)", b)
        if not m:
            continue
        fid = m.group(1)
        pre = [x for q in re.findall(r"prerequisite = \{([^}]*)\}", b) for x in re.findall(r"focus = ([A-Za-z0-9_]+)", q)]
        ex = [x for q in re.findall(r"mutually_exclusive = \{([^}]*)\}", b) for x in re.findall(r"focus = ([A-Za-z0-9_]+)", q)]
        icon = re.search(r"icon = (GFX_[A-Za-z0-9_]+)", b)
        cost = re.search(r"(?m)^\t\tcost = (\d+)", b)
        if fid in focus:
            add("duplicate focus id " + fid)
        focus[fid] = {"file": fn, "pre": pre, "ex": ex, "icon": icon.group(1) if icon else None,
                      "cost": int(cost.group(1)) if cost else None, "block": b}

for fid, d in focus.items():
    for p2 in d["pre"] + d["ex"]:
        if p2 not in focus:
            add("focus %s references missing %s" % (fid, p2))
    if not d["icon"]:
        add("focus %s missing icon" % fid)
    if d["cost"] is None:
        add("focus %s missing cost" % fid)

# cycles
color = {f: 0 for f in focus}


def dfs(f, st):
    color[f] = 1
    for p2 in focus[f]["pre"]:
        if p2 not in color:
            continue
        if color[p2] == 1:
            add("focus cycle: " + " -> ".join(st + [p2]))
            return
        if color[p2] == 0:
            dfs(p2, st + [p2])
    color[f] = 2


for f in focus:
    if color[f] == 0:
        dfs(f, [f])

# absolute coordinates per tree
for p in tree_files:
    t = read(p)
    raw = {}
    for b in re.split(r"(?m)^(?=\tfocus = \{)", t)[1:]:
        m = re.search(r"id = ([A-Za-z0-9_]+)", b)
        mx = re.search(r"(?m)^\t\tx = (-?\d+)$", b)
        my = re.search(r"(?m)^\t\ty = (-?\d+)$", b)
        rel = re.search(r"(?m)^\t\trelative_position_id = ([A-Za-z0-9_]+)$", b)
        if m:
            raw[m.group(1)] = (int(mx.group(1)) if mx else 0, int(my.group(1)) if my else 0,
                               rel.group(1) if rel else None)
    memo = {}

    def ab(f, g=0):
        if f in memo:
            return memo[f]
        x, y, r = raw[f]
        if r and r in raw and g < 20:
            px, py = ab(r, g + 1)
            v = (px + x, py + y)
        else:
            v = (x, y)
        memo[f] = v
        return v
    pos = {}
    for f in raw:
        pos.setdefault(ab(f), []).append(f)
    for k, v in pos.items():
        if len(v) > 1:
            add("coord clash %s in %s: %s" % (k, os.path.basename(p), v[:3]))

# ---------------- state ids / country tags ----------------
states = set()
for p in glob.glob(GAME + r"\history\states\*.txt"):
    m = re.search(r"id\s*=\s*(\d+)", read(p))
    if m:
        states.add(int(m.group(1)))
tags = set()
for p in glob.glob(GAME + r"\common\countries\*.txt") + glob.glob(GAME + r"\dlc\**\common\countries\*.txt", recursive=True):
    tags |= set(re.findall(r"(?m)^([A-Z]{3})\s*=\s*\{", read(p)))

alltxt = ""
for p in glob.glob(MOD + r"\common\**\*.txt", recursive=True) + glob.glob(MOD + r"\events\*.txt") + \
         glob.glob(MOD + r"\history\**\*.txt", recursive=True):
    alltxt += read(p) + "\n"

for sid in set(int(x) for x in re.findall(r"add_state_claim = (\d+)", alltxt)) | \
           set(int(x) for x in re.findall(r"add_state_core = (\d+)", alltxt)) | \
           set(int(x) for x in re.findall(r"transfer_state = (\d+)", alltxt)) | \
           set(int(x) for x in re.findall(r"controls_state = (\d+)", alltxt)):
    if sid not in states:
        add("unknown state id %d" % sid)

for tag in set(re.findall(r"country_exists = ([A-Z]{3})(?![A-Z])", alltxt)) | \
           set(re.findall(r"target = ([A-Z]{3})(?![A-Z])", alltxt)) | \
           set(re.findall(r"puppet = ([A-Z]{3})(?![A-Z])", alltxt)) | \
           set(re.findall(r"end_puppet = ([A-Z]{3})(?![A-Z])", alltxt)) | \
           set(re.findall(r"release_puppet = ([A-Z]{3})(?![A-Z])", alltxt)):
    if tag in ("ROOT", "PREV", "FROM", "THIS", "OVERLORD", "CONTROLLER", "OWNER"):
        continue
    if tag not in tags:
        add("unknown country tag " + tag)

# ---------------- decisions ----------------
cats = set()
for p in glob.glob(MOD + r"\common\decisions\categories\*.txt"):
    cats |= set(re.findall(r"(?m)^([A-Za-z0-9_]+) = \{", read(p)))
decisions = set()
for p in glob.glob(MOD + r"\common\decisions\*.txt"):
    t = read(p)
    fn = os.path.basename(p)
    first = re.search(r"(?m)^([A-Za-z0-9_]+) = \{", t)
    if not first:
        add("decision file without category " + fn)
    elif first.group(1) not in cats:
        add("undefined decision category %s in %s" % (first.group(1), fn))
    decisions |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", t))

# ---------------- ideas ----------------
ideas = set()
for p in glob.glob(MOD + r"\common\ideas\*.txt") + glob.glob(GAME + r"\common\ideas\*.txt") + \
         glob.glob(GAME + r"\dlc\**\common\ideas\*.txt", recursive=True) + \
         glob.glob(GAME + r"\common\laws\*.txt"):
    ideas |= set(re.findall(r"(?m)^\s*([A-Za-z0-9_]+) = \{", read(p)))

# ---------------- sprites ----------------
sprites = set()
textures = {}
for p in glob.glob(GAME + r"\interface\**\*.gfx", recursive=True) + glob.glob(MOD + r"\interface\*.gfx"):
    t = read(p)
    for m in re.finditer(r'name = "([A-Za-z0-9_]+)"[\s\S]{0,90}?texturefile = "([^"]+)"', t):
        sprites.add(m.group(1))
        textures[m.group(1)] = m.group(2)

for f, d in focus.items():
    if d["icon"] and d["icon"] not in sprites:
        add("focus %s uses undefined sprite %s" % (f, d["icon"]))
for p in glob.glob(MOD + r"\common\decisions\*.txt"):
    for icon in re.findall(r"icon = (GFX_[A-Za-z0-9_]+)", read(p)):
        if icon not in sprites:
            add("decision sprite missing " + icon)

# textures for sprites used by our content
used = set(d["icon"] for d in focus.values() if d["icon"])
for p in glob.glob(MOD + r"\common\decisions\*.txt"):
    used |= set(re.findall(r"icon = (GFX_[A-Za-z0-9_]+)", read(p)))
for sp in used:
    tex = textures.get(sp)
    if not tex:
        continue
    if not os.path.exists(os.path.join(GAME, tex.replace("/", os.sep))) and \
       not os.path.exists(os.path.join(MOD, tex.replace("/", os.sep))):
        add("missing texture for sprite %s: %s" % (sp, tex))

# ---------------- events ----------------
ev = set()
for p in glob.glob(MOD + r"\events\*.txt"):
    t = read(p)
    for eid in re.findall(r"(?m)^\tid = ([A-Za-z0-9_.]+)$", t):
        if eid in ev:
            add("duplicate event id " + eid)
        ev.add(eid)
    for pic in re.findall(r"picture = (GFX_[A-Za-z0-9_]+)", t):
        if pic not in sprites:
            add("event picture missing " + pic)
for ref in re.findall(r"(?:country_event|news_event) = \{ id = ([A-Za-z0-9_.]+)", alltxt):
    if ref not in ev and not ref.startswith(("wtt_", "tsr_", "news.")):
        add("missing event " + ref)

# ---------------- refs ----------------
for tgt in re.findall(r"complete_national_focus = ([A-Za-z0-9_]+)", alltxt):
    if tgt not in focus:
        add("complete_national_focus missing " + tgt)
for tgt in re.findall(r"has_completed_focus = ([A-Za-z0-9_]+)", alltxt):
    if tgt not in focus and not tgt.startswith("MAN_tsr_"):
        add("has_completed_focus missing " + tgt)
for idea in re.findall(r"add_ideas = ([A-Za-z0-9_]+)", alltxt):
    if idea not in ideas:
        add("add_ideas missing " + idea)
for idea in re.findall(r"add_timed_idea = \{ idea = ([A-Za-z0-9_]+)", alltxt):
    if idea not in ideas:
        add("add_timed_idea missing " + idea)
for tech in re.findall(r"set_technology = \{ ([A-Za-z0-9_]+)", alltxt):
    techs = set()
    for p in glob.glob(MOD + r"\common\technologies\*.txt") + glob.glob(GAME + r"\common\technologies\*.txt"):
        techs |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
    if tech not in techs:
        add("set_technology missing " + tech)

# ---------------- units / oob / equipment ----------------
units = set()
for p in glob.glob(MOD + r"\common\units\*.txt") + glob.glob(GAME + r"\common\units\*.txt"):
    units |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
equips = set()
for p in glob.glob(MOD + r"\common\units\equipment\*.txt") + glob.glob(GAME + r"\common\units\equipment\*.txt"):
    equips |= set(re.findall(r"(?m)^\t([a-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\history\units\*.txt"):
    t = read(p)
    for u in set(re.findall(r"(?m)^\t\t([A-Za-z0-9_]+) = \{ x", t)):
        if u not in units:
            add("OOB %s uses missing unit %s" % (os.path.basename(p), u))
    for e in re.findall(r"need = \{\s*([a-z_]+) =", t):
        pass
for p in glob.glob(MOD + r"\common\units\*.txt"):
    for e in re.findall(r"need = \{\s*([a-z0-9_]+) =", read(p)):
        if e not in equips:
            add("unit needs missing equipment " + e)
for p in glob.glob(MOD + r"\common\technologies\*.txt"):
    for u in re.findall(r"(?m)^\t\t([A-Za-z0-9_]+)$", read(p)):
        if u not in units:
            add("enable_subunits missing unit " + u)

# ---------------- loc ----------------
loc = {"zh": {}, "en": {}}
for lang, sub in (("zh", "simp_chinese"), ("en", "english")):
    for p in glob.glob(os.path.join(MOD, "localisation", sub, "*.yml")):
        for line in io.open(p, encoding="utf-8-sig", errors="ignore"):
            m = re.match(r'\s*([A-Za-z0-9_.]+):\s*"(.*)"', line)
            if m:
                if m.group(1) in loc[lang]:
                    add("duplicate loc key " + m.group(1))
                loc[lang][m.group(1)] = m.group(2)
for k in loc["zh"]:
    if k not in loc["en"]:
        add("loc missing en: " + k)
for k in loc["en"]:
    if k not in loc["zh"]:
        add("loc missing zh: " + k)

print("focus", len(focus), "decisions", len(decisions), "ideas", len(ideas), "events", len(ev),
      "states", len(states), "tags", len(tags), "sprites", len(sprites))
print("PROBLEMS", len(problems))
for p in problems[:60]:
    print(" -", p)
