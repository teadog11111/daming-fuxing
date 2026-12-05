# -*- coding: utf-8 -*-
import glob, io, os, re

MOD = r"<WORKSPACE>\ming-mod"
GAME = r"<HOI4_DIR>"
problems = []

def read(p):
    return io.open(p, encoding="utf-8", errors="ignore").read()

# ---------- collect definitions ----------
ideas, decisions, categories, techs, units, oob = set(), set(), set(), set(), set(), set()
for p in glob.glob(MOD + r"\common\ideas\*.txt"):
    ideas |= set(re.findall(r"(?m)^\s*([A-Za-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\common\decisions\*.txt"):
    decisions |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\common\decisions\categories\*.txt"):
    categories |= set(re.findall(r"(?m)^([A-Za-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\common\technologies\*.txt"):
    techs |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\common\units\*.txt") + glob.glob(GAME + r"\common\units\*.txt"):
    units |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
for p in glob.glob(MOD + r"\history\units\*.txt"):
    oob.add(os.path.basename(p)[:-4])

# ---------- sprites ----------
sprites = set()
for p in glob.glob(MOD + r"\interface\*.gfx") + glob.glob(GAME + r"\interface\**\*.gfx", recursive=True):
    sprites |= set(re.findall(r'name = "([A-Za-z0-9_]+)"', read(p)))

# ---------- decisions ----------
for p in glob.glob(MOD + r"\common\decisions\*.txt"):
    fn = os.path.basename(p)
    t = read(p)
    first = re.search(r"(?m)^([A-Za-z0-9_]+) = \{", t)
    if first and first.group(1) not in categories:
        problems.append("undefined category %s in %s" % (first.group(1), fn))
    for icon in re.findall(r"icon = (GFX_[A-Za-z0-9_]+)", t):
        if icon not in sprites:
            problems.append("missing icon %s in %s" % (icon, fn))
    for idea in re.findall(r"add_timed_idea = \{ idea = ([A-Za-z0-9_]+)", t):
        if idea not in ideas:
            problems.append("missing timed idea %s in %s" % (idea, fn))
    for bad in ("add_army_experience", "add_navy_experience", "add_air_experience",
                "cavalry_speed_factor", "air_org_factor", "artillery_attack_factor"):
        if bad in t:
            problems.append("bad key %s in %s" % (bad, fn))
    if re.search(r"(?<![a-z_])stability [<>]", t) or re.search(r"(?<![a-z_])war_support [<>]", t):
        problems.append("invalid stability/war_support trigger in " + fn)

# ---------- scripted effects / focus refs ----------
for p in glob.glob(MOD + r"\common\scripted_effects\*.txt"):
    t = read(p)
    if t.count("{") != t.count("}"):
        problems.append("brace mismatch " + os.path.basename(p))
    for idea in re.findall(r"add_ideas = ([A-Za-z0-9_]+)", t):
        if idea not in ideas:
            problems.append("scripted effect idea missing " + idea)

focus_txt = read(MOD + r"\common\national_focus\MING_divine_focus.txt") + read(MOD + r"\common\national_focus\manchukuo.txt")
for m in re.findall(r"MING_god_awaken = yes", focus_txt):
    pass

# ---------- units / tech / oob ----------
for p in glob.glob(MOD + r"\common\technologies\*.txt"):
    t = read(p)
    for u in re.findall(r"(?m)^\t\t([A-Za-z0-9_]+)$", t):
        if u not in units:
            problems.append("enable_subunits missing unit " + u)
for p in glob.glob(MOD + r"\history\units\*.txt"):
    t = read(p)
    for u in set(re.findall(r"(?m)^\t\t([A-Za-z0-9_]+) = \{ x", t)):
        if u not in units:
            problems.append("OOB uses missing unit %s in %s" % (u, os.path.basename(p)))
    for tmpl in re.findall(r'division_template = "([^"]+)"', t):
        pass

# ---------- unit texticons ----------
for uid in ("MING_shenjiying", "MAN_banner_cavalry"):
    name = "GFX_unit_%s_icon_small" % uid
    if name not in sprites:
        problems.append("missing texticon " + name)

# ---------- traits ----------
traits = set()
for p in glob.glob(MOD + r"\common\country_leader\*.txt") + glob.glob(GAME + r"\common\country_leader\*.txt"):
    traits |= set(re.findall(r"(?m)^\t([A-Za-z0-9_]+) = \{", read(p)))
for tr in ("MING_son_of_heaven", "MING_restorer_of_ming"):
    if tr not in traits:
        problems.append("missing trait " + tr)

print("ideas", len(ideas), "decisions", len(decisions), "techs", len(techs), "units", len(units),
      "sprites", len(sprites), "problems", len(problems))
for p in problems[:30]:
    print(" -", p)
