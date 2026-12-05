# -*- coding: utf-8 -*-
import glob, io, os, re

MOD = r"<WORKSPACE>\ming-mod"

# ---------- 1. repair mangled triggers, idempotently ----------
p = os.path.join(MOD, "common", "decisions", "MING_god_decisions.txt")
t = io.open(p, encoding="utf-8").read()
t = re.sub(r"has_(?:has_)*stability", "has_stability", t)
t = re.sub(r"has_(?:has_)*war_support", "has_war_support", t)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("triggers repaired")

# ---------- 2. dedupe modifier keys inside idea blocks ----------
for p in glob.glob(os.path.join(MOD, "common", "ideas", "*.txt")):
    t = io.open(p, encoding="utf-8").read()
    orig = t

    def dedupe(block):
        lines = block.split("\n")
        seen = {}
        order = []
        for ln in lines:
            m = re.match(r"\s*([a-z][a-z0-9_]+)\s*=", ln)
            if m:
                if m.group(1) in seen:
                    seen[m.group(1)] = ln
                    continue
                seen[m.group(1)] = ln
                order.append(m.group(1))
            elif ln.strip():
                order.append(None)
        out = []
        for key in order:
            if key is None:
                out.append("")
            else:
                out.append(seen[key])
        return "\n".join([x for x in out if x is not None or True])

    def fix(m):
        inner = m.group(1)
        lines = inner.split("\n")
        last = {}
        seq = []
        for ln in lines:
            mm = re.match(r"(\s*)([a-z][a-z0-9_]+)\s*=\s*(.+)", ln)
            if mm:
                key = mm.group(2)
                if key in last:
                    # replace previous occurrence in seq
                    for i, old in enumerate(seq):
                        if old and old[0] == key:
                            seq[i] = (key, ln)
                            break
                else:
                    seq.append((key, ln))
                    last[key] = True
            elif ln.strip():
                seq.append((None, ln))
        return "modifier = {" + "\n".join(x[1] for x in seq) + "}"

    t = re.sub(r"modifier = \{([^}]*)\}", fix, t)
    if t != orig:
        io.open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("dedupe", os.path.basename(p))

# ---------- 3. traits: add ideology ----------
p = os.path.join(MOD, "events", "MING_events.txt")
t = io.open(p, encoding="utf-8").read()
i = t.find("id = MING.28")
e = t.find("country_event", i + 10)
seg = t[i:e if e > 0 else len(t)]
new = seg
for line in ("remove_trait", "add_trait"):
    new = re.sub(r"(%s = \{\n\t\t\t\ttrait = [A-Za-z0-9_]+\n)" % line,
                 r"\1\t\t\t\tideology = despotism\n", new)
if new != seg:
    t = t[:i] + new + t[e if e > 0 else len(t):]
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("trait ideology added")

# ---------- 4. remove invalid support artillery from OOB ----------
p = os.path.join(MOD, "history", "units", "MING_divine_guard.txt")
t = io.open(p, encoding="utf-8").read()
t = re.sub(r"(?m)^\t\tartillery = \{ x = 0 y = 1 \}\n", "", t)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("oob support fixed")
