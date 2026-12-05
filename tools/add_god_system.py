# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")

# ---------- 1. god tier ideas + decision buffs ----------
IDEAS = {
    "MING_god_i": (["political_power_gain = 0.10", "stability_factor = 0.03", "research_speed_factor = 0.03"], "大明神族·初醒", "天命初醒，神性渐显。"),
    "MING_god_ii": (["political_power_gain = 0.20", "stability_factor = 0.06", "research_speed_factor = 0.06", "production_factory_efficiency_gain_factor = 0.05", "army_org_factor = 0.03"], "大明神族·崛起", "神性渐盛，国势日隆。"),
    "MING_god_iii": (["political_power_gain = 0.30", "stability_factor = 0.10", "research_speed_factor = 0.10", "production_factory_efficiency_gain_factor = 0.10", "army_org_factor = 0.05", "artillery_attack_factor = 0.10", "war_support_factor = 0.05"], "大明神族·威临", "威临四海，万邦震服。"),
    "MING_god_iv": (["political_power_gain = 0.40", "stability_factor = 0.15", "research_speed_factor = 0.15", "production_factory_efficiency_gain_factor = 0.15", "army_org_factor = 0.08", "artillery_attack_factor = 0.15", "war_support_factor = 0.10", "consumer_goods_factor = -0.03"], "天命归位·天朝上国", "天命归位，神族临世。"),
    "MING_last_stand_buff": (["army_org_factor = 0.10", "army_defence_factor = 0.15", "army_attack_factor = 0.10", "war_support_factor = 0.10", "conscription_factor = 0.10"], "背水一战", "残血爆种，举国死战。"),
    "MING_grand_review_buff": (["army_org_factor = 0.10", "experience_gain_army_factor = 0.20", "planning_speed = 0.10"], "大阅之威", "大阅之后，军心大振。"),
    "MING_volley_buff": (["artillery_attack_factor = 0.25", "army_attack_factor = 0.15"], "三段击·总攻", "火器齐发，三段迭击。"),
    "MING_voyage_buff": (["navy_org_factor = 0.10", "navy_max_range_factor = 0.15", "experience_gain_navy_factor = 0.15"], "宝船巡游", "宝船远航，扬威海上。"),
}
lines = ["ideas = {", "\tcountry = {"]
for k, (mods, cn, desc) in IDEAS.items():
    lines += ["\t\t%s = {" % k, "\t\t\tpicture = generic_pp_unity_bonus",
              "\t\t\tallowed = { always = yes }", "\t\t\tremoval_cost = -1", "\t\t\tmodifier = {"]
    lines += ["\t\t\t\t" + m for m in mods]
    lines += ["\t\t\t}", "\t\t}"]
lines += ["\t}", "}"]
io.open(os.path.join(MOD, "common", "ideas", "MING_god_ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

zh = ["l_simp_chinese:"]
en = ["l_english:"]
for k, (mods, cn, desc) in IDEAS.items():
    zh += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
    en += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_god_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(zh) + "\n")
io.open(os.path.join(MOD, "localisation", "english", "MING_god_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(en) + "\n")

# ---------- 2. scripted effect ----------
SE = """MING_apply_god = {
	if = {
		limit = { check_variable = { var = MING_god_level value > 14 } }
		if = { limit = { has_idea = MING_god_iii } remove_ideas = MING_god_iii }
		if = { limit = { has_idea = MING_god_ii } remove_ideas = MING_god_ii }
		if = { limit = { has_idea = MING_god_i } remove_ideas = MING_god_i }
		add_ideas = MING_god_iv
	}
	else_if = {
		limit = { check_variable = { var = MING_god_level value > 9 } }
		if = { limit = { has_idea = MING_god_iv } remove_ideas = MING_god_iv }
		if = { limit = { has_idea = MING_god_ii } remove_ideas = MING_god_ii }
		if = { limit = { has_idea = MING_god_i } remove_ideas = MING_god_i }
		add_ideas = MING_god_iii
	}
	else_if = {
		limit = { check_variable = { var = MING_god_level value > 5 } }
		if = { limit = { has_idea = MING_god_iv } remove_ideas = MING_god_iv }
		if = { limit = { has_idea = MING_god_iii } remove_ideas = MING_god_iii }
		if = { limit = { has_idea = MING_god_i } remove_ideas = MING_god_i }
		add_ideas = MING_god_ii
	}
	else_if = {
		limit = { check_variable = { var = MING_god_level value > 0 } }
		if = { limit = { has_idea = MING_god_iv } remove_ideas = MING_god_iv }
		if = { limit = { has_idea = MING_god_iii } remove_ideas = MING_god_iii }
		if = { limit = { has_idea = MING_god_ii } remove_ideas = MING_god_ii }
		add_ideas = MING_god_i
	}
}

MING_god_awaken = {
	add_to_variable = { MING_god_level = 1 }
	MING_apply_god = yes
}
"""
os.makedirs(os.path.join(MOD, "common", "scripted_effects"), exist_ok=True)
io.open(os.path.join(MOD, "common", "scripted_effects", "MING_god.txt"), "w", encoding="utf-8", newline="\n").write(SE)

# ---------- 3. retrofit existing focuses ----------
GOD = ["MING_restore_exams", "MING_purple_star_altar", "MING_mandate_of_heaven", "MING_reform_parliament",
       "MING_reform_divine_right", "MING_shenjiying", "MING_grand_review", "MING_divine_artillery",
       "MING_treasure_fleet", "MING_star_fleet", "MING_air_superiority", "MING_jet_program",
       "MING_qi_industry", "MING_tiangong_yuan", "MING_world_tribute"]
FLAGS = {
    "MING_grand_review": "MING_can_last_stand",
    "MING_divine_artillery": "MING_can_volley",
    "MING_treasure_fleet": "MING_can_voyage",
    "MING_world_tribute": "MING_can_tribute",
}

t = io.open(TP, encoding="utf-8").read()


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


for fid in GOD:
    i = t.find("id = %s" % fid)
    if i < 0:
        print("missing", fid)
        continue
    cr = t.find("completion_reward = {", i)
    b = t.find("{", cr)
    e = find_block(t, b)
    inner = t[b + 1:e]
    add = []
    if "MING_god_awaken" not in inner:
        add.append("\t\t\tMING_god_awaken = yes")
    flag = FLAGS.get(fid)
    if flag and flag not in inner:
        add.append("\t\t\tset_country_flag = %s" % flag)
    if add:
        inner = inner.rstrip("\n") + "\n" + "\n".join(add) + "\n\t\t"
        t = t[:b + 1] + inner + t[e:]

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("god focuses", len(GOD))
