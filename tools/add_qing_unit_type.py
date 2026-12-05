# -*- coding: utf-8 -*-
import io, os

MOD = r"<WORKSPACE>\ming-mod"

UNIT = """sub_units = {
	MAN_banner_cavalry = {
		abbreviation = "BAN"
		sprite = cavalry
		map_icon_category = other
		priority = 599
		ai_priority = 200
		active = no
		cavalry = yes

		type = { infantry }
		group = mobile
		categories = {
			category_front_line
			category_cavalry
			category_army
		}

		combat_width = 2

		max_organisation = 80
		max_strength = 30
		default_morale = 0.35
		manpower = 1100

		maximum_speed = 0.7
		training_time = 120
		weight = 0.5
		breakthrough = 0.3
		supply_consumption = 0.07
		suppression = 2.5

		need = {
			infantry_equipment = 140
		}

		forest = { attack = -0.05 }
		hills = { attack = -0.05 }
		mountain = { attack = -0.1 movement = -0.05 }
		jungle = { attack = -0.1 }
		urban = { attack = -0.05 }
		amphibious = { attack = -0.4 }
	}
}
"""
io.open(os.path.join(MOD, "common", "units", "MAN_banner_cavalry.txt"), "w", encoding="utf-8", newline="\n").write(UNIT)

TECH = """technologies = {
	MAN_banner_cavalry_tech = {
		allow = {
			always = no
		}
		research_cost = 1
		start_year = 1936
		enable_subunits = {
			MAN_banner_cavalry
		}
	}
}
"""
io.open(os.path.join(MOD, "common", "technologies", "MAN_qing_tech.txt"), "w", encoding="utf-8", newline="\n").write(TECH)

# decision: unlock the unit
p = os.path.join(MOD, "common", "decisions", "MAN_cavalry_decisions.txt")
t = io.open(p, encoding="utf-8").read()
if "MAN_banner_cavalry_tech" not in t:
    t = t.replace("set_country_flag = MAN_banner_cavalry_done",
                  "set_country_flag = MAN_banner_cavalry_done\n\t\t\thidden_effect = { set_technology = { MAN_banner_cavalry_tech = 1 popup = no } }")
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)

# OOB uses the new battalion
p = os.path.join(MOD, "history", "units", "MAN_qing_banner_cavalry.txt")
t = io.open(p, encoding="utf-8").read().replace("cavalry = {", "MAN_banner_cavalry = {")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)

# loc
zh = io.open(os.path.join(MOD, "localisation", "simp_chinese", "MAN_cavalry_l_simp_chinese.yml"), encoding="utf-8-sig").read().rstrip("\n")
if "MAN_banner_cavalry:" not in zh:
    zh += '\n MAN_banner_cavalry: "八旗骑兵"\n MAN_banner_cavalry_desc: "八旗马队，骑射精熟。"\n'
    io.open(os.path.join(MOD, "localisation", "simp_chinese", "MAN_cavalry_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write(zh)
en = io.open(os.path.join(MOD, "localisation", "english", "MAN_cavalry_l_english.yml"), encoding="utf-8-sig").read().rstrip("\n")
if "MAN_banner_cavalry:" not in en:
    en += '\n MAN_banner_cavalry: "Banner Cavalry"\n MAN_banner_cavalry_desc: "Elite Manchu horse archers."\n'
    io.open(os.path.join(MOD, "localisation", "english", "MAN_cavalry_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write(en)
print("banner cavalry unit + tech added")
