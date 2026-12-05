# -*- coding: utf-8 -*-
import glob, io, re

GAME = r"<HOI4_DIR>"
MOD = r"<WORKSPACE>\ming-mod"

names = {}
for f in glob.glob(GAME + r"\localisation\simp_chinese\*.yml"):
    t = io.open(f, encoding="utf-8-sig", errors="ignore").read()
    for m in re.finditer(r'(?m)^\s*STATE_(\d+):\s*"([^"]+)"', t):
        names[int(m.group(1))] = m.group(2)

t = io.open(MOD + r"\common\national_focus\MING_divine_focus.txt", encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)[1:]
for b in blocks:
    m = re.search(r"(?m)^\t\tid = (MING_[A-Za-z0-9_]+)", b)
    if not m:
        continue
    ids = [int(x) for x in re.findall(r"add_state_claim = (\d+)", b)]
    if ids:
        print(m.group(1), [(i, names.get(i, "?")) for i in ids])
