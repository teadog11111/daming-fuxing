# -*- coding: utf-8 -*-
import io, os, re, glob

MOD = r"<WORKSPACE>\ming-mod"
loc = {}
for f in glob.glob(MOD + r"\localisation\simp_chinese\*.yml"):
    t = io.open(f, encoding="utf-8-sig", errors="ignore").read()
    for m in re.finditer(r'(?m)^\s*(MING_[A-Za-z0-9_]+):\s*"([^"]*)"', t):
        loc.setdefault(m.group(1), m.group(2))

t = io.open(MOD + r"\common\national_focus\MING_divine_focus.txt", encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)[1:]
for b in blocks:
    m = re.search(r"(?m)^\t\tid = (MING_[A-Za-z0-9_]+)", b)
    if not m:
        continue
    fid = m.group(1)
    title = loc.get(fid, "?")
    tags = []
    for key, tag in (
        ("add_state_claim", "claim"), ("create_wargoal", "war"), ("puppet", "puppet"),
        ("add_ideas", "idea"), ("add_equipment_to_stockpile", "equip"), ("add_research_slot", "rslot"),
        ("add_tech_bonus", "tech"), ("add_manpower", "man"), ("add_building_construction", "build"),
        ("add_army_experience", "axp"), ("add_navy_experience", "nxp"), ("add_air_experience", "fxp"),
        ("add_political_power", "pp"), ("add_stability", "stab"), ("add_war_support", "ws"),
        ("add_intel", "intel"), ("add_fuel", "fuel"), ("set_variable", "var"), ("add_ships", "ship"),
    ):
        if key in b:
            tags.append(tag)
    print("%-34s %-16s %s" % (fid, title[:16], ",".join(tags) or "-"))
