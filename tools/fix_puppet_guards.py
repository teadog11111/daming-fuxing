# -*- coding: utf-8 -*-
import io, os, re

MOD = r"<WORKSPACE>\ming-mod"
TP = os.path.join(MOD, "common", "national_focus", "MING_divine_focus.txt")
t = io.open(TP, encoding="utf-8").read()

t = t.replace("if = {limit={country_exists=TIB} puppet=TIB}",
              "if = { limit = { country_exists = TIB TIB = { is_subject = no } } puppet = TIB }")
t = t.replace("if = {limit={country_exists=SIA} puppet=SIA}",
              "if = { limit = { country_exists = SIA SIA = { is_subject = no } } puppet = SIA }")
t = t.replace("if = { limit = { country_exists = TIB TIB = { NOT = { is_puppet_of = ROOT } } } puppet = TIB }",
              "if = { limit = { country_exists = TIB TIB = { is_subject = no } } puppet = TIB }")

io.open(TP, "w", encoding="utf-8", newline="\n").write(t)
print("puppet guards:", t.count("is_subject = no"))
