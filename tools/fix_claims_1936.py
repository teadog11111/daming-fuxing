# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()


def find_block(s, start):
    d = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return i
    return -1


def set_focus(fid, claims, owners):
    global t
    i = t.find("id = %s" % fid)
    cr = t.find("completion_reward = {", i)
    b = t.find("{", cr)
    e = find_block(t, b)
    inner = t[b + 1:e]
    inner = re.sub(r"(?m)^\t*add_state_claim = \d+\n", "", inner)
    inner = re.sub(r"(?m)^\t*add_state_core = \d+\n", "", inner)
    inner = "\n".join(ln for ln in inner.split("\n") if "create_wargoal" not in ln)

    add = ["\t\t\tadd_state_claim = %d" % s for s in claims]
    first = True
    for o in owners:
        conds = " ".join("%s = { controls_state = %d }" % (o, s) for s in claims)
        kw = "if" if first else "else_if"
        first = False
        add.append("\t\t\t%s = { limit = { country_exists = %s OR = { %s } } create_wargoal = { type = take_claimed_state target = %s } }" % (kw, o, conds, o))

    block = inner.rstrip()
    # keep the closing brace of completion_reward
    block = block + "\n" + "\n".join(add) + "\n\t\t"
    t = t[:b + 1] + block + t[e:]


NORTH = [608, 609, 610, 611, 614, 615, 616, 597, 607, 621, 622, 617, 618, 619]
SOUTH = [591, 592, 593, 594, 595, 596, 598, 599, 600, 601, 602, 603, 604, 605, 606, 613, 620]
WARLORDS = ["JAP", "PRC", "SND", "XSM", "YUN", "GXC", "SIK", "TIB", "MEN", "MAN", "GDC"]

set_focus("MING_retake_north", NORTH, WARLORDS)
set_focus("MING_retake_south", SOUTH, WARLORDS)
set_focus("MING_recover_hongkong", [592, 593], ["JAP", "ENG", "POR", "GXC", "GDC"])

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("claims per 1936 map: north", len(NORTH), "south", len(SOUTH))
