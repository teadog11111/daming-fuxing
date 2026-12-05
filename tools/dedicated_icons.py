# -*- coding: utf-8 -*-
"""Create dedicated icon sprites for Ming and Qing (no shared vanilla textures)."""
import io, os, re, glob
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


MING_BAND = band(MING_SRC, 180, 840)
QING_BAND = band(QING_SRC, 0, Image.open(QING_SRC).size[1])


def bg_for(src_band, w, h):
    bw, bh = src_band.size
    t = w / h
    if bw / bh > t:
        nw = int(bh * t)
        x = (bw - nw) // 2
        c = src_band.crop((x, 0, x + nw, bh))
    else:
        nh = int(bw / t)
        y = (bh - nh) // 2
        c = src_band.crop((0, y, bw, y + nh))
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


def make(src_band, emblem_src, w=92, h=80):
    base = bg_for(src_band, w, h).convert("RGBA")
    try:
        em = emblem(emblem_src, w, h, 0.60)
        base.alpha_composite(em, ((w - em.size[0]) // 2, (h - em.size[1]) // 2))
    except Exception:
        pass
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=9, outline=(200, 160, 80, 235), width=2)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=9, fill=255)
    base.putalpha(m)
    return base


def tree_icons(path, prefix):
    t = io.open(path, encoding="utf-8").read()
    pairs = re.findall(r'id = ([A-Za-z0-9_]+)\n(?:.|\n)*?icon = (GFX_[A-Za-z0-9_]+)', t)
    out = []
    for fid, sp in pairs:
        if fid.startswith(prefix):
            out.append((fid, sp))
    return out


new_sprites = []
for tag, tree_path, idprefix, band_img, newdir in (
        ("MING", os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), "MING_", MING_BAND, "gfx/interface/goals/MING_ic"),
        ("QING", os.path.join(MOD, "common", "national_focus", "manchukuo.txt"), "MAN_qing", QING_BAND, "gfx/interface/goals/QING_ic")):
    if tag == "QING":
        items = [(f, s) for f, s in tree_icons(tree_path, "MAN_") if f.startswith(("MAN_qing", "MAN_qm"))]
    else:
        items = tree_icons(tree_path, idprefix)
    for n, (fid, old) in enumerate(items, 1):
        spname = "GFX_%sf_%03d" % (tag.lower(), n)
        tex = "%s/%s.dds" % (newdir, spname)
        dst = os.path.join(MOD, tex.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        oldtex = SPR.get(old)
        src = os.path.join(GAME, oldtex.replace("/", os.sep)) if oldtex else ""
        make(band_img, src).save(dst)
        new_sprites.append((spname, tex))

# append definitions into a copy of interface/goals.gfx
goals = io.open(os.path.join(GAME, "interface", "decisions.gfx"), encoding="utf-8-sig", errors="ignore").read().rstrip()
assert goals.endswith("}")
body = "\n" + "\n".join(
    '\tspriteType = {\n\t\tname = "%s"\n\t\ttexturefile = "%s"\n\t}' % (n, t) for n, t in new_sprites
) + "\n"
goals = goals[:-1] + body + "}\n"
os.makedirs(os.path.join(MOD, "interface"), exist_ok=True)
io.open(os.path.join(MOD, "interface", "decisions.gfx"), "w", encoding="utf-8", newline="\n").write(goals)

# point focuses to the new sprites
for tag, tree_path, idprefix in (
        ("MING", os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), "MING_"),
        ("QING", os.path.join(MOD, "common", "national_focus", "manchukuo.txt"), "MAN_qing")):
    if tag == "QING":
        items = [(f, s) for f, s in tree_icons(tree_path, "MAN_") if f.startswith(("MAN_qing", "MAN_qm"))]
    else:
        items = tree_icons(tree_path, idprefix)
    t = io.open(tree_path, encoding="utf-8").read()
    for n, (fid, old) in enumerate(items, 1):
        spname = "GFX_%sf_%03d" % (tag.lower(), n)
        # replace the icon line inside this focus block
        pat = re.compile(r'(id = %s\n(?:.|\n)*?icon = )GFX_[A-Za-z0-9_]+' % re.escape(fid))
        t = pat.sub(lambda m: m.group(1) + spname, t, count=1)
    io.open(tree_path, "w", encoding="utf-8", newline="\n").write(t)

print("new sprites", len(new_sprites))
