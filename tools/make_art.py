# -*- coding: utf-8 -*-
import io, os, re, glob, collections
from PIL import Image, ImageDraw, ImageFont, ImageFilter

MOD = r"<WORKSPACE>\ming-mod"
FONT = r"<FONT_FILE>"
GOLD = (232, 193, 90, 255)
GOLD_DIM = (176, 136, 52, 255)
STOP = set("大明日月华夏天朝皇帝的之与和了在有是个")

# ---------- read loc ----------
vals = {}
for p in glob.glob(os.path.join(MOD, "localisation", "simp_chinese", "*.yml")):
    text = io.open(p, encoding="utf-8-sig").read()
    vals.update(dict(re.findall(r'^\s*([A-Za-z0-9_]+):\s*"(.*)"$', text, re.M)))

tree = io.open(os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt"), encoding="utf-8").read()
focus_ids = re.findall(r'^\t\tid = (MING_[A-Za-z0-9_]+)$', tree, re.M)
ideas_txt = io.open(os.path.join(MOD, "common", "ideas", "MING_divine_ideas.txt"), encoding="utf-8").read()
idea_ids = re.findall(r"^\t\t(MING_[A-Za-z0-9_]+) = \{", ideas_txt, re.M)

freq = collections.Counter()
for k in focus_ids + idea_ids:
    for ch in vals.get(k, ""):
        if ch not in STOP and "\u4e00" <= ch <= "\u9fff":
            freq[ch] += 1


def pick(name):
    for c in name:
        if c not in STOP and "\u4e00" <= c <= "\u9fff":
            return c
    return name[:1]


def focus_icon(ch, w=92, h=80, ss=3):
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(46 * (1 - t) + 22 * t) for _ in range(3)) + (255,)
        d.line([(0, y), (W, y)], fill=c)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = int(W * 0.34)
    gd.ellipse([W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r], fill=(130, 34, 22, 130))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(W * 0.06)))
    d = ImageDraw.Draw(img)
    d.rectangle([ss, ss, W - ss, H - ss], outline=GOLD_DIM, width=ss)
    d.rectangle([4 * ss, 4 * ss, W - 4 * ss, H - 4 * ss], outline=(88, 58, 28, 255), width=max(1, ss // 2))
    m = 8 * ss
    for cx, cy in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
        r2 = 2 * ss
        d.polygon([(cx, cy - r2), (cx + r2, cy), (cx, cy + r2), (cx - r2, cy)], fill=GOLD_DIM)
    f = ImageFont.truetype(FONT, int(H * 0.52))
    b = d.textbbox((0, 0), ch, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = (W - tw) // 2 - b[0], (H - th) // 2 - b[1]
    d.text((x + 2 * ss, y + 2 * ss), ch, font=f, fill=(0, 0, 0, 170))
    d.text((x, y), ch, font=f, fill=GOLD)
    return img.resize((w, h), Image.LANCZOS)


def idea_icon(ch, w=60, h=68, ss=3):
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(34 + 18 * (1 - t)) for _ in range(3)) + (255,)
        d.line([(0, y), (W, y)], fill=c)
    r = int(W * 0.36)
    cx, cy = W // 2, H // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD_DIM, width=2 * ss)
    d.ellipse([cx - r + 3 * ss, cy - r + 3 * ss, cx + r - 3 * ss, cy + r - 3 * ss],
              outline=(72, 46, 20, 255), width=ss)
    f = ImageFont.truetype(FONT, int(H * 0.44))
    b = d.textbbox((0, 0), ch, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text(((W - tw) // 2 - b[0] + 2 * ss, (H - th) // 2 - b[1] + 2 * ss), ch, font=f, fill=(0, 0, 0, 170))
    d.text(((W - tw) // 2 - b[0], (H - th) // 2 - b[1]), ch, font=f, fill=GOLD)
    return img.resize((w, h), Image.LANCZOS)


def event_banner(title, w=210, h=176, ss=2):
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = (int(52 * (1 - t) + 14 * t), int(14 * (1 - t) + 8 * t), int(12 * (1 - t) + 8 * t), 255)
        d.line([(0, y), (W, y)], fill=c)
    # ink mountains silhouette
    import random
    random.seed(hash(title) % 10000)
    pts = [(0, H)]
    x = 0
    while x <= W:
        x += random.randint(W // 8, W // 5)
        pts.append((min(x, W), int(H * (0.62 + random.random() * 0.18))))
    pts.append((W, H))
    d.polygon(pts, fill=(22, 8, 8, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.2, H * 0.05, W * 0.8, H * 0.75], fill=(120, 30, 18, 90))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(W * 0.08)))
    d = ImageDraw.Draw(img)
    d.rectangle([ss, ss, W - ss, H - ss], outline=(150, 115, 45, 255), width=ss)
    t2 = title[:2]
    f = ImageFont.truetype(FONT, int(H * 0.36))
    b = d.textbbox((0, 0), t2, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = (W - tw) // 2 - b[0], int(H * 0.18) - b[1]
    d.text((x + 2 * ss, y + 2 * ss), t2, font=f, fill=(0, 0, 0, 180))
    d.text((x, y), t2, font=f, fill=GOLD)
    f2 = ImageFont.truetype(FONT, int(H * 0.075))
    b2 = d.textbbox((0, 0), title, font=f2)
    d.text(((W - (b2[2] - b2[0])) // 2 - b2[0], int(H * 0.72)), title, font=f2, fill=(214, 196, 160, 255))
    return img.resize((w, h), Image.LANCZOS)


def main():
    goal_dir = os.path.join(MOD, "gfx", "interface", "goals", "MING")
    idea_dir = os.path.join(MOD, "gfx", "interface", "ideas", "MING")
    evt_dir = os.path.join(MOD, "gfx", "event_pictures", "MING")
    for d in (goal_dir, idea_dir, evt_dir):
        os.makedirs(d, exist_ok=True)

    sprites = []
    for fid in focus_ids:
        ch = pick(vals.get(fid, fid))
        rel = "gfx/interface/goals/MING/%s.tga" % fid
        dst = os.path.join(MOD, rel.replace("/", os.sep))
        if not os.path.exists(dst):
            focus_icon(ch).save(dst)
        sprites.append(("GFX_MINGf_%03d" % (focus_ids.index(fid) + 1), rel))

    for iid in idea_ids:
        ch = pick(vals.get(iid, iid))
        rel = "gfx/interface/ideas/MING/%s.tga" % iid
        dst = os.path.join(MOD, rel.replace("/", os.sep))
        if not os.path.exists(dst):
            idea_icon(ch).save(dst)
        sprites.append(("GFX_idea_MINGi_%03d" % (idea_ids.index(iid) + 1), rel))

    ev_text = io.open(os.path.join(MOD, "events", "MING_events.txt"), encoding="utf-8").read()
    ev_ids = sorted(set(int(x) for x in re.findall(r"id = MING\.(\d+)", ev_text)))
    for n in ev_ids:
        title = vals.get("MING_%d_t" % n, "MING")
        rel = "gfx/event_pictures/MING/evt_%d.tga" % n
        event_banner(title).save(os.path.join(MOD, rel.replace("/", os.sep)))
        sprites.append(("GFX_MING_evt_%d" % n, rel))

    out = ["spriteTypes = {"]
    for name, rel in sprites:
        out += ['\tspriteType = {', '\t\tname = "%s"' % name,
                '\t\ttexturefile = "%s"' % rel, "\t}", ""]
    out.append("}")
    os.makedirs(os.path.join(MOD, "interface"), exist_ok=True)
    io.open(os.path.join(MOD, "interface", "MING_icons.gfx"), "w",
            encoding="utf-8", newline="\n").write("\n".join(out))
    print("icons:", len(sprites))
    # preview sheet
    prev = Image.new("RGBA", (900, 200), (20, 20, 20, 255))
    d = ImageDraw.Draw(prev)
    x = 10
    for fid in focus_ids[:6]:
        im = Image.open(os.path.join(MOD, ("gfx/interface/goals/MING/%s.tga" % fid).replace("/", os.sep)))
        prev.paste(im, (x, 10), im)
        x += 100
    x = 10
    for iid in idea_ids[:6]:
        im = Image.open(os.path.join(MOD, ("gfx/interface/ideas/MING/%s.tga" % iid).replace("/", os.sep)))
        prev.paste(im, (x, 110), im)
        x += 70
    x = 430
    for n in (1, 2, 10, 19):
        im = Image.open(os.path.join(MOD, ("gfx/event_pictures/MING/evt_%d.tga" % n).replace("/", os.sep)))
        prev.paste(im, (x, 10), im)
        x += 115
    prev.save(os.path.join(MOD, "..", "build", "icons_preview", "all_samples.png"))


if __name__ == "__main__":
    main()
