# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"

# ---------- A. shift the two trees to the right (away from continuous focus panel) ----------
def shift(path, ids=None, dx=40):
    t = io.open(path, encoding="utf-8").read()
    blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)
    out = [blocks[0]]
    for b in blocks[1:]:
        m = re.search(r"id = ([A-Za-z0-9_]+)", b)
        if m and (ids is None or m.group(1) in ids or any(m.group(1).startswith(p) for p in ids)):
            b = re.sub(r"(?m)^\t\tx = (-?\d+)$", lambda mm: "\t\tx = %d" % (int(mm.group(1)) + dx), b, count=1)
        out.append(b)
    io.open(path, "w", encoding="utf-8", newline="\n").write("".join(out))

shift(os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), None, 40)
shift(os.path.join(MOD, "common", "national_focus", "manchukuo.txt"), ["MAN_qing", "MAN_qm", "MAN_qing2"], 40)

# ---------- B. system ideas with real modifiers ----------
IDEAS = {
    "MING_sys_court": (["stability_factor = 0.05", "political_power_gain = 0.10"], "御前会议", "朝堂共议，政令通行。"),
    "MING_sys_crown": (["political_power_gain = 0.15", "stability_factor = -0.03"], "抑裁皇权", "相权既张，皇权稍抑。"),
    "MING_sys_scholar": (["research_speed_factor = -0.05", "stability_factor = 0.05"], "压制士林", "士林受抑，舆情稍安。"),
    "MING_sys_army": (["army_org_factor = -0.05", "war_support_factor = 0.05"], "裁抑武臣", "武臣失势，军心不平。"),
    "MING_sys_inflation": (["consumer_goods_factor = 0.05", "production_speed_buildings_factor = -0.10"], "滥发宝钞", "钞法大坏，物价腾贵。"),
    "MING_sys_bonds": (["production_factory_max_efficiency_factor = 0.10", "political_power_gain = -0.10"], "发行公债", "借债度日，厂矿得资。"),
    "MING_sys_tax": (["production_speed_buildings_factor = 0.10", "stability_factor = -0.05"], "加征赋税", "赋税加重，府库稍充。"),
    "MING_sys_austerity": (["consumer_goods_factor = -0.05", "stability_factor = -0.03"], "裁撤靡费", "冗费既裁，物用稍节。"),
    "MING_sys_repay": (["stability_factor = 0.05", "political_power_gain = 0.05"], "清偿旧债", "宿债既清，人心稍定。"),
    "MING_sys_budget_army": (["army_org_factor = 0.05", "army_attack_factor = 0.05", "planning_speed = 0.10"], "陆军优先", "饷械先给陆军。"),
    "MING_sys_budget_navy": (["navy_org_factor = 0.05", "navy_max_range_factor = 0.10"], "海军优先", "船政先给海军。"),
    "MING_sys_budget_air": (["air_agility_factor = 0.05", "air_attack_factor = 0.05"], "空军优先", "航械先给空军。"),
    "MING_sys_balanced": (["stability_factor = 0.03", "war_support_factor = 0.03", "political_power_gain = 0.05"], "三军均给", "饷械均分，三军无怨。"),
    "MING_sys_orthodoxy": (["stability_factor = 0.05", "war_support_factor = 0.05"], "正统在我", "天命所归，人心向清。"),
    "MING_sys_qm_war": (["army_attack_factor = 0.05", "war_support_factor = 0.05"], "南征之议", "整军经武，以图江南。"),
}
lines = ["ideas = {", "\tcountry = {"]
for k, (mods, cn, desc) in IDEAS.items():
    lines += ["\t\t%s = {" % k, "\t\t\tpicture = generic_pp_unity_bonus",
              "\t\t\tallowed = { always = yes }", "\t\t\tremoval_cost = -1",
              "\t\t\tmodifier = {"]
    lines += ["\t\t\t\t" + m for m in mods]
    lines += ["\t\t\t}", "\t\t}"]
lines += ["\t}", "}"]
io.open(os.path.join(MOD, "common", "ideas", "MING_system_ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

# loc
zh = ["l_simp_chinese:"]
en = ["l_english:"]
for k, (mods, cn, desc) in IDEAS.items():
    zh += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
    en += [' %s: "%s"' % (k, cn), ' %s_desc: "%s"' % (k, desc)]
io.open(os.path.join(MOD, "localisation", "simp_chinese", "MING_system_l_simp_chinese.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(zh) + "\n")
io.open(os.path.join(MOD, "localisation", "english", "MING_system_l_english.yml"), "w", encoding="utf-8-sig", newline="\n").write("\n".join(en) + "\n")

# ---------- C. attach timed ideas to the system decisions ----------
ADD = {
    "MING_hold_court": ("MING_sys_court", 180),
    "MING_suppress_crown": ("MING_sys_crown", 180),
    "MING_suppress_scholar": ("MING_sys_scholar", 180),
    "MING_suppress_army": ("MING_sys_army", 180),
    "MING_print_money": ("MING_sys_inflation", 180),
    "MING_issue_bonds": ("MING_sys_bonds", 240),
    "MING_raise_taxes": ("MING_sys_tax", 240),
    "MING_cut_spending": ("MING_sys_austerity", 240),
    "MING_repay_debt": ("MING_sys_repay", 180),
    "MING_army_first": ("MING_sys_budget_army", 240),
    "MING_navy_first": ("MING_sys_budget_navy", 240),
    "MING_air_first": ("MING_sys_budget_air", 240),
    "MING_budget_balance": ("MING_sys_balanced", 240),
    "MING_qm_compile_history": ("MING_sys_orthodoxy", 180),
    "MING_qm_tomb": ("MING_sys_orthodoxy", 120),
    "MING_qm_recruit": ("MING_sys_qm_war", 180),
    "MING_qm_ritual": ("MING_sys_orthodoxy", 120),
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


for fn in ("MING_court_decisions.txt", "MING_fiscal_decisions.txt", "MING_budget_decisions.txt", "MING_qm_decisions.txt"):
    p = os.path.join(MOD, "common", "decisions", fn)
    t = io.open(p, encoding="utf-8").read()
    for did, (idea, days) in ADD.items():
        m = re.search(r"(?m)^\t%s = \{" % re.escape(did), t)
        if not m:
            continue
        b = t.find("{", m.start())
        e = find_block(t, b)
        inner = t[b + 1:e]
        if "add_timed_idea" in inner and idea in inner:
            continue
        cm = re.search(r"complete_effect = \{", inner)
        if not cm:
            continue
        cb = inner.find("{", cm.start())
        ce = find_block(inner, cb)
        add = "\n\t\t\tadd_timed_idea = { idea = %s days = %d }" % (idea, days)
        inner = inner[:ce] + add + "\n\t\t" + inner[ce:]
        t = t[:b + 1] + inner + t[e:]
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)

print("done")
