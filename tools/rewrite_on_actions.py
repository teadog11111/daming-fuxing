# -*- coding: utf-8 -*-
import io, os

MOD = r"<WORKSPACE>\ming-mod"
P = os.path.join(MOD, "common", "on_actions", "MING_on_actions.txt")

T = "\t\t\t"
lines = []
lines.append("on_actions = {")
lines.append("\ton_monthly = {")
lines.append("\t\teffect = {")
# original economy drift (Ming only)
lines += [
    T + "if = {",
    T + "\tlimit = { has_country_flag = MING_restored }",
    T + "\tadd_to_variable = { MING_debt = 2 }",
    T + "\tif = { limit = { check_variable = { var = MING_debt value > 60 } } add_to_variable = { MING_inflation = 1 } }",
    T + "}",
    T + "if = {",
    T + "\tlimit = { has_country_flag = MING_restored check_variable = { var = MING_debt value > 79 } NOT = { has_country_flag = MING_fiscal_crisis } }",
    T + "\tset_country_flag = MING_fiscal_crisis",
    T + "\tcountry_event = MING.86",
    T + "}",
    T + "if = {",
    T + "\tlimit = { has_country_flag = MING_restored check_variable = { var = MING_inflation value > 69 } NOT = { has_country_flag = MING_inflation_crisis } }",
    T + "\tset_country_flag = MING_inflation_crisis",
    T + "\tcountry_event = MING.87",
    T + "}",
]

STATE = ["MING_state_crown", "MING_state_army", "MING_state_scholar", "MING_state_balanced",
         "MING_state_orth_low", "MING_state_orth_mid", "MING_state_orth_high", "MING_state_orth_max",
         "MING_state_debt", "MING_state_infl",
         "MING_state_budget_army", "MING_state_budget_navy", "MING_state_budget_air", "MING_state_budget_balanced"]


def sync_block(gate, include_orth=False):
    b = [T + "if = {", T + "\tlimit = { %s }" % gate]
    I = T + "\t"
    for k in STATE:
        if ("orth" in k) != include_orth:
            b.append(I + "if = { limit = { has_idea = %s } remove_ideas = %s }" % (k, k))
    if not include_orth:
        # power balance
        b += [I + "if = {",
              I + "\tlimit = { check_variable = { var = MING_court_crown value > 39 } }",
              I + "\tadd_ideas = MING_state_crown",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_court_army value > 39 } }",
              I + "\tadd_ideas = MING_state_army",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_court_scholar value > 39 } }",
              I + "\tadd_ideas = MING_state_scholar",
              I + "}",
              I + "else = { add_ideas = MING_state_balanced }"]
        # debt / inflation
        b += [I + "if = { limit = { check_variable = { var = MING_debt value > 79 } } add_ideas = MING_state_debt }",
              I + "if = { limit = { check_variable = { var = MING_inflation value > 69 } } add_ideas = MING_state_infl }"]
        # budget
        b += [I + "if = {",
              I + "\tlimit = { check_variable = { var = MING_budget_army value > 49 } }",
              I + "\tadd_ideas = MING_state_budget_army",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_budget_navy value > 49 } }",
              I + "\tadd_ideas = MING_state_budget_navy",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_budget_air value > 49 } }",
              I + "\tadd_ideas = MING_state_budget_air",
              I + "}",
              I + "else = { add_ideas = MING_state_budget_balanced }"]
    else:
        b += [I + "if = {",
              I + "\tlimit = { check_variable = { var = MING_orthodoxy value > 89 } }",
              I + "\tadd_ideas = MING_state_orth_max",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_orthodoxy value > 69 } }",
              I + "\tadd_ideas = MING_state_orth_high",
              I + "}",
              I + "else_if = {",
              I + "\tlimit = { check_variable = { var = MING_orthodoxy value > 24 } }",
              I + "\tadd_ideas = MING_state_orth_mid",
              I + "}",
              I + "else = { add_ideas = MING_state_orth_low }"]
    b.append(T + "}")
    return b


lines += sync_block("has_country_flag = MING_restored", include_orth=False)
lines += sync_block("has_country_flag = MING_qm_active", include_orth=True)
lines += ["\t\t}", "\t}", "}"]
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("rewrote on_actions", len(lines))
