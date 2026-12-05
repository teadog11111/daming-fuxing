# -*- coding: utf-8 -*-
import glob, io, os, re

MOD = r"<WORKSPACE>\ming-mod"

# ---- 1. exact key fixes on restored files ----
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(p, encoding="utf-8").read()
    orig = t
    t = re.sub(r"(?m)^\t+cavalry_speed_factor = [^\n]+\n", "", t)
    t = t.replace("air_org_factor =", "air_agility_factor =")
    t = re.sub(r"(?<!army_)artillery_attack_factor =", "army_attack_factor =", t)
    if t != orig:
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("fixed", os.path.basename(p))

# ---- 2. careful dedupe inside modifier blocks (keep last, preserve format) ----
def dedupe_block(block):
    lines = block.split("\n")
    seen = {}
    for i, ln in enumerate(lines):
        m = re.match(r"(\s*)([a-z][a-z0-9_]+)\s*=", ln)
        if m:
            key = m.group(2)
            if key in seen:
                prev = seen[key]
                lines[prev] = None
            seen[key] = i
    return "\n".join(l for l in lines if l is not None)


for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(p, encoding="utf-8").read()
    out = []
    pos = 0
    for m in re.finditer(r"modifier = \{([^}]*)\}", t):
        out.append(t[pos:m.start()])
        out.append("modifier = {" + dedupe_block(m.group(1)) + "}")
        pos = m.end()
    out.append(t[pos:])
    new = "".join(out)
    if new != t:
        io.open(p, "w", encoding="utf-8", newline="\n").write(new)
        print("deduped", os.path.basename(p))

# ---- 3. traits ideology (exact MING.28 definition) ----
p = os.path.join(MOD, "events", "MING_events.txt")
t = io.open(p, encoding="utf-8").read()
m = re.search(r"(?m)^\tid = MING\.28$", t)
if m:
    i = m.start()
    seg = t[i:i + 800]
    lines = seg.split("\n")
    out = []
    for ln in lines:
        out.append(ln)
        if re.match(r"\s*(remove_trait|add_trait) = \{", ln):
            pass
        if re.match(r"\s*trait = [A-Za-z0-9_]+$", ln) and "ideology" not in (out[-2] if len(out) > 1 else ""):
            out.append(ln[: len(ln) - len(ln.lstrip())] + "ideology = despotism")
    newseg = "\n".join(out)
    t = t[:i] + newseg + t[i + 800:]
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("traits patched", newseg != seg)

# ---- 4. report ----
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(p, encoding="utf-8").read()
    if t.count("{") != t.count("}"):
        print("BRACE MISMATCH", os.path.basename(p))
print("done")
