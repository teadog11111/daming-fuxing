# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()

# 1) guard puppet effects: skip if already a subject
for target in ("TIB", "SIK", "SND", "XSM", "YUN", "GXC", "MEN"):
    pat = r"(?m)^\t*puppet = %s\n" % target
    if re.search(pat, t):
        t = re.sub(pat, "\t\t\tif = { limit = { country_exists = %s %s = { is_subject = no } } puppet = %s }\n" % (target, target, target), t)
        print("guarded puppet", target)

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)

# 2) texticons for custom battalions (reuse vanilla cavalry icon texture)
GFX = os.path.join(MOD, "interface", "decisions.gfx")
g = io.open(GFX, encoding="utf-8").read().rstrip()
if g.endswith("}"):
    add = ""
    for uid in ("MING_shenjiying", "MAN_banner_cavalry"):
        name = "GFX_unit_%s_icon_small" % uid
        if name in g:
            continue
        add += ('\tspriteType = {\n\t\tname = "%s"\n\t\ttexturefile = "gfx/texticons/unit_cavalry_icon_small.dds"\n'
                '\t\tlegacy_lazy_load = no\n\t\tnoOfFrames = 2\n\t}\n' % name)
    if add:
        g = g[:-1] + "\n" + add + "}\n"
        io.open(GFX, "w", encoding="utf-8", newline="\n").write(g)
print("texticons patched")
