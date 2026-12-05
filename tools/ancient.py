# -*- coding: utf-8 -*-
import io, os, re, ctypes, glob

ROOT = r"<WORKSPACE>\ming-mod"
CT = ctypes.windll.kernel32
OVERRIDE = {"明": "朙", "吃": "喫", "肉": "宍"}


def trad(s):
    buf = ctypes.create_unicode_buffer(len(s) * 2 + 16)
    CT.LCMapStringW(0x0804, 0x04000000, s, -1, buf, len(buf))
    return "".join(OVERRIDE.get(ch, ch) for ch in buf.value)


def parse(path):
    text = io.open(path, encoding="utf-8-sig").read()
    lines = text.splitlines()
    header = lines[0].strip()
    keys, order = {}, []
    for line in lines[1:]:
        m = re.match(r'^\s*([A-Za-z0-9_.]+):\s*"(.*)"\s*$', line)
        if m:
            k, v = m.group(1), m.group(2)
            if k.endswith("_normal") or k.endswith("_ancient"):
                continue
            assert "." not in k, "dotted key " + k
            assert k not in keys, "duplicate base key " + k
            keys[k] = v
            order.append(k)
    return header, keys, order


def write_loc(path, header, keys, order, lang):
    out = [header]
    for k in order:
        v = keys[k]
        out.append(' %s: "%s"' % (k, v))
        out.append(' %s_normal: "%s"' % (k, v))
        out.append(' %s_ancient: "%s"' % (k, trad(v) if lang == "zh" else v))
    io.open(path, "w", encoding="utf-8-sig", newline="\n").write("\n".join(out) + "\n")


def main():
    zdir = os.path.join(ROOT, "localisation", "simp_chinese")
    edir = os.path.join(ROOT, "localisation", "english")
    all_keys, seen = [], set()
    for zh in sorted(glob.glob(os.path.join(zdir, "MING_*simp_chinese.yml"))):
        en = os.path.join(edir, os.path.basename(zh).replace("l_simp_chinese", "l_english"))
        hz, kz, oz = parse(zh)
        he, ke, oe = parse(en)
        assert oz == oe, "key sets differ: " + zh
        for k in oz:
            assert k not in seen, "duplicate key " + k
            seen.add(k)
            all_keys.append(k)
        write_loc(zh, hz, kz, oz, "zh")
        write_loc(en, he, ke, oe, "en")

    out = ["# Ancient script switch: every mod key has _normal/_ancient variants."]
    for k in all_keys:
        out += ["defined_text = {", "\tname = %s" % k,
                "\ttext = {", "\t\ttrigger = { has_global_flag = MING_ancient_script }",
                "\t\tlocalization_key = %s_ancient" % k, "\t}",
                "\ttext = {", "\t\tlocalization_key = %s_normal" % k, "\t}", "}", ""]
    sl = os.path.join(ROOT, "common", "scripted_localisation", "MING_ancient_loc.txt")
    os.makedirs(os.path.dirname(sl), exist_ok=True)
    io.open(sl, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("keys:", len(all_keys))
    print("sample:", all_keys[5], "->", trad(kz.get(all_keys[5], "")))


if __name__ == "__main__":
    main()
