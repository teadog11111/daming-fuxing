# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()


def chain(states, owners):
    out, first = [], True
    for o in owners:
        s = states[0]
        kw = "if" if first else "else_if"
        first = False
        out.append("\t\t\t%s = { limit = { country_exists = %s %s = { controls_state = %d } } create_wargoal = { type = take_claimed_state target = %s } }" % (kw, o, o, s, o))
        for s in states[1:]:
            out.append("\t\t\telse_if = { limit = { country_exists = %s %s = { controls_state = %d } } create_wargoal = { type = take_claimed_state target = %s } }" % (o, o, s, o))
    return out


def replace_focus(fid, lines):
    global t
    i = t.find("id = %s" % fid)
    if i < 0:
        print("missing", fid)
        return
    cr = t.find("completion_reward = {", i)
    depth = 0
    j = cr + len("completion_reward = ")
    for k in range(j, len(t)):
        if t[k] == "{":
            depth += 1
        elif t[k] == "}":
            depth -= 1
            if depth == 0:
                close = k
                break
    block = t[cr:close + 1]
    kept = [ln for ln in block.split("\n") if "create_wargoal" not in ln]
    block = "\n".join(kept)
    block = block.rstrip()
    assert block.endswith("}")
    block = block[:-1].rstrip("\n") + "\n" + "\n".join(lines) + "\n\t\t}"
    t = t[:cr] + block + t[close + 1:]


replace_focus("MING_retake_north", chain([608, 715, 716, 609], ["JAP", "PRC", "SND", "XSM", "CXB", "MAN"]))
replace_focus("MING_retake_south", chain([597, 598, 599], ["JAP", "PRC", "GXC", "YUN", "SND", "XSM"]))
replace_focus("MING_recover_hongkong", chain([597, 598], ["JAP", "ENG", "POR", "GXC"]))

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("done")
