# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")

# node -> parents (empty = root); multiple parents = all required (AND)
G = {
    # ---------------- 政治 ----------------
    "MING_divine_blood": [],
    "MING_mandate_of_heaven": ["MING_divine_blood"],
    "MING_divine_theocracy": ["MING_mandate_of_heaven"],
    "MING_enlightened_despotism": ["MING_divine_theocracy"],
    "MING_purple_star_altar": ["MING_divine_theocracy"],
    "MING_reform_absolutism": ["MING_enlightened_despotism", "MING_purple_star_altar"],
    "MING_reform_divine_right": ["MING_reform_absolutism"],
    "MING_reform_secret_police": ["MING_reform_absolutism", "MING_dongchang_dreams"],
    "MING_cleanse_the_bureaucracy": ["MING_mandate_of_heaven"],
    "MING_restore_exams": ["MING_cleanse_the_bureaucracy"],
    "MING_eight_legged_essay": ["MING_restore_exams"],
    "MING_reform_grand_secretariat": ["MING_eight_legged_essay"],
    "MING_donglin_revival": ["MING_restore_exams"],
    "MING_ancient_script": ["MING_donglin_revival"],
    "MING_restore_princes": ["MING_reform_grand_secretariat"],
    "MING_eunuch_purge": ["MING_mandate_of_heaven"],
    "MING_psionic_jinyiwei": ["MING_eunuch_purge"],
    "MING_dongchang_dreams": ["MING_psionic_jinyiwei"],
    "MING_reform_cabinet": ["MING_reform_grand_secretariat"],
    "MING_reform_parliament": ["MING_reform_cabinet"],
    "MING_reform_local_self": ["MING_reform_parliament"],

    # ---------------- 外交 ----------------
    "MING_ministry_of_rites": ["MING_mandate_of_heaven"],
    "MING_tributary_reform": ["MING_ministry_of_rites"],
    "MING_tribute_system": ["MING_tributary_reform"],
    "MING_world_tribute": ["MING_tribute_system"],
    "MING_ten_thousand_nations": ["MING_world_tribute"],
    "MING_united_front": ["MING_ministry_of_rites"],
    "MING_soviet_pact": ["MING_united_front"],
    "MING_american_aid": ["MING_united_front"],
    "MING_abolish_treaties": ["MING_soviet_pact", "MING_american_aid"],
    "MING_league_exit": ["MING_abolish_treaties"],
    "MING_asian_monroe": ["MING_league_exit"],
    "MING_war_ministry": ["MING_ministry_of_rites"],
    "MING_logistics": ["MING_war_ministry"],
    "MING_retake_north": ["MING_logistics"],
    "MING_retake_south": ["MING_retake_north"],
    "MING_recover_hongkong": ["MING_retake_north"],
    "MING_pacific_campaign": ["MING_retake_south", "MING_recover_hongkong"],
    "MING_conquer_japan": ["MING_pacific_campaign"],
    "MING_world_war": ["MING_conquer_japan"],
    "MING_total_war": ["MING_world_war"],

    # ---------------- 经济 ----------------
    "MING_steel": ["MING_mandate_of_heaven"],
    "MING_railways": ["MING_steel"],
    "MING_qi_industry": ["MING_railways"],
    "MING_reform_five_year": ["MING_qi_industry"],
    "MING_reform_great_leap": ["MING_reform_five_year"],
    "MING_reform_world_factory": ["MING_reform_great_leap"],
    "MING_academy_of_sciences": ["MING_qi_industry"],
    "MING_yongle_dadian": ["MING_academy_of_sciences"],
    "MING_tiangong_yuan": ["MING_yongle_dadian"],
    "MING_buzhou_mountain": ["MING_tiangong_yuan"],
    "MING_moon_colony": ["MING_buzhou_mountain"],
    "MING_lunar_calendar": ["MING_moon_colony"],
    "MING_star_navigation": ["MING_lunar_calendar"],

    # ---------------- 陆军 ----------------
    "MING_shenjiying": ["MING_mandate_of_heaven"],
    "MING_terracotta_legion": ["MING_shenjiying"],
    "MING_heavenly_soldiers": ["MING_terracotta_legion"],
    "MING_grand_review": ["MING_heavenly_soldiers"],
    "MING_heavenly_army": ["MING_grand_review"],
    "MING_divine_artillery": ["MING_grand_review"],
    "MING_nine_borders": ["MING_shenjiying"],
    "MING_weishuo_reform": ["MING_nine_borders"],
    "MING_reform_german_army": ["MING_weishuo_reform"],
    "MING_reform_soviet_army": ["MING_weishuo_reform"],
    "MING_reform_japanese_army": ["MING_weishuo_reform"],

    # ---------------- 海军 ----------------
    "MING_treasure_fleet": ["MING_mandate_of_heaven"],
    "MING_open_seas": ["MING_treasure_fleet"],
    "MING_sea_ban": ["MING_treasure_fleet"],
    "MING_second_expedition": ["MING_open_seas"],
    "MING_southern_sea_route": ["MING_second_expedition"],
    "MING_star_fleet": ["MING_southern_sea_route"],
    "MING_submarines": ["MING_star_fleet"],
    "MING_carrier": ["MING_star_fleet"],
    "MING_marines": ["MING_star_fleet"],
    "MING_sea_trade": ["MING_open_seas"],
    "MING_open_ports": ["MING_sea_trade"],

    # ---------------- 空军 ----------------
    "MING_air_academy": ["MING_mandate_of_heaven"],
    "MING_divine_flyers": ["MING_air_academy"],
    "MING_sky_fleet": ["MING_divine_flyers"],
    "MING_strategic_bombing": ["MING_sky_fleet"],
    "MING_air_superiority": ["MING_sky_fleet"],
    "MING_moon_airbase": ["MING_air_superiority"],
    "MING_jet_program": ["MING_air_superiority"],
    "MING_air_industry": ["MING_jet_program"],
}

