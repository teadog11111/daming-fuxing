# -*- coding: utf-8 -*-
import io, os, re, glob
from PIL import Image, ImageDraw, ImageFont

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"
SRC = r"<WORKSPACE>\build\art\ming_dragon.jpg"
FONT = r"<FONT_FILE>"

im = Image.open(SRC).convert("RGB")
band = im.crop((0, 180, im.size[0], 840))   # red field with the black dragon medallion

SPR = {}
for f in glob.glob(os.path.join(GAME, "interface", "**", "*.gfx"), recursive=True):
    try:
        t = io.open(f, encoding="utf-8-sig", errors="ignore").read()
    except Exception:
        continue
    for sp, tex in re.findall(r'name = "([A-Za-z0-9_]+)"[\s\S]{0,80}?texturefile = "([^"]+)"', t):
        SPR.setdefault(sp, tex)

vals = {}
for p in glob.glob(os.path.join(MOD, "localisation", "simp_chinese", "*.yml")):
    try:
        txt = io.open(p, encoding="utf-8-sig", errors="ignore").read()
    except Exception:
        continue
    vals.update(dict(re.findall(r'^\s*([A-Za-z0-9_]+):\s*"(.*)"$', txt, re.M)))

STOP = set("大明帝国之的与和朝政")


def pick_char(name):
    for c in name:
        if c not in STOP and "\u4e00" <= c <= "\u9fff":
            return c
    return name[:1] if name else "明"


def bg_for(w, h):
    bw, bh = band.size
    target = w / h
    if bw / bh > target:
        nw = int(bh * target)
        x = (bw - nw) // 2
        c = band.crop((x, 0, x + nw, bh))
    else:
        nh = int(bw / target)
        y = (bh - nh) // 2
        c = band.crop((0, y, bw, y + nh))
    return c.resize((w, h), Image.LANCZOS)


def icon(ch, w=92, h=80):
    base = bg_for(w, h).convert("RGBA")
    d = ImageDraw.Draw(base)
    d.rectangle([1, 1, w - 2, h - 2], outline=(190, 150, 70, 230), width=2)
    # small gold char badge bottom-right
    s = 26
    bx, by = w - s - 4, h - s - 4
    d.rounded_rectangle([bx, by, bx + s, by + s], radius=6, fill=(24, 10, 8, 220), outline=(190, 150, 70, 230), width=1)
    f = ImageFont.truetype(FONT, int(s * 0.74))
    b = d.textbbox((0, 0), ch, font=f)
    tx = bx + (s - (b[2] - b[0])) // 2 - b[0]
    ty = by + (s - (b[3] - b[1])) // 2 - b[1]
    d.text((tx, ty), ch, font=f, fill=(240, 205, 120, 255))
    return base


t = io.open(os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), encoding="utf-8").read()
pairs = re.findall(r'id = (MING_[A-Za-z0-9_]+)\n(?:.|\n)*?icon = (GFX_[A-Za-z0-9_]+)', t)
done, n = set(), 0
for fid, sp in pairs:
    tex = SPR.get(sp)
    if not tex or tex in done:
        continue
    done.add(tex)
    dst = os.path.join(MOD, tex.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    icon(pick_char(vals.get(fid, "明"))).save(dst)
    n += 1
print("ming red-dragon icons:", n)
