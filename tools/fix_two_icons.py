# -*- coding: utf-8 -*-
import io, re, os, glob
from PIL import Image, ImageDraw

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"
MING_SRC = r"<WORKSPACE>\build\art\ming_dragon.jpg"
QING_SRC = r"<WORKSPACE>\build\art\qing_flag.jpg"

SPR = {}
for f in glob.glob(os.path.join(GAME, "interface", "**", "*.gfx"), recursive=True):
    try:
        t = io.open(f, encoding="utf-8-sig", errors="ignore").read()
    except Exception:
        continue
    for sp, tex in re.findall(r'name = "([A-Za-z0-9_]+)"[\s\S]{0,80}?texturefile = "([^"]+)"', t):
        SPR.setdefault(sp, tex)


def band(src, top, bottom):
    im = Image.open(src).convert("RGB")
    return im.crop((0, top, im.size[0], bottom))


def bg_for(b, w, h):
    bw, bh = b.size
    t = w / h
    if bw / bh > t:
        nw = int(bh * t)
        x = (bw - nw) // 2
        c = b.crop((x, 0, x + nw, bh))
    else:
        nh = int(bw / t)
        y = (bh - nh) // 2
        c = b.crop((0, y, bw, y + nh))
    return c.resize((w, h), Image.LANCZOS)


def make(b, emblem_src):
    w, h = 92, 80
    base = bg_for(b, w, h).convert("RGBA")
    try:
        im = Image.open(emblem_src).convert("RGBA")
        a = im.getchannel("A")
        lum = im.convert("L")
        m2 = lum.point(lambda v: 0 if v < 55 else min(255, (v - 55) * 3))
        mask = m2 if a.getextrema()[0] > 240 else Image.composite(m2, Image.new("L", im.size, 0), a)
        bb = mask.getbbox()
        if bb:
            mask = mask.crop(bb)
        mw, mh = mask.size
        sc = min(w * 0.60 / mw, h * 0.60 / mh)
        mask = mask.resize((max(1, int(mw * sc)), max(1, int(mh * sc))), Image.LANCZOS)
        gold = Image.new("RGBA", mask.size, (250, 214, 130, 255))
        gold.putalpha(mask)
        base.alpha_composite(gold, ((w - gold.size[0]) // 2, (h - gold.size[1]) // 2))
    except Exception:
        pass
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=9, outline=(200, 160, 80, 235), width=2)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=9, fill=255)
    base.putalpha(m)
    return base


jobs = [
    ("MING", MOD + r"\common\national_focus\MING_divine_focus.txt", "MING_divine_blood", "GFX_mingf_116",
     "gfx/interface/goals/MING_ic/GFX_mingf_116.dds", band(MING_SRC, 180, 840)),
    ("QING", MOD + r"\common\national_focus\manchukuo.txt", "MAN_qing_restore_court", "GFX_qingf_051",
     "gfx/interface/goals/QING_ic/GFX_qingf_051.dds", Image.open(QING_SRC).convert("RGB")),
]

gfx = io.open(MOD + r"\interface\decisions.gfx", encoding="utf-8").read().rstrip()
assert gfx.endswith("}")
add = ""
for tag, tp, fid, spname, rel, b in jobs:
    dst = os.path.join(MOD, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    old = re.search(r'id = %s\n(?:.|\n)*?icon = (GFX_[A-Za-z0-9_]+)' % fid, io.open(tp, encoding="utf-8").read())
    oldsp = old.group(1) if old else None
    oldtex = SPR.get(oldsp) if oldsp else None
    src = os.path.join(GAME, oldtex.replace("/", os.sep)) if oldtex else ""
    make(b, src).save(dst)
    add += '\tspriteType = {\n\t\tname = "%s"\n\t\ttexturefile = "%s"\n\t}\n' % (spname, rel)
    t = io.open(tp, encoding="utf-8").read()
    pat = re.compile(r'(id = %s\n(?:\t\t[^\n]*\n)*?\t\ticon = )GFX_[A-Za-z0-9_]+' % re.escape(fid))
    t2 = pat.sub(lambda m: m.group(1) + spname, t, count=1)
    if t2 == t:
        t2 = re.sub(r'(id = %s\n\s*icon = )GFX_[A-Za-z0-9_]+' % re.escape(fid), lambda m: m.group(1) + spname, t, count=1)
    io.open(tp, "w", encoding="utf-8", newline="\n").write(t2)
    print(fid, "->", spname, "replaced", t2 != t)

gfx = gfx[:-1] + "\n" + add + "}\n"
io.open(MOD + r"\interface\decisions.gfx", "w", encoding="utf-8", newline="\n").write(gfx)
print("sprite defs appended")
