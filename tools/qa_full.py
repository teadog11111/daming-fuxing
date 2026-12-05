# -*- coding: utf-8 -*-
import io, os, re, glob
from collections import defaultdict, Counter

MOD = r"<MOD_DEPLOY_DIR>"
GAME = r"<HOI4_DIR>"
problems = []


def add(p):
    problems.append(p)


def strip_comments(t):
    return "\n".join(l.split("#")[0] for l in t.splitlines())


SPR = set()
for f in glob.glob(os.path.join(GAME, "interface", "**", "*.gfx"), recursive=True) + \
         glob.glob(os.path.join(GAME, "dlc", "**", "*.gfx"), recursive=True):
    try:
        SPR |= set(re.findall(r'name = "([A-Za-z0-9_]+)"', io.open(f, encoding="utf-8-sig", errors="ignore").read()))
    except Exception:
        pass

OURS = lambda x: x.startswith(("MING_", "MAN_qing", "MAN_qm"))

for f in glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True):
    body = strip_comments(io.open(f, encoding="utf-8").read())
    if body.count("{") != body.count("}"):
        add("brace mismatch %s" % os.path.relpath(f, MOD))

trees = {}
for f in glob.glob(os.path.join(MOD, "common", "national_focus", "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    ids = re.findall(r"(?m)^\s*id = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)$", t)
    if len(ids) != len(set(ids)):
        add("duplicate focus ids in %s" % os.path.basename(f))
    idset = set(ids)
    for m in re.finditer(r"focus = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)", t):
        if m.group(1) not in idset:
            add("bad preref %s in %s" % (m.group(1), os.path.basename(f)))
    trees[f] = t

    blocks = re.split(r"(?m)^(?=\s*focus = \{)", t)[1:]
    graph = {}
    order = []
    for b in blocks:
        m = re.search(r"^\s*id = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)$", b, re.M)
        if not m:
            continue
        fid = m.group(1)
        seg = b[: b.find("completion_reward")]
        pre = []
        for pr in re.findall(r"prerequisite = \{ ([^}]*)\}", seg):
            pre += re.findall(r"focus = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)", pr)
        pre = [p for p in pre if p != fid]
        graph[fid] = pre[0] if pre else None
        order.append(fid)
    for start in order:
        seen = set()
        cur = start
        while cur and cur in graph:
            if cur in seen:
                add("cycle at %s in %s" % (cur, os.path.basename(f)))
                break
            seen.add(cur)
            cur = graph[cur]

    for m in re.finditer(r"mutually_exclusive = \{([^}]*)\}", t):
        for x in re.findall(r"focus = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)", m.group(1)):
            if x not in idset:
                add("bad mutually_exclusive %s in %s" % (x, os.path.basename(f)))

# positions: flag duplicates that involve our nodes
for f, t in trees.items():
    blocks = re.split(r"(?m)^(?=\s*focus = \{)", t)[1:]
    owner = {}
    for b in blocks:
        m = re.search(r"^\s*id = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)$", b, re.M)
        if not m:
            continue
        cm = re.search(r"(?m)^\t+x = (-?\d+)\n\s*y = (-?\d+)\s*$", b)
        if cm:
            owner.setdefault((cm.group(1), cm.group(2)), []).append(m.group(1))
    for k, v in owner.items():
        if len(v) > 1 and any(OURS(x) for x in v):
            add("coord clash %s: %s" % (k, v))

ev_ids = []
for f in glob.glob(os.path.join(MOD, "events", "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    ev_ids += re.findall(r"(?m)^\tid = MING\.(\d+)", t)
if len(ev_ids) != len(set(ev_ids)):
    dup = [k for k, v in Counter(ev_ids).items() if v > 1]
    add("duplicate event ids: %s" % dup[:5])

evset = set(ev_ids)
for f in glob.glob(os.path.join(MOD, "events", "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    for pic in re.findall(r"picture = (GFX_[A-Za-z0-9_]+)", t):
        if pic not in SPR:
            add("missing event picture %s" % pic)

dec_files = glob.glob(os.path.join(MOD, "common", "decisions", "*.txt"))
dec_ids = []
for f in dec_files:
    t = io.open(f, encoding="utf-8").read()
    dec_ids += re.findall(r"(?m)^\t(MING_[A-Za-z0-9_]+) = \{", t)
    for ic in re.findall(r"icon = (GFX_[A-Za-z0-9_]+)", t):
        if ic not in SPR:
            add("missing decision icon %s in %s" % (ic, os.path.basename(f)))
if len(dec_ids) != len(set(dec_ids)):
    dup = [k for k, v in Counter(dec_ids).items() if v > 1]
    add("duplicate decision ids: %s" % dup[:5])
for f in dec_files:
    for e in re.findall(r"country_event = MING\.(\d+)", io.open(f, encoding="utf-8").read()):
        if e not in evset:
            add("decision calls missing event MING.%s" % e)

idea_ids = []
for f in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    idea_ids += re.findall(r"(?m)^\s*((?:MING_|CHI_)[A-Za-z0-9_]+) = \{", t)
    for p in re.findall(r"picture = ([A-Za-z0-9_]+)", t):
        if "GFX_idea_" + p not in SPR:
            add("missing idea picture %s" % p)
if len(idea_ids) != len(set(idea_ids)):
    dup = [k for k, v in Counter(idea_ids).items() if v > 1]
    add("duplicate idea ids: %s" % dup[:5])

loc = {}
dups = []
for f in glob.glob(os.path.join(MOD, "localisation", "simp_chinese", "*.yml")):
    for k, v in re.findall(r'^\s*([A-Za-z0-9_]+):\s*"(.*)"$', io.open(f, encoding="utf-8-sig").read(), re.M):
        if k.endswith("_normal") or k.endswith("_ancient"):
            continue
        if k in loc:
            dups.append(k)
        loc.setdefault(k, v)
if dups:
    add("duplicate loc keys: %s" % sorted(set(dups))[:10])

for f, t in trees.items():
    for fid in re.findall(r"(?m)^\s*id = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)$", t):
        if not OURS(fid):
            continue
        if fid not in loc:
            add("missing loc title %s" % fid)
        if (fid + "_desc") not in loc:
            add("missing loc desc %s" % fid)

for n in sorted(set(ev_ids), key=int):
    for suf in ("t", "d", "a"):
        if not any(k.startswith("MING_%d_" % int(n)) and k.endswith("_" + suf) for k in loc):
            add("missing event loc MING_%d_%s" % (int(n), suf))

for did in dec_ids:
    if did not in loc:
        add("missing decision loc %s" % did)

for iid in idea_ids:
    if iid not in loc:
        add("missing idea loc %s" % iid)

sl = os.path.join(MOD, "common", "scripted_localisation", "MING_ancient_loc.txt")
if os.path.exists(sl):
    t = io.open(sl, encoding="utf-8").read()
    names = re.findall(r"name = ([A-Za-z0-9_]+)", t)
    miss = [n for n in names if n not in loc]
    if miss:
        add("scripted loc without loc key: %s" % miss[:5])

all_text = []
for f in glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True):
    all_text.append(io.open(f, encoding="utf-8").read())
blob = "\n".join(all_text)
set_vars = set(re.findall(r"set_variable = \{ ([A-Za-z0-9_]+) = ", blob))
used_vars = set(re.findall(r"(?:add_to_variable|subtract_from_variable) = \{ ([A-Za-z0-9_]+) = ", blob))
used_vars |= set(re.findall(r"check_variable = \{ var = ([A-Za-z0-9_]+)", blob))
uninit = sorted(v for v in used_vars if v not in set_vars and v != "MING_mandate")
if uninit:
    add("variables used but never set: %s" % uninit[:10])

for f in glob.glob(os.path.join(MOD, "common", "on_actions", "*.txt")):
    t = strip_comments(io.open(f, encoding="utf-8").read())
    if t.count("{") != t.count("}"):
        add("on_actions brace mismatch")

print("focus ids:", sum(len(re.findall(r"(?m)^\s*id = (MAN_[A-Za-z0-9_]+|MING_[A-Za-z0-9_]+)$", t)) for t in trees.values()))
print("events:", len(evset), "decisions:", len(dec_ids), "ideas:", len(idea_ids), "loc keys:", len(loc))
print("PROBLEMS:", len(problems))
for p in problems[:40]:
    print(" -", p)
