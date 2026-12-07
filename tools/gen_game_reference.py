# -*- coding: utf-8 -*-
"""Generate a HOI4 effect / trigger / modifier reference from the local game files."""
import glob, io, os, re, collections

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"
OUT = r"<WORKSPACE>\build\ref"
os.makedirs(OUT, exist_ok=True)

KEY = re.compile(r"(?m)^\s*([a-z][a-z0-9_]+)\s*=")

# ---- effects / triggers used by vanilla scripts ----
counts = collections.Counter()
files = glob.glob(GAME + r"\common\national_focus\*.txt") + glob.glob(GAME + r"\events\*.txt") + \
        glob.glob(GAME + r"\common\decisions\*.txt") + glob.glob(GAME + r"\common\ideas\*.txt")
for p in files:
    try:
        t = io.open(p, encoding="utf-8-sig", errors="ignore").read()
    except Exception:
        continue
    for k in KEY.findall(t):
        counts[k] += 1

# ---- modifier whitelist ----
mods = collections.Counter()
for p in glob.glob(GAME + r"\common\ideas\*.txt") + glob.glob(GAME + r"\common\dynamic_modifiers\*.txt") + \
         glob.glob(GAME + r"\common\country_leader\*.txt"):
    t = io.open(p, encoding="utf-8-sig", errors="ignore").read()
    for block in re.finditer(r"modifier\s*=\s*\{([^}]*)\}", t):
        for k in KEY.findall(block.group(1)):
            mods[k] += 1
    for block in re.finditer(r"modifier\s*=\s*\{([^}]*)\}", t):
        pass
# traits use modifiers inside trait blocks too
for p in glob.glob(GAME + r"\common\country_leader\*.txt"):
    t = io.open(p, encoding="utf-8-sig", errors="ignore").read()
    for block in re.finditer(r"modifier\s*=\s*\{([^}]*)\}", t):
        for k in KEY.findall(block.group(1)):
            mods[k] += 1

# ---- our own custom entries ----
ours_effects = []
for p in glob.glob(MOD + r"\common\scripted_effects\*.txt"):
    t = io.open(p, encoding="utf-8", errors="ignore").read()
    ours_effects += re.findall(r"(?m)^([A-Z][A-Za-z0-9_]+) = \{", t)
ours_ideas = []
for p in glob.glob(MOD + r"\common\ideas\*.txt"):
    t = io.open(p, encoding="utf-8", errors="ignore").read()
    ours_ideas += re.findall(r"(?m)^\s*((?:MING_|MAN_|CHI_)[A-Za-z0-9_]+) = \{", t)

FAMOUS = ["add_ideas", "remove_ideas", "add_timed_idea", "add_political_power", "add_stability",
          "add_war_support", "add_manpower", "add_equipment_to_stockpile", "add_research_slot",
          "add_tech_bonus", "add_state_claim", "add_state_core", "add_core_of", "transfer_state",
          "create_wargoal", "puppet", "end_puppet", "release_puppet", "set_autonomy",
          "load_oob", "load_focus_tree", "complete_national_focus", "country_event", "news_event",
          "set_country_flag", "clr_country_flag", "set_variable", "add_to_variable",
          "subtract_from_variable", "set_technology", "add_intel", "add_opinion", "add_faction",
          "set_cosmetic_tag", "annex_country", "add_building_construction", "add_resource",
          "every_owned_state", "random_owned_state", "every_country", "random_country",
          "add_army_experience", "army_experience", "navy_experience", "air_experience"]

lines = []
lines.append("# HOI4 效果 / 触发器 / 修正器参考\n")
lines.append("本文件由 `tools/gen_game_reference.py` 从本地游戏文件中自动提取，用于脚本编写与校验。\n")
lines.append("## 一、常用效果（人工整理）\n")
lines.append("| 效果 | 说明 |")
lines.append("|---|---|")
for k in FAMOUS:
    lines.append("| `%s` | 原版脚本中出现 %d 次 |" % (k, counts.get(k, 0)))
lines.append("\n## 二、修正器白名单（从原版 ideas / traits / dynamic_modifiers 提取）\n")
lines.append("共 %d 个，完整列表见 `modifiers.txt`。以下为前 120 个：\n" % len(mods))
lines.append("```")
for k, v in sorted(mods.items()):
    pass
for k in sorted(mods)[:120]:
    lines.append(k)
lines.append("```")
lines.append("\n## 三、原版脚本中出现频率最高的键名（效果与触发器混合）\n")
lines.append("| 键名 | 次数 |")
lines.append("|---|---|")
for k, v in counts.most_common(120):
    lines.append("| `%s` | %d |" % (k, v))
lines.append("\n## 四、本模组自定义效果\n")
for k in sorted(set(ours_effects)):
    lines.append("- `%s`" % k)
lines.append("\n## 五、本模组自定义国家精神\n")
for k in sorted(set(ours_ideas)):
    lines.append("- `%s`" % k)
lines.append("")
io.open(os.path.join(OUT, "effects.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

io.open(os.path.join(OUT, "modifiers.txt"), "w", encoding="utf-8", newline="\n").write(
    "\n".join(sorted(mods)) + "\n")
io.open(os.path.join(OUT, "effects_raw.txt"), "w", encoding="utf-8", newline="\n").write(
    "\n".join("%s\t%d" % (k, v) for k, v in counts.most_common()) + "\n")
print("reference generated:", len(mods), "modifiers,", len(counts), "keys")
