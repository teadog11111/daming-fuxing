# -*- coding: utf-8 -*-
import io, os

MOD = r"<WORKSPACE>\ming-mod"

# ---------- 1. Qing cavalry national spirits ----------
IDEAS = {
    "MAN_idea_banner_cavalry": (["cavalry_attack_factor = 0.15", "cavalry_defence_factor = 0.10", "cavalry_speed_factor = 0.10"], "八旗铁骑", "八旗劲旅，骑射为本。"),
    "MAN_idea_suolun_riders": (["cavalry_speed_factor = 0.20", "cavalry_attack_factor = 0.10", "cavalry_defence_factor = 0.05"], "索伦骁骑", "索伦骑手，长于奔袭。"),
    "MAN_idea_guanning_iron": (["cavalry_defence_factor = 0.15", "cavalry_attack_factor = 0.10", "army_org_factor = 0.03"], "关宁铁骑", "关宁铁骑，重甲陷阵。"),
}
lines = ["ideas = {", "\tcountry = {"]
for k, (mods, cn, desc) in IDEAS.items():
    lines += ["\t\t%s = {" % k, "\t\t\tpicture = generic_pp_unity_bonus",
              "\t\t\tallowed = { always = yes }", "\t\t\tremoval_cost = -1", "\t\t\tmodifier = {"]
    lines += ["\t\t\t\t" + m for m in mods]
    lines += ["\t\t\t}", "\t\t}"]
lines += ["\t}", "}"]
io.open(os.path.join(MOD, "common", "ideas", "MAN_qing_cavalry_ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

zh = ["l_simp_chinese:"]
en = ["l_english:"]
for k, (mods, cn, desc) in IDEAS.items():
    zh += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
    en += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MAN_qing_cavalry_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(zh) + "\n")
io.open(os.path.join(MOD, "localisation", "english", "MAN_qing_cavalry_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(en) + "\n")

# ---------- 2. OOB: banner cavalry divisions ----------
def oob(name, template, units, loc_id=1035):
    s = ['division_template = {', '\tname = "%s"' % template, '\tregiments = {']
    for i in range(4):
        s.append('\t\tcavalry = { x = %d y = 0 }' % i)
    s += ['\t}', '}']
    s.append('units = {')
    for u in units:
        s += ['\tdivision = {', '\t\tname = "%s"' % u, '\t\tlocation = %d' % loc_id,
              '\t\tdivision_template = "%s"' % template, '\t\tstart_experience_factor = 0.4', '\t}']
    s.append('}')
    io.open(os.path.join(MOD, "history", "units", name + ".txt"), "w", encoding="utf-8", newline="\n").write("\n".join(s) + "\n")


oob("MAN_qing_banner_cavalry", "八旗铁骑", ["八旗铁骑第一营", "八旗铁骑第二营", "八旗铁骑第三营"])
oob("MAN_qing_suolun_cavalry", "索伦骁骑", ["索伦骁骑第一营", "索伦骁骑第二营"])

# ---------- 3. decisions ----------
dec = """MAN_cav_cat = {
	MAN_form_banner_cavalry = {
		icon = GFX_decision_generic_army_support
		cost = 100
		days_re_enable = 180
		available = { NOT = { has_country_flag = MAN_banner_cavalry_done } }
		complete_effect = {
			set_country_flag = MAN_banner_cavalry_done
			add_ideas = MAN_idea_banner_cavalry
			add_equipment_to_stockpile = { type = infantry_equipment amount = 8000 }
			add_manpower = 20000
			load_oob = "MAN_qing_banner_cavalry"
			add_army_experience = 25
		}
		ai_will_do = { factor = 10 }
	}
	MAN_recruit_suolun = {
		icon = GFX_decision_generic_army_support
		cost = 50
		days_re_enable = 120
		available = { NOT = { has_country_flag = MAN_suolun_done } }
		complete_effect = {
			set_country_flag = MAN_suolun_done
			add_ideas = MAN_idea_suolun_riders
			add_equipment_to_stockpile = { type = infantry_equipment amount = 4000 }
			add_manpower = 10000
			load_oob = "MAN_qing_suolun_cavalry"
		}
		ai_will_do = { factor = 10 }
	}
	MAN_guanning_iron = {
		icon = GFX_decision_generic_army_support
		cost = 75
		days_re_enable = 150
		available = { has_country_flag = MAN_banner_cavalry_done NOT = { has_country_flag = MAN_guanning_done } }
		complete_effect = {
			set_country_flag = MAN_guanning_done
			add_ideas = MAN_idea_guanning_iron
			add_equipment_to_stockpile = { type = infantry_equipment amount = 6000 }
			add_army_experience = 50
		}
		ai_will_do = { factor = 10 }
	}
}
"""
io.open(os.path.join(MOD, "common", "decisions", "MAN_cavalry_decisions.txt"), "w", encoding="utf-8", newline="\n").write(dec)
io.open(os.path.join(MOD, "common", "decisions", "categories", "MAN_cavalry_categories.txt"), "w", encoding="utf-8", newline="\n").write(
    "MAN_cav_cat = {\n\ticon = GFX_decision_generic_army_support\n\tallowed = { tag = MAN }\n\tvisible = { has_country_flag = MING_qm_active }\n}\n")

zh = """l_simp_chinese:
 MAN_cav_cat: "八旗军制"
 MAN_form_banner_cavalry: "编练八旗铁骑"
 MAN_form_banner_cavalry_desc: "抽调马队，编成三营八旗铁骑。获得八旗铁骑精神、装备与人力。"
 MAN_recruit_suolun: "招募索伦骁骑"
 MAN_recruit_suolun_desc: "征召索伦骑手，编成两营骁骑。获得索伦骁骑精神。"
 MAN_guanning_iron: "重建关宁铁骑"
 MAN_guanning_iron_desc: "以重甲骑兵重建关宁铁骑。需要先编练八旗铁骑。"
"""
en = """l_english:
 MAN_cav_cat: "Banner Army"
 MAN_form_banner_cavalry: "Raise Banner Cavalry"
 MAN_form_banner_cavalry_desc: "Form three banner cavalry regiments and gain the Banner Cavalry spirit."
 MAN_recruit_suolun: "Recruit Solon Riders"
 MAN_recruit_suolun_desc: "Recruit two Solon cavalry regiments."
 MAN_guanning_iron: "Rebuild Guanning Iron Cavalry"
 MAN_guanning_iron_desc: "Rebuild the heavy Guanning cavalry. Requires Banner Cavalry first."
"""
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MAN_cavalry_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write(zh)
io.open(os.path.join(MOD, "localisation", "english", "MAN_cavalry_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write(en)
print("qing cavalry content added")
