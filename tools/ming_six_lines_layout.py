# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")

POL = ["MING_divine_blood", "MING_mandate_of_heaven", "MING_divine_theocracy", "MING_enlightened_despotism",
       "MING_purple_star_altar", "MING_cleanse_the_bureaucracy", "MING_restore_exams", "MING_eight_legged_essay",
       "MING_reform_grand_secretariat", "MING_donglin_revival", "MING_restore_princes", "MING_eunuch_purge",
       "MING_psionic_jinyiwei", "MING_dongchang_dreams", "MING_ancient_script", "MING_reform_absolutism",
       "MING_reform_secret_police", "MING_reform_divine_right", "MING_reform_cabinet", "MING_reform_parliament",
       "MING_reform_local_self"]

DIPLO = ["MING_ministry_of_rites", "MING_tributary_reform", "MING_tribute_system", "MING_united_front",
         "MING_soviet_pact", "MING_american_aid", "MING_abolish_treaties", "MING_league_exit",
         "MING_asian_monroe", "MING_world_tribute", "MING_ten_thousand_nations", "MING_war_ministry",
         "MING_logistics", "MING_retake_north", "MING_retake_south", "MING_recover_hongkong",
         "MING_pacific_campaign", "MING_conquer_japan", "MING_world_war", "MING_total_war"]

ECO_TRUNK = ["MING_steel", "MING_railways", "MING_qi_industry", "MING_reform_five_year",
             "MING_reform_great_leap", "MING_reform_world_factory"]
ECO_SCI = ["MING_academy_of_sciences", "MING_yongle_dadian", "MING_tiangong_yuan", "MING_buzhou_mountain",
           "MING_moon_colony", "MING_lunar_calendar", "MING_star_navigation"]
EXP = ["MING_expand_%02d" % i for i in list(range(1, 17)) + list(range(21, 37))]
EXP_BRANCHES = [EXP[0:12], EXP[12:24], EXP[24:36]]

ARMY = ["MING_shenjiying", "MING_terracotta_legion", "MING_heavenly_soldiers", "MING_grand_review",
        "MING_heavenly_army", "MING_divine_artillery", "MING_nine_borders", "MING_weishuo_reform",
        "MING_reform_german_army", "MING_reform_soviet_army", "MING_reform_japanese_army"]

NAVY = ["MING_treasure_fleet", "MING_open_seas", "MING_sea_ban", "MING_second_expedition",
        "MING_southern_sea_route", "MING_star_fleet", "MING_submarines", "MING_carrier",
        "MING_marines", "MING_sea_trade", "MING_open_ports"]

AIR = ["MING_air_academy", "MING_divine_flyers", "MING_sky_fleet", "MING_strategic_bombing",
       "MING_air_superiority", "MING_moon_airbase", "MING_jet_program", "MING_air_industry"]

t = io.open(TP, encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]
info = {}
for i, b in enumerate(items):
    m = re.search(r"id = (MING_[A-Za-z0-9_]+)", b)
    if m:
        info[m.group(1)] = i

parent = {}
pos = {}

ROOT = "MING_divine_blood"


def trunk(ids, x, y0=0):
    prev = None
    for i, f in enumerate(ids):
        if i > 0:
            parent[f] = prev
        pos[f] = (x, y0 + i * 2)
        prev = f


trunk(POL, -44)
trunk(DIPLO, -30, 2)
trunk(ECO_TRUNK, -14, 2)
trunk(ARMY, 14, 2)
trunk(NAVY, 26, 2)
trunk(AIR, 38, 2)

# economy branches
sci_anchor = "MING_qi_industry"
parent[ECO_SCI[0]] = sci_anchor
base_y = pos[sci_anchor][1] + 2
for i, f in enumerate(ECO_SCI):
    pos[f] = (-6, base_y + i * 2)
    if i > 0:
        parent[f] = ECO_SCI[i - 1]

exp_anchor = "MING_reform_world_factory"
exp_y = pos[exp_anchor][1] + 2
for k, br in enumerate(EXP_BRANCHES):
    x = 2 + k * 4
    for i, f in enumerate(br):
        pos[f] = (x, exp_y + i * 2)
        parent[f] = exp_anchor if i == 0 else br[i - 1]

# other lines start from the dynasty root so they are reachable immediately
for f in DIPLO[:1] + ECO_TRUNK[:1] + ARMY[:1] + NAVY[:1] + AIR[:1]:
    parent[f] = ROOT

for f, idx in info.items():
    b = items[idx]
    par = parent.get(f)
    if par:
        if re.search(r"prerequisite = \{[^}]*\}", b):
            b = re.sub(r"prerequisite = \{[^}]*\}", "prerequisite = { focus = %s }" % par, b, count=1)
        else:
            b = b.replace("\t\tcost =", "\t\tprerequisite = { focus = %s }\n\t\tcost =" % par, 1)
    x, y = pos[f]
    b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % x, b, count=1)
    b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
    info[f] = idx
    items[idx] = b

res = (head + "".join(items)).rstrip()
if res.count("{") > res.count("}"):
    res += "\n" + "}" * (res.count("{") - res.count("}")) + "\n"
io.open(TP, "w", encoding="utf-8", newline="\n").write(res + "\n")

print("pol", len(POL), "diplo", len(DIPLO), "eco", len(ECO_TRUNK) + len(ECO_SCI) + len(EXP),
      "army", len(ARMY), "navy", len(NAVY), "air", len(AIR))
