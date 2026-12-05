# -*- coding: utf-8 -*-
import io, os, re, glob, collections
from PIL import Image

GAME = r"<HOI4_DIR>"
BUILD = r"<WORKSPACE>\build"
MOD = os.path.join(BUILD, "..", "ming-mod")
ART = os.path.join(BUILD, "art", "combo_gold3")

# sprite -> texturefile
gfx = io.open(os.path.join(GAME, "interface", "goals.gfx"), encoding="utf-8-sig").read()
SPRITE = dict(re.findall(r'name = "(GFX_goal_[A-Za-z0-9_]+)"\s*\n\s*texturefile = "([^"]+)"', gfx))

# focus id -> vanilla sprite
FOCUS = {}
for p in glob.glob(os.path.join(BUILD, "gen", "data_*.py")):
    for fid, icon in re.findall(r'id="(MING_[A-Za-z0-9_]+)", icon="(GFX_[A-Za-z0-9_]+)"', io.open(p, encoding="utf-8-sig").read()):
        FOCUS[fid] = icon

targets = {}
for fid, sp in FOCUS.items():
    tex = SPRITE.get(sp)
    src = os.path.join(ART, fid + ".tga")
    if tex and os.path.exists(src):
        targets.setdefault(tex, []).append(fid)

dup = {k: v for k, v in targets.items() if len(v) > 1}
print("textures:", len(targets), "shared:", len(dup))
for k, v in list(dup.items())[:5]:
    print("  shared", k, v)

n = 0
for tex, ids in targets.items():
    src = os.path.join(ART, ids[0] + ".tga")
    dst = os.path.join(MOD, tex.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.open(src).convert("RGBA").save(dst)
    n += 1
print("written", n)
