# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()

ADD = {
    "MING_shenjiying": ["add_army_experience = 25"],
    "MING_terracotta_legion": ["add_army_experience = 25"],
    "MING_heavenly_soldiers": ["add_army_experience = 25"],
    "MING_grand_review": ["add_army_experience = 50"],
    "MING_nine_borders": ["add_army_experience = 25"],
    "MING_treasure_fleet": ["add_navy_experience = 25"],
    "MING_open_seas": ["add_navy_experience = 15"],
    "MING_submarines": ["add_navy_experience = 25"],
    "MING_carrier": ["add_navy_experience = 25"],
    "MING_marines": ["add_navy_experience = 15"],
    "MING_star_fleet": ["add_navy_experience = 50"],
    "MING_air_academy": ["add_air_experience = 25"],
    "MING_divine_flyers": ["add_air_experience = 25"],
    "MING_sky_fleet": ["add_air_experience = 25"],
    "MING_strategic_bombing": ["add_air_experience = 30"],
    "MING_air_superiority": ["add_air_experience = 30"],
    "MING_jet_program": ["add_air_experience = 50"],
    "MING_air_industry": ["add_air_experience = 25"],
    "MING_soviet_pact": ["add_intel = { target = SOV civilian_intel = 10 }", "add_political_power = 50"],
    "MING_american_aid": ["add_intel = { target = USA civilian_intel = 10 }"],
}


def find_block(s, start):
    d = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return i
    return -1


for fid, lines in ADD.items():
    i = t.find("id = %s" % fid)
    if i < 0:
        print("missing", fid)
        continue
    cr = t.find("completion_reward = {", i)
    b = t.find("{", cr)
    e = find_block(t, b)
    inner = t[b + 1:e]
    add = [ln for ln in lines if ln.split(" =")[0] not in inner]
    if not add:
        continue
    block = inner.rstrip("\n") + "\n" + "\n".join("\t\t\t" + ln for ln in add) + "\n\t\t"
    t = t[:b + 1] + block + t[e:]

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("xp/intel added")
