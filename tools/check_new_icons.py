# -*- coding: utf-8 -*-
import io, re

MOD = r"<WORKSPACE>\ming-mod"
t = io.open(MOD + r"\common\national_focus\manchukuo.txt", encoding="utf-8").read()
blocks = re.split(r"(?m)^(?=\tfocus = \{)", t)[1:]
n, old = 0, []
for b in blocks:
    m = re.search(r"id = (MAN_(?:qing|qm)\w*)\n", b)
    if not m:
        continue
    ic = re.search(r"icon = (GFX_\w+)", b)
    if ic and ic.group(1).startswith("GFX_qingf_"):
        n += 1
    else:
        old.append((m.group(1), ic.group(1) if ic else None))
print("qing new icons", n, "old", len(old))
print(old[:8])

mt = io.open(MOD + r"\common\national_focus\MING_divine_focus.txt", encoding="utf-8").read()
print("ming new icons", len(re.findall(r"icon = GFX_mingf_", mt)))
print("ming total", len(re.findall(r"(?m)^\t\tid = MING_", mt)))
