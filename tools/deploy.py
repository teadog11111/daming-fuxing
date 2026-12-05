# -*- coding: utf-8 -*-
import os, re, io, shutil, sys, glob

SRC = r"<WORKSPACE>\ming-mod"
DSTS = [r"<MOD_DEPLOY_DIR>",
        r"<USERPROFILE>\Documents\Paradox Interactive\Hearts of Iron IV\mod\1145"]
GAME = r"<HOI4_DIR>"
PROBE = ["common/decisions/ZZZ_probe_decisions.txt",
         "common/decisions/categories/ZZZ_probe_categories.txt"]


def sync(dst):
    for dirpath, _, files in os.walk(SRC):
        rel = os.path.relpath(dirpath, SRC)
        target = os.path.join(dst, rel) if rel != "." else dst
        os.makedirs(target, exist_ok=True)
        for fn in files:
            shutil.copy2(os.path.join(dirpath, fn), os.path.join(target, fn))
    for rel in PROBE:
        p = os.path.join(dst, rel.replace("/", os.sep))
        if os.path.exists(p):
            os.remove(p)


def fix_bom(dst):
    for rel in ["localisation/simp_chinese/MING_l_simp_chinese.yml",
                "localisation/english/MING_l_english.yml"]:
        p = os.path.join(dst, rel.replace("/", os.sep))
        text = io.open(p, encoding="utf-8-sig").read()
        io.open(p, "w", encoding="utf-8-sig", newline="\n").write(text)
    # script files must not start with a BOM
    for dirpath, _, files in os.walk(dst):
        for fn in files:
            if not fn.endswith(".txt"):
                continue
            p = os.path.join(dirpath, fn)
            data = open(p, "rb").read()
            if data.startswith(b"\xef\xbb\xbf"):
                open(p, "wb").write(data[3:])
                print("stripped BOM:", os.path.relpath(p, dst))


def strip_comments(t):
    return "\n".join(l.split("#")[0] for l in t.splitlines())


def main():
    for d in DSTS:
        sync(d)
        fix_bom(d)
    print("synced")

    root = DSTS[0]
    ok = True

    focus_file = io.open(os.path.join(root, "common", "national_focus", "MING_divine_focus.txt"), encoding="utf-8").read()
    focus_ids = re.findall(r"^\s*id = (MING_[A-Za-z0-9_]+)\s*$", focus_file, re.M)
    print("focuses:", len(focus_ids))
    if len(focus_ids) != len(set(focus_ids)):
        print("DUPLICATE FOCUS IDS")
        ok = False

    refs = re.findall(r"prerequisite = \{ ([^}]+) \}", focus_file)
    all_refs = []
    for r in refs:
        all_refs += re.findall(r"focus = (MING_[A-Za-z0-9_]+)", r)
    miss = [r for r in all_refs if r not in focus_ids]
    if miss:
        print("BAD PREREQ:", miss)
        ok = False

    # ideas
    idea_ids = []
    for p in glob.glob(os.path.join(root, "common", "ideas", "*.txt")):
        txt = io.open(p, encoding="utf-8").read()
        idea_ids += re.findall(r"^\s*((?:MING_|CHI_)[A-Za-z0-9_]+) = \{", txt, re.M)
    print("ideas:", len(idea_ids))
    used = re.findall(r"add_ideas = (MING_[A-Za-z0-9_]+)", focus_file + io.open(os.path.join(root, "events", "MING_events.txt"), encoding="utf-8").read())
    miss = [u for u in used if u not in idea_ids]
    if miss:
        print("UNKNOWN IDEAS:", miss)
        ok = False

    # loc keys
    def read_all(sub):
        d = os.path.join(root, "localisation", sub)
        return "\n".join(io.open(os.path.join(d, f), encoding="utf-8-sig").read()
                         for f in sorted(os.listdir(d)) if f.endswith(".yml"))

    loc_zh = read_all("simp_chinese")
    loc_en = read_all("english")
    for label, loc in (("zh", loc_zh), ("en", loc_en)):
        keys = set(re.findall(r"^\s*([A-Za-z0-9_.]+):\d*\s", loc, re.M))
        need = []
        for i in focus_ids:
            need += [i, i + "_desc"]
        for i in idea_ids:
            need += [i, i + "_desc"]
        need += ["MING_%d_%s" % (n, s) for n in range(1, 28) for s in ["t", "d", "a"]]
        need += ["MING_tiangong_cat", "MING_fund_tiangong", "MING_recruit_artisans", "MING_forge_divine_arms"]
        need += ["MING_reform_cat", "MING_purge_inefficiency", "MING_reform_army",
                 "MING_currency_reform", "MING_abrogate_nine_powers"]
        miss = [k for k in need if k not in keys]
        if miss:
            print("MISSING LOC (%s):" % label, miss[:12], "..." if len(miss) > 12 else "")
            ok = False

    # icons
    gfx_path = os.path.join(root, "interface", "MING_icons.gfx")
    if os.path.exists(gfx_path):
        gfx = io.open(gfx_path, encoding="utf-8").read()
        sprites = set(re.findall(r'name = "([A-Za-z0-9_]+)"', gfx))
        bad = [i for i in re.findall(r"icon = (GFX_MINGf_[0-9]+)", focus_file) if i not in sprites]
        if bad:
            print("BAD FOCUS ICONS:", set(bad))
            ok = False

    # tree id used by load_focus_tree
    ev = io.open(os.path.join(root, "events", "MING_events.txt"), encoding="utf-8").read()
    m = re.findall(r"tree = ([a-z0-9_]+)", ev)
    if "ming_divine_focus" not in m:
        print("load_focus_tree missing/incorrect:", m)
        ok = False

    # braces
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".txt"):
                continue
            body = strip_comments(io.open(os.path.join(dirpath, fn), encoding="utf-8").read())
            if body.count("{") != body.count("}"):
                print("BRACE MISMATCH:", fn, body.count("{"), body.count("}"))
                ok = False

    print("CHECK:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
