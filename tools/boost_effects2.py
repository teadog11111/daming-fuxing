# -*- coding: utf-8 -*-
import io, os

MOD = r"<WORKSPACE>\ming-mod"

STATE = {
    "MING_state_crown": (["political_power_gain = 0.40", "stability_factor = -0.12", "research_speed_factor = -0.05"], "皇权独大", "天子独断，朝臣侧目。"),
    "MING_state_army": (["army_attack_factor = 0.20", "army_org_factor = 0.10", "war_support_factor = 0.15", "stability_factor = -0.10"], "武臣跋扈", "武将权重，兵势张狂。"),
    "MING_state_scholar": (["research_speed_factor = 0.20", "stability_factor = 0.10", "political_power_gain = -0.10", "production_speed_buildings_factor = -0.05"], "士林当国", "清议秉政，文教大兴。"),
    "MING_state_balanced": (["stability_factor = 0.12", "political_power_gain = 0.12", "war_support_factor = 0.05", "production_speed_buildings_factor = 0.05"], "君臣相得", "三方相安，政令通顺。"),
    "MING_state_orth_low": (["stability_factor = -0.20", "war_support_factor = -0.20", "political_power_gain = -0.20", "research_speed_factor = -0.05"], "天命未归", "正统未定，人心浮动。"),
    "MING_state_orth_mid": (["stability_factor = 0.06", "political_power_gain = 0.04", "war_support_factor = 0.03"], "正统渐立", "正统初立，人心稍安。"),
    "MING_state_orth_high": (["stability_factor = 0.20", "war_support_factor = 0.15", "political_power_gain = 0.15", "research_speed_factor = 0.05"], "天命所归", "正统既明，四方归心。"),
    "MING_state_orth_max": (["stability_factor = 0.30", "war_support_factor = 0.25", "political_power_gain = 0.30", "research_speed_factor = 0.10", "conscription_factor = 0.10", "production_factory_max_efficiency_factor = 0.10"], "天下共主", "正统大定，天下景从。"),
    "MING_state_debt": (["consumer_goods_factor = 0.20", "political_power_gain = -0.25", "stability_factor = -0.08"], "债台高筑", "府库空虚，债主临门。"),
    "MING_state_infl": (["consumer_goods_factor = 0.15", "production_speed_buildings_factor = -0.20", "stability_factor = -0.05"], "钞法败坏", "宝钞贬值，百物腾贵。"),
    "MING_state_budget_army": (["army_org_factor = 0.15", "army_attack_factor = 0.20", "planning_speed = 0.25", "navy_org_factor = -0.10", "air_agility_factor = -0.10"], "饷械偏给陆军", "饷械先给陆军，海空大绌。"),
    "MING_state_budget_navy": (["navy_org_factor = 0.15", "navy_max_range_factor = 0.30", "army_attack_factor = -0.10", "air_attack_factor = -0.10"], "饷械偏给海军", "饷械先给海军，陆空大绌。"),
    "MING_state_budget_air": (["air_agility_factor = 0.20", "air_attack_factor = 0.20", "army_attack_factor = -0.10", "navy_org_factor = -0.10"], "饷械偏给空军", "饷械先给空军，陆海大绌。"),
    "MING_state_budget_balanced": (["stability_factor = 0.10", "war_support_factor = 0.08", "political_power_gain = 0.08"], "三军均给", "饷械均分，三军无怨。"),
}

SYS = {
    "MING_sys_court": (["stability_factor = 0.15", "political_power_gain = 0.25"], "御前会议", "朝堂共议，政令通行。"),
    "MING_sys_crown": (["political_power_gain = 0.40", "stability_factor = -0.10"], "抑裁皇权", "相权既张，皇权稍抑。"),
    "MING_sys_scholar": (["research_speed_factor = -0.15", "stability_factor = 0.15"], "压制士林", "士林受抑，舆情稍安。"),
    "MING_sys_army": (["army_org_factor = -0.15", "war_support_factor = 0.15"], "裁抑武臣", "武臣失势，军心不平。"),
    "MING_sys_inflation": (["consumer_goods_factor = 0.15", "production_speed_buildings_factor = -0.25"], "滥发宝钞", "钞法大坏，物价腾贵。"),
    "MING_sys_bonds": (["production_factory_max_efficiency_factor = 0.25", "political_power_gain = -0.25"], "发行公债", "借债度日，厂矿得资。"),
    "MING_sys_tax": (["production_speed_buildings_factor = 0.25", "stability_factor = -0.15"], "加征赋税", "赋税加重，府库稍充。"),
    "MING_sys_austerity": (["consumer_goods_factor = -0.15", "stability_factor = -0.08"], "裁撤靡费", "冗费既裁，物用稍节。"),
    "MING_sys_repay": (["stability_factor = 0.15", "political_power_gain = 0.15"], "清偿旧债", "宿债既清，人心稍定。"),
    "MING_sys_budget_army": (["army_org_factor = 0.15", "army_attack_factor = 0.20", "planning_speed = 0.25"], "陆军优先", "饷械先给陆军。"),
    "MING_sys_budget_navy": (["navy_org_factor = 0.15", "navy_max_range_factor = 0.25"], "海军优先", "船政先给海军。"),
    "MING_sys_budget_air": (["air_agility_factor = 0.20", "air_attack_factor = 0.20"], "空军优先", "航械先给空军。"),
    "MING_sys_balanced": (["stability_factor = 0.10", "war_support_factor = 0.08", "political_power_gain = 0.12"], "三军均给", "饷械均分，三军无怨。"),
    "MING_sys_orthodoxy": (["stability_factor = 0.20", "war_support_factor = 0.20"], "正统在我", "天命所归，人心向清。"),
    "MING_sys_qm_war": (["army_attack_factor = 0.20", "war_support_factor = 0.20"], "南征之议", "整军经武，以图江南。"),
}


def write_ideas(fn, data):
    lines = ["ideas = {", "\tcountry = {"]
    for k, (mods, cn, desc) in data.items():
        lines += ["\t\t%s = {" % k, "\t\t\tpicture = generic_pp_unity_bonus",
                  "\t\t\tallowed = { always = yes }", "\t\t\tremoval_cost = -1", "\t\t\tmodifier = {"]
        lines += ["\t\t\t\t" + m for m in mods]
        lines += ["\t\t\t}", "\t\t}"]
    lines += ["\t}", "}"]
    io.open(os.path.join(MOD, "common", "ideas", fn), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


write_ideas("MING_state_ideas.txt", STATE)
write_ideas("MING_system_ideas.txt", SYS)
print("boosted again", len(STATE), len(SYS))
