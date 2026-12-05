# -*- coding: utf-8 -*-
import io, os, re, glob
from PIL import Image, ImageDraw

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"
SRC = r"<WORKSPACE>\build\art\ming_dragon.jpg"

im = Image.open(SRC).convert("RGB")
band = im.crop((0, 180, im.size[0], 840))

SPR = {}
for f in glob.glob(os.path.join(GAME, "interface", "**", "*.gfx"), recursive=True):
    try:
        t = io.open(f, encoding="utf-8-sig", errors="ignore").read()
    except Exception:
        continue
    for sp, tex in re.findall(r'name = "([A-Za-z0-9_]+)"[\s\S]{0,80}?texturefile = "([^"]+)"', t):
        SPR.setdefault(sp, tex)


def bg_for(w, h):
    bw, bh = band.size
    t = w / h
    if bw / bh > t:
        nw = int(bh * t)
        x = (bw - nw) // 2
        c = band.crop((x, 0, x + nw, bh))
    else:
        nh = int(bw / t)
        y = (bh - nh) // 2
        c = band.crop((0, y, bw, y + nh))
    return c.resize((w, h), Image.LANCZOS)


def emblem(src, w, h, frac):
    im = Image.open(src).convert("RGBA")
    a = im.getchannel("A")
    lum = im.convert("L")
    m2 = lum.point(lambda v: 0 if v < 55 else min(255, (v - 55) * 3))
    mask = m2 if a.getextrema()[0] > 240 else Image.composite(m2, Image.new("L", im.size, 0), a)
    bb = mask.getbbox()
    if bb:
        mask = mask.crop(bb)
    mw, mh = mask.size
    sc = min(w * frac / mw, h * frac / mh)
    mask = mask.resize((max(1, int(mw * sc)), max(1, int(mh * sc))), Image.LANCZOS)
    gold = Image.new("RGBA", mask.size, (250, 214, 130, 255))
    gold.putalpha(mask)
    return gold


def build(src, w, h, radius, frac):
    base = bg_for(w, h).convert("RGBA")
    try:
        em = emblem(src, w, h, frac)
        base.alpha_composite(em, ((w - em.size[0]) // 2, (h - em.size[1]) // 2))
    except Exception:
        pass
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=radius, outline=(190, 150, 70, 230), width=2)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    base.putalpha(m)
    return base


# focus icons
t = io.open(os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), encoding="utf-8").read()
pairs = re.findall(r'id = (MING_[A-Za-z0-9_]+)\n(?:.|\n)*?icon = (GFX_[A-Za-z0-9_]+)', t)
done, n = set(), 0
for fid, sp in pairs:
    tex = SPR.get(sp)
    if not tex or tex in done:
        continue
    done.add(tex)
    src = os.path.join(GAME, tex.replace("/", os.sep))
    dst = os.path.join(MOD, tex.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    build(src, 92, 80, 9, 0.62).save(dst)
    n += 1
print("ming focus icons", n)

# national spirit icons
ideas = io.open(os.path.join(MOD, "common", "ideas", "MING_divine_ideas.txt"), encoding="utf-8").read()
sdone, sn = set(), 0
for pic in re.findall(r"picture = ([A-Za-z0-9_]+)", ideas):
    sp = "GFX_idea_" + pic
    tex = SPR.get(sp)
    if not tex or tex in sdone:
        continue
    sdone.add(tex)
    src = os.path.join(GAME, tex.replace("/", os.sep))
    dst = os.path.join(MOD, tex.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    build(src, 60, 68, 8, 0.66).save(dst)
    sn += 1
print("ming spirit icons", sn)
