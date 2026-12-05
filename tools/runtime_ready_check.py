# -*- coding: utf-8 -*-
import io, os, re, glob

MOD = r"<WORKSPACE>\ming-mod"
problems = []

# 1 decisions category wrappers
cats = set()
for f in glob.glob(os.path.join(MOD, "common", "decisions", "categories", "*.txt")):
    cats |= set(re.findall(r"(?m)^([A-Za-z0-9_]+) = \{", io.open(f, encoding="utf-8").read()))
for f in glob.glob(os.path.join(MOD, "common", "decisions", "*.txt")):
    t = io.open(f, encoding="utf-8").read()
    first = re.search(r"(?m)^([A-Za-z0-9_]+) = \{", t)
    if not first:
        problems.append("no category in " + os.path.basename(f))
    elif first.group(1) not in cats:
        problems.append("undefined category %s in %s" % (first.group(1), os.path.basename(f)))

# 2 banned tokens anywhere
BAD = ("military_intel", "MING_shenji_equipment")
for f in glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True):
    t = io.open(f, encoding="utf-8", errors="ignore").read()
    for b in BAD:
        if b in t:
            problems.append("%s in %s" % (b, os.path.relpath(f, MOD)))

# 3 modifier as effect
MODS = ("political_power_gain", "army_org_factor", "navy_org_factor", "air_org_factor",
        "research_speed_factor", "production_speed_buildings_factor",
        "production_factory_efficiency_gain_factor")
for f in glob.glob(os.path.join(MOD, "common", "national_focus", "*.txt")) + glob.glob(os.path.join(MOD, "common", "decisions", "*.txt")) + glob.glob(os.path.join(MOD, "events", "*.txt")):
    t = io.open(f, encoding="utf-8", errors="ignore").read()
    for m in MODS:
        if re.search(r"(?m)^\t+%s = -?\d" % m, t):
            problems.append("modifier-as-effect %s in %s" % (m, os.path.basename(f)))

# 4 sprite definitions + textures
gfx_path = os.path.join(MOD, "interface", "decisions.gfx")
gfx = io.open(gfx_path, encoding="utf-8").read()
if gfx.count("{") != gfx.count("}"):
    problems.append("decisions.gfx brace mismatch")
defs = dict(re.findall(r'name = "(GFX_[A-Za-z0-9_]+)"\s*\n\s*texturefile = "([^"]+)"', gfx))
print("sprite defs", len(defs))
for f, tree in (("MING", os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")),
                ("QING", os.path.join(MOD, "common", "national_focus", "manchukuo.txt"))):
    t = io.open(tree, encoding="utf-8").read()
    icons = set(re.findall(r"icon = (GFX_(?:mingf|qingf)_\d+)", t))
    for ic in icons:
        tex = defs.get(ic)
        if not tex:
            problems.append("sprite missing " + ic)
            continue
        if not os.path.exists(os.path.join(MOD, tex.replace("/", os.sep))):
            problems.append("texture missing " + tex)
    print(f, "dedicated icons", len(icons))

# 5 vanilla textures untouched: mod may not contain original goal dds
vanilla_over = [p for p in glob.glob(os.path.join(MOD, "gfx", "interface", "goals", "**", "*.dds"), recursive=True)
                if "MING_ic" not in p and "QING_ic" not in p]
if vanilla_over:
    problems.append("vanilla texture overrides left: %d" % len(vanilla_over))

print("PROBLEMS", len(problems))
for p in problems[:20]:
    print(" -", p)
