# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()

NORTH = [608, 609, 610, 611, 614, 615, 616, 597, 607, 621, 622, 617, 618, 619]
SOUTH = [591, 592, 593, 594, 595, 596, 598, 599, 600, 601, 602, 603, 604, 605, 606, 613, 620]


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


def add_cores(fid, states):
    global t
    i = t.find("id = %s" % fid)
    cr = t.find("completion_reward = {", i)
    b = t.find("{", cr)
    e = find_block(t, b)
    inner = t[b + 1:e]
    existing = set(int(x) for x in re.findall(r"add_state_core = (\d+)", inner))
    missing = [s for s in states if s not in existing]
    if not missing:
        return
    add = "\n" + "\n".join("\t\t\tadd_state_core = %d" % s for s in missing) + "\n\t\t"
    t = t[:b + 1] + inner + add + t[e:]


add_cores("MING_retake_north", NORTH)
add_cores("MING_retake_south", SOUTH)
add_cores("MING_recover_hongkong", [592, 593])

# 恢复港澳：英葡控制时直接取得州所有权（港澳无独立州）
i = t.find("id = MING_recover_hongkong")
cr = t.find("completion_reward = {", i)
b = t.find("{", cr)
e = find_block(t, b)
inner = t[b + 1:e]
if "transfer_state = 592" not in inner:
    add = """
			if = { limit = { country_exists = ENG ENG = { controls_state = 592 } } transfer_state = 592 add_state_core = 592 }
			if = { limit = { country_exists = POR POR = { controls_state = 592 } } transfer_state = 592 add_state_core = 592 }
			if = { limit = { country_exists = ENG ENG = { controls_state = 593 } } transfer_state = 593 add_state_core = 593 }
			if = { limit = { country_exists = POR POR = { controls_state = 593 } } transfer_state = 593 add_state_core = 593 }
		"""
    t = t[:b + 1] + inner + add + t[e:]

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("cores and hongkong transfer added")
