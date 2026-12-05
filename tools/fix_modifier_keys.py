# -*- coding: utf-8 -*-
import glob, io, os, re

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"

# ---------- 1. fix known-bad modifiers ----------
fixes = {
    "cavalry_speed_factor": None,          # drop
    "artillery_attack_factor": "army_attack_factor",
    "air_org_factor": "air_agility_factor",
}
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(p, encoding="utf-8").read()
    orig = t
    # key fixes are handled explicitly elsewhere
    if t != orig:
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("fixed", os.path.basename(p))

# ---------- 2. fix decision triggers ----------
p = os.path.join(MOD, "common", "decisions", "MING_god_decisions.txt")
t = io.open(p, encoding="utf-8").read()
t = re.sub(r"(?<!has_)stability <", "has_stability <", t)
t = re.sub(r"(?<!has_)war_support <", "has_war_support <", t)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("triggers fixed")

# ---------- 3. validate our idea modifiers against vanilla keys ----------
known = set()
for p in glob.glob(os.path.join(GAME, "common", "ideas", "*.txt")) + \
         glob.glob(os.path.join(GAME, "common", "dynamic_modifiers", "*.txt")) + \
         glob.glob(os.path.join(GAME, "common", "country_leader", "*.txt")):
    txt = io.open(p, encoding="utf-8-sig", errors="ignore").read()
    known |= set(re.findall(r"(?m)^\s*([a-z][a-z0-9_]+) = ", txt))

bad = {}
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    txt = io.open(p, encoding="utf-8").read()
    for block in re.finditer(r"modifier = \{([^}]*)\}", txt):
        for k in re.findall(r"(?m)^\s*([a-z][a-z0-9_]+) = ", block.group(1)):
            if k not in known:
                bad.setdefault(k, set()).add(os.path.basename(p))

print("unknown modifier keys:", len(bad))
for k, v in sorted(bad.items()):
    print(" ", k, "->", ",".join(sorted(v))[:80])