# economy expansion branches: three chains hanging under world factory
EXP = ["MING_expand_%02d" % i for i in list(range(1, 17)) + list(range(21, 37))]
for k in range(3):
    chunk = EXP[k * 11:(k + 1) * 11]
    for i, f in enumerate(chunk):
        G[f] = ["MING_reform_world_factory"] if i == 0 else [chunk[i - 1]]

t = io.open(TP, encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
head, items = blocks[0], blocks[1:]
info = {}
for i, b in enumerate(items):
    m = re.search(r"id = (MING_[A-Za-z0-9_]+)", b)
    if m:
        info[m.group(1)] = i

have = set(info)
print("graph nodes", len(G), "tree", len(have))
print("missing", sorted(have - set(G)))
print("extra", sorted(set(G) - have))

CATS = [
    ("pol", ["MING_divine_blood", "MING_mandate_of_heaven", "MING_divine_theocracy", "MING_enlightened_despotism",
             "MING_purple_star_altar", "MING_reform_absolutism", "MING_reform_divine_right", "MING_reform_secret_police",
             "MING_cleanse_the_bureaucracy", "MING_restore_exams", "MING_eight_legged_essay",
             "MING_reform_grand_secretariat", "MING_donglin_revival", "MING_ancient_script", "MING_restore_princes",
             "MING_eunuch_purge", "MING_psionic_jinyiwei", "MING_dongchang_dreams", "MING_reform_cabinet",
             "MING_reform_parliament", "MING_reform_local_self"]),
    ("diplo", ["MING_ministry_of_rites", "MING_tributary_reform", "MING_tribute_system", "MING_world_tribute",
               "MING_ten_thousand_nations", "MING_united_front", "MING_soviet_pact", "MING_american_aid",
               "MING_abolish_treaties", "MING_league_exit", "MING_asian_monroe", "MING_war_ministry",
               "MING_logistics", "MING_retake_north", "MING_retake_south", "MING_recover_hongkong",
               "MING_pacific_campaign", "MING_conquer_japan", "MING_world_war", "MING_total_war"]),
    ("eco", ["MING_steel", "MING_railways", "MING_qi_industry", "MING_reform_five_year", "MING_reform_great_leap",
             "MING_reform_world_factory", "MING_academy_of_sciences", "MING_yongle_dadian", "MING_tiangong_yuan",
             "MING_buzhou_mountain", "MING_moon_colony", "MING_lunar_calendar", "MING_star_navigation"] + EXP),
    ("army", ["MING_shenjiying", "MING_terracotta_legion", "MING_heavenly_soldiers", "MING_grand_review",
              "MING_heavenly_army", "MING_divine_artillery", "MING_nine_borders", "MING_weishuo_reform",
              "MING_reform_german_army", "MING_reform_soviet_army", "MING_reform_japanese_army"]),
    ("navy", ["MING_treasure_fleet", "MING_open_seas", "MING_sea_ban", "MING_second_expedition",
              "MING_southern_sea_route", "MING_star_fleet", "MING_submarines", "MING_carrier", "MING_marines",
              "MING_sea_trade", "MING_open_ports"]),
    ("air", ["MING_air_academy", "MING_divine_flyers", "MING_sky_fleet", "MING_strategic_bombing",
             "MING_air_superiority", "MING_moon_airbase", "MING_jet_program", "MING_air_industry"]),
]

# topological depth
depth = {}


def dep(f, g=0):
    if f in depth:
        return depth[f]
    ps = G[f]
    d = 0 if not ps else max(dep(p, g + 1) for p in ps) + 1
    depth[f] = d
    return d


for f in G:
    dep(f)

# tree layout per category
pos = {}
x0 = 0
for cat, nodes in CATS:
    children = {f: [] for f in nodes}
    for f in nodes:
        for p in G[f]:
            if p in children:
                children[p].append(f)
    slot = [0]
    cx = {}
    order = sorted(nodes, key=lambda f: (depth[f], nodes.index(f)))

    def place(f):
        kids = [k for k in children[f] if k not in cx]
        if not kids:
            cx[f] = slot[0]
            slot[0] += 1
        else:
            xs = [place(k) for k in kids]
            cx[f] = (min(xs) + max(xs)) / 2.0
        return cx[f]

    roots = [f for f in nodes if not any(p in nodes for p in G[f])]
    for r in roots:
        place(r)
    width = slot[0]
    for f in nodes:
        pos[f] = (x0 + cx[f], depth[f] * 2)
    x0 += width + 4

for f, idx in info.items():
    b = items[idx]
    ps = [p for p in G[f] if p in have]
    if ps:
        inner = " ".join("focus = %s" % p for p in ps)
        if re.search(r"prerequisite = \{[^}]*\}", b):
            b = re.sub(r"prerequisite = \{[^}]*\}", "prerequisite = { %s }" % inner, b, count=1)
        else:
            b = b.replace("\t\tcost =", "\t\tprerequisite = { %s }\n\t\tcost =" % inner, 1)
    x, y = pos[f]
    b = re.sub(r"(?m)^\t\tx = -?\d+$", "\t\tx = %d" % round(x), b, count=1)
    b = re.sub(r"(?m)^\t\ty = -?\d+$", "\t\ty = %d" % y, b, count=1)
    items[idx] = b

res = (head + "".join(items)).rstrip()
if res.count("{") > res.count("}"):
    res += "\n" + "}" * (res.count("{") - res.count("}")) + "\n"
io.open(TP, "w", encoding="utf-8", newline="\n").write(res + "\n")
print("width", x0)
