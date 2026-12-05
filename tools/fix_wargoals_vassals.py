# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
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


def edit_focus(fid, fn):
    global t
    i = t.find("id = %s" % fid)
    cr = t.find("completion_reward = {", i)
    b = t.find("{", cr)
    e = find_block(t, b)
    inner = fn(t[b + 1:e])
    t = t[:b + 1] + inner + t[e:]


# 1) multiple warlords -> multiple wargoals: else_if -> if
for fid in ("MING_retake_north", "MING_retake_south", "MING_recover_hongkong"):
    edit_focus(fid, lambda s: s.replace("\t\t\telse_if = {", "\t\t\tif = {"))

# 2) trim redundant Japan wargoals
edit_focus("MING_pacific_campaign",
           lambda s: "\n".join(l for l in s.split("\n") if not ("create_wargoal" in l and "JAP" in l)))
edit_focus("MING_world_war",
           lambda s: "\n".join(l for l in s.split("\n") if not ("create_wargoal" in l and "JAP" in l)))
edit_focus("MING_conquer_japan",
           lambda s: "\n".join(l for l in s.split("\n") if "create_wargoal" not in l) +
           "\n\t\t\tif = { limit = { country_exists = JAP } create_wargoal = { type = annex_everything target = JAP } }\n\t\t")

# 3) unlock the annex-subject decision from 万国来朝
edit_focus("MING_world_tribute", lambda s: s.rstrip("\n\t ") + "\n\t\t\tset_country_flag = MING_annex_subjects\n\t\t")

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)

# 4) decision category + decision
cat = """MING_vassal_cat = {
	icon = GFX_decision_generic_political_discourse
	allowed = { tag = CHI }
	visible = { has_country_flag = MING_restored has_country_flag = MING_annex_subjects }
}
"""
io.open(os.path.join(MOD, "common", "decisions", "categories", "MING_vassal_categories.txt"), "w", encoding="utf-8", newline="\n").write(cat)

dec = """MING_vassal_cat = {
	MING_annex_vassals = {
		icon = GFX_decision_generic_political_discourse
		cost = 150
		days_re_enable = 180
		available = {
			any_country = { is_subject_of = ROOT }
		}
		complete_effect = {
			every_country = {
				limit = { is_subject_of = ROOT }
				ROOT = { annex_country = { target = PREV } }
			}
			every_owned_state = { add_core_of = ROOT }
			add_war_support = 0.05
			add_stability = 0.03
		}
		ai_will_do = { factor = 0 }
	}
}
"""
io.open(os.path.join(MOD, "common", "decisions", "MING_vassal_decisions.txt"), "w", encoding="utf-8", newline="\n").write(dec)

zh = """l_simp_chinese:
 MING_vassal_cat: "藩属"
 MING_annex_vassals: "收藩属为直辖"
 MING_annex_vassals_desc: "将现有附属国并入版图，其地尽为朝廷核心。消耗 150 政治点。"
"""
en = """l_english:
 MING_vassal_cat: "Vassals"
 MING_annex_vassals: "Annex Vassals"
 MING_annex_vassals_desc: "Annex all current subjects and core their land. Costs 150 political power."
"""
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_vassal_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write(zh)
io.open(os.path.join(MOD, "localisation", "english", "MING_vassal_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write(en)
print("done")
