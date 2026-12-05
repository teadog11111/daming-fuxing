# -*- coding: utf-8 -*-
import io, os, re, glob

MOD = r"<WORKSPACE>\ming-mod"
DEC = os.path.join(MOD, "common", "decisions")

WRAP = {
    "MING_budget_decisions.txt": "MING_budget_cat",
    "MING_court_decisions.txt": "MING_court_cat",
    "MING_fiscal_decisions.txt": "MING_fiscal_cat",
    "MING_qm_decisions.txt": "MING_qm_cat",
}

for fn, cat in WRAP.items():
    p = os.path.join(DEC, fn)
    t = io.open(p, encoding="utf-8").read()
    if re.match(r"\s*%s\s*=\s*\{" % re.escape(cat), t):
        continue
    body = t.strip("\n")
    t = "%s = {\n%s\n}\n" % (cat, body)
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("wrapped", fn)

# fix stale references copied from old focus rewards
p = os.path.join(DEC, "MING_minor_decisions.txt")
t = io.open(p, encoding="utf-8").read()
t = t.replace("military_intel = 20", "").replace("military_intel = 15", "").replace("military_intel = 10", "")
t = re.sub(r"\s*military_intel = \d+", "", t)
t = t.replace("MING_shenji_equipment_1", "infantry_equipment")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("minor decisions cleaned")

# look for modifier-as-effect patterns in decisions
MODS = ("political_power_gain", "army_org_factor", "navy_org_factor", "air_org_factor",
        "research_speed_factor", "production_speed_buildings_factor",
        "production_factory_efficiency_gain_factor", "stability_factor", "war_support_factor")
for f in glob.glob(os.path.join(DEC, "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    hits = [m for m in MODS if re.search(r"(?m)^\s*%s = " % m, t)]
    if hits:
        print("modifier-as-effect in", os.path.basename(f), hits)
