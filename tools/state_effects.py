# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"

IDEAS = {
    "MING_state_crown": (["political_power_gain = 0.15", "stability_factor = -0.05"], "皇权独大", "天子独断，朝臣侧目。"),
    "MING_state_army": (["army_attack_factor = 0.05", "war_support_factor = 0.05", "stability_factor = -0.04"], "武臣跋扈", "武将权重，兵势张狂。"),
    "MING_state_scholar": (["research_speed_factor = 0.05", "stability_factor = 0.03", "political_power_gain = -0.05"], "士林当国", "清议秉政，文教大兴。"),
    "MING_state_balanced": (["stability_factor = 0.05", "political_power_gain = 0.05"], "君臣相得", "三方相安，政令通顺。"),
    "MING_state_orth_low": (["stability_factor = -0.05", "war_support_factor = -0.05"], "天命未归", "正统未定，人心浮动。"),
    "MING_state_orth_mid": (["stability_factor = 0.02"], "正统渐立", "正统初立，人心稍安。"),
    "MING_state_orth_high": (["stability_factor = 0.05", "war_support_factor = 0.05", "political_power_gain = 0.05"], "天命所归", "正统既明，四方归心。"),
    "MING_state_orth_max": (["stability_factor = 0.08", "war_support_factor = 0.08", "political_power_gain = 0.10"], "天下共主", "正统大定，天下景从。"),
    "MING_state_debt": (["consumer_goods_factor = 0.08", "political_power_gain = -0.10"], "债台高筑", "府库空虚，债主临门。"),
    "MING_state_infl": (["consumer_goods_factor = 0.05", "production_speed_buildings_factor = -0.08"], "钞法败坏", "宝钞贬值，百物腾贵。"),
    "MING_state_budget_army": (["army_org_factor = 0.05", "army_attack_factor = 0.05", "navy_org_factor = -0.02", "air_agility_factor = -0.02"], "饷械偏给陆军", "饷械先给陆军，海空稍绌。"),
    "MING_state_budget_navy": (["navy_org_factor = 0.05", "navy_max_range_factor = 0.10", "army_attack_factor = -0.02", "air_attack_factor = -0.02"], "饷械偏给海军", "饷械先给海军，陆空稍绌。"),
    "MING_state_budget_air": (["air_agility_factor = 0.05", "air_attack_factor = 0.05", "army_attack_factor = -0.02", "navy_org_factor = -0.02"], "饷械偏给空军", "饷械先给空军，陆海稍绌。"),
    "MING_state_budget_balanced": (["stability_factor = 0.03", "war_support_factor = 0.02"], "三军均给", "饷械均分，三军无怨。"),
}

lines = ["ideas = {", "\tcountry = {"]
for k, (mods, cn, desc) in IDEAS.items():
    lines += ["\t\t%s = {" % k, "\t\t\tpicture = generic_pp_unity_bonus",
              "\t\t\tallowed = { always = yes }", "\t\t\tremoval_cost = -1", "\t\t\tmodifier = {"]
    lines += ["\t\t\t\t" + m for m in mods]
    lines += ["\t\t\t}", "\t\t}"]
lines += ["\t}", "}"]
io.open(os.path.join(MOD, "common", "ideas", "MING_state_ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

zh = ["l_simp_chinese:"]
en = ["l_english:"]
for k, (mods, cn, desc) in IDEAS.items():
    zh += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
    en += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_state_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(zh) + "\n")
io.open(os.path.join(MOD, "localisation", "english", "MING_state_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(en) + "\n")

# ---------- monthly on_action: swap state ideas according to variables ----------
REMOVE = list(IDEAS.keys())
T = "\t\t\t"
b = []
b.append(T + "# MING_STATE_SYNC")
for k in REMOVE:
    b.append(T + "if = { limit = { has_idea = %s } remove_ideas = %s }" % (k, k))
# power balance
b += [T + "if = {",
      T + "\tlimit = { check_variable = { var = MING_court_crown value > 39 } }",
      T + "\tadd_ideas = MING_state_crown",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_court_army value > 39 } }",
      T + "\tadd_ideas = MING_state_army",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_court_scholar value > 39 } }",
      T + "\tadd_ideas = MING_state_scholar",
      T + "}",
      T + "else = { add_ideas = MING_state_balanced }"]
# orthodoxy
b += [T + "if = {",
      T + "\tlimit = { check_variable = { var = MING_orthodoxy value > 89 } }",
      T + "\tadd_ideas = MING_state_orth_max",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_orthodoxy value > 69 } }",
      T + "\tadd_ideas = MING_state_orth_high",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_orthodoxy value > 24 } }",
      T + "\tadd_ideas = MING_state_orth_mid",
      T + "}",
      T + "else = { add_ideas = MING_state_orth_low }"]
# debt / inflation
b += [T + "if = { limit = { check_variable = { var = MING_debt value > 79 } } add_ideas = MING_state_debt }",
      T + "if = { limit = { check_variable = { var = MING_inflation value > 69 } } add_ideas = MING_state_infl }"]
# budget priority
b += [T + "if = {",
      T + "\tlimit = { check_variable = { var = MING_budget_army value > 49 } }",
      T + "\tadd_ideas = MING_state_budget_army",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_budget_navy value > 49 } }",
      T + "\tadd_ideas = MING_state_budget_navy",
      T + "}",
      T + "else_if = {",
      T + "\tlimit = { check_variable = { var = MING_budget_air value > 49 } }",
      T + "\tadd_ideas = MING_state_budget_air",
      T + "}",
      T + "else = { add_ideas = MING_state_budget_balanced }"]

p = os.path.join(MOD, "common", "on_actions", "MING_on_actions.txt")
t = io.open(p, encoding="utf-8").read()
# insert before the last closing brace of the effect block: locate "on_monthly" effect
i = t.find("on_monthly = {")
ei = t.find("effect = {", i)
depth = 0
for j in range(ei + len("effect = "), len(t)):
    if t[j] == "{":
        depth += 1
    elif t[j] == "}":
        depth -= 1
        if depth == 0:
            close = j
            break
t = t[:close] + "\n" + "\n".join(b) + "\n\t\t" + t[close:]
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("state ideas", len(IDEAS))
