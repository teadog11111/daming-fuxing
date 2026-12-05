# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"

DEC = """MING_god_cat = {
	MING_last_stand = {
		icon = GFX_decision_generic_army_support
		cost = 50
		days_re_enable = 180
		available = { has_country_flag = MING_can_last_stand has_war = yes OR = { stability < 0.5 war_support < 0.5 } }
		complete_effect = {
			add_timed_idea = { idea = MING_last_stand_buff days = 180 }
			add_manpower = 200000
			add_war_support = 0.05
		}
		ai_will_do = { factor = 10 }
	}
	MING_grand_review_dec = {
		icon = GFX_decision_generic_army_support
		cost = 75
		days_re_enable = 180
		available = { has_country_flag = MING_can_last_stand }
		complete_effect = {
			add_timed_idea = { idea = MING_grand_review_buff days = 180 }
			army_experience = 25
		}
		ai_will_do = { factor = 5 }
	}
	MING_volley_dec = {
		icon = GFX_decision_generic_army_support
		cost = 50
		days_re_enable = 60
		available = { has_country_flag = MING_can_volley has_war = yes }
		complete_effect = {
			add_timed_idea = { idea = MING_volley_buff days = 60 }
		}
		ai_will_do = { factor = 10 }
	}
	MING_voyage_dec = {
		icon = GFX_decision_generic_navy_support
		cost = 75
		days_re_enable = 180
		available = { has_country_flag = MING_can_voyage }
		complete_effect = {
			add_timed_idea = { idea = MING_voyage_buff days = 180 }
			navy_experience = 25
		}
		ai_will_do = { factor = 5 }
	}
	MING_tribute_dec = {
		icon = GFX_decision_generic_political_discourse
		cost = 50
		days_re_enable = 120
		available = { has_country_flag = MING_can_tribute }
		complete_effect = {
			add_political_power = 100
			add_stability = 0.03
			random_owned_state = { add_resource = { type = steel amount = 20 } }
		}
		ai_will_do = { factor = 5 }
	}
}
"""
io.open(os.path.join(MOD, "common", "decisions", "MING_god_decisions.txt"), "w", encoding="utf-8", newline="\n").write(DEC)
io.open(os.path.join(MOD, "common", "decisions", "categories", "MING_god_categories.txt"), "w", encoding="utf-8", newline="\n").write(
    "MING_god_cat = {\n\ticon = GFX_decision_generic_political_discourse\n\tallowed = { tag = CHI }\n\tvisible = { has_country_flag = MING_restored }\n}\n")

zh = """l_simp_chinese:
 MING_god_cat: "神族觉醒"
 MING_last_stand: "背水一战"
 MING_last_stand_desc: "战局危殆时动员全国死战。180 天内陆军组织、防御、攻击大幅提升，并获得 20 万人力。"
 MING_grand_review_dec: "大阅"
 MING_grand_review_dec_desc: "举行大阅，180 天内陆军组织与经验获取提升。"
 MING_volley_dec: "三段击·总攻"
 MING_volley_dec_desc: "火器齐发，60 天内火炮攻击与陆军攻击大幅提升。"
 MING_voyage_dec: "宝船巡游"
 MING_voyage_dec_desc: "宝船远航扬威，180 天内海军组织、航程与经验提升。"
 MING_tribute_dec: "索取朝贡"
 MING_tribute_dec_desc: "向藩属索取贡赋：政治点 +100、稳定 +3%、随机州钢铁 +20。"
"""
en = """l_english:
 MING_god_cat: "Divine Awakening"
 MING_last_stand: "Last Stand"
 MING_last_stand_desc: "Mobilise the realm in desperation. 180 days of army bonuses and 200k manpower."
 MING_grand_review_dec: "Grand Review"
 MING_grand_review_dec_desc: "180 days of army org and experience gain."
 MING_volley_dec: "Three-Stage Volley"
 MING_volley_dec_desc: "60 days of artillery and army attack bonuses."
 MING_voyage_dec: "Treasure Voyage"
 MING_voyage_dec_desc: "180 days of navy bonuses."
 MING_tribute_dec: "Demand Tribute"
 MING_tribute_dec_desc: "Gain political power, stability and steel."
"""
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_god_dec_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write(zh)
io.open(os.path.join(MOD, "localisation", "english", "MING_god_dec_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write(en)

# initialise MING_god_level on restoration event
p = os.path.join(MOD, "events", "MING_qing_events.txt")
t = io.open(p, encoding="utf-8").read()
i = t.find("id = MING.113")
if i > 0 and "MING_god_level" not in t[i:i + 3000]:
    j = t.find("immediate = {", i)
    if j > 0:
        k = t.find("{", j)
        t = t[:k + 1] + "\n\t\tset_variable = { MING_god_level = 0 }" + t[k + 1:]
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("god level initialised")
print("decisions added")
