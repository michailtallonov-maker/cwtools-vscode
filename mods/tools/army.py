"""Армия Республики: единый дебафф «Военная дезорганизация» (долги, недовольство
офицерства, местные ополчения, старое снаряжение), устаревшая авиация, шаги
их снятия по фокусам и итоговые баффы."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from army_data import AD, AO, STEPS

M = sys.argv[1]
def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

L = {}
def pct(x): return f"{round(x*100):+d}%"

# ---------------- динамические модификаторы ----------------
def dm(name, icon, vars_):
    return f"{name} = {{\n\ticon = {icon}\n\tenable = {{ always = yes }}\n" + \
        "".join(f"\t{m} = {v}\n" for v,(m,_,_) in vars_.items()) + "}\n"
w("common/dynamic_modifiers/RUS_army_dynamic_modifiers.txt",
  dm("rus_army_disarray", "GFX_idea_rus_army_disarray", AD) + "\n" +
  dm("rus_air_obsolete", "GFX_idea_rus_air_obsolete", AO))
L["rus_army_disarray"] = "Военная дезорганизация"
L["rus_army_disarray_desc"] = ("Армия Республики — наследие Гражданской войны. Казна должна союзникам по военным займам, "
  "офицеры недовольны жалованьем и слабостью власти, в автономиях стоят местные ополчения со своими командирами, "
  "а на складах — винтовки и пушки 1916 года. Каждая военная реформа понемногу исправляет положение; "
  "в конце пути из этого хаоса вырастет §GАрмия Республики§!.")
L["rus_air_obsolete"] = "Устаревшая авиация"
L["rus_air_obsolete_desc"] = ("Самолёты ВВС помнят Гражданскую войну: фанера, полотно и моторы, собранные из трофейных запчастей. "
  "Лётчиков мало, аварии часты. Отдельная программа развития авиации превратит их в §GАвиацию Республики§!.")

# ---------------- скриптовые эффекты ----------------
def clamp(v, start):
    op = ">" if start < 0 else "<"
    return f"\tif = {{ limit = {{ check_variable = {{ {v} {op} 0 }} }} set_variable = {{ {v} = 0 }} }}\n"

eff = "rus_army_setup = {\n\tif = {\n\t\tlimit = { NOT = { has_country_flag = rus_army_init } }\n\t\tset_country_flag = rus_army_init\n"
for v,(_,s,_) in {**AD, **AO}.items():
    eff += f"\t\tset_variable = {{ {v} = {s} }}\n"
eff += "\t\tadd_dynamic_modifier = { modifier = rus_army_disarray }\n\t\tadd_dynamic_modifier = { modifier = rus_air_obsolete }\n\t}\n}\n\n"

eff += "rus_ad_refresh = {\n" + "".join(clamp(v, s) for v,(_,s,_) in {**AD, **AO}.items()) + "\tforce_update_dynamic_modifier = yes\n}\n\n"

for fid, ch in STEPS.items():
    tt = f"RUS_ad_step_{fid}_tt"
    mod = "rus_air_obsolete" if ch[0][0].startswith("rus_ao") else "rus_army_disarray"
    eff += f"rus_ad_step_{fid} = {{\n\tcustom_effect_tooltip = {tt}\n\thidden_effect = {{\n"
    eff += "".join(f"\t\tadd_to_variable = {{ {v} = {d} }}\n" for v,d in ch)
    eff += "\t\trus_ad_refresh = yes\n\t}\n}\n\n"
    parts = []
    for v,d in ch:
        m, s, lab = (AD.get(v) or AO.get(v))
        parts.append(f"{lab} §G{pct(d)}§!")
    L[tt] = f"Модификатор «§Y{L[mod]}§!»: " + ", ".join(parts)

eff += """rus_settle_war_debts = {
	custom_effect_tooltip = RUS_settle_war_debts_tt
	hidden_effect = {
		set_country_flag = rus_war_debts_settled
		set_variable = { rus_ad_pp = 0 }
		set_variable = { rus_ad_cg = 0 }
		rus_ad_refresh = yes
	}
}

rus_ad_officers_honor = {
	custom_effect_tooltip = RUS_ad_officers_honor_tt
	hidden_effect = {
		add_to_variable = { rus_ad_org = 0.02 }
		add_to_variable = { rus_ad_fas = -0.01 }
		rus_ad_refresh = yes
	}
}

rus_army_disarray_clear = {
	if = {
		limit = { has_dynamic_modifier = { modifier = rus_army_disarray } }
		remove_dynamic_modifier = { modifier = rus_army_disarray }
	}
}

rus_air_obsolete_clear = {
	if = {
		limit = { has_dynamic_modifier = { modifier = rus_air_obsolete } }
		remove_dynamic_modifier = { modifier = rus_air_obsolete }
	}
}
"""
L["RUS_settle_war_debts_tt"] = "Военные долги погашены: из модификатора «§YВоенная дезорганизация§!» уходят штрафы к §Yполитической власти§! и §Yпотребительским товарам§!"
L["RUS_ad_officers_honor_tt"] = "Модификатор «§YВоенная дезорганизация§!»: организация армии §G+2%§!, рост популярности фашизма §G-1%§!"
w("common/scripted_effects/RUS_army_effects.txt", eff)

# ---------------- идеи ----------------
IF = f"{M}/common/ideas/RUS_ideas.txt"
s = open(IF, encoding="utf-8").read()
def set_mod(name, mods):
    global s
    pat = re.compile(r"(\n\t\t" + name + r" = \{.*?\n\t\t\tmodifier = \{\n)(.*?)(\n\t\t\t\})", re.S)
    assert pat.search(s), name
    s = pat.sub(lambda m: m.group(1) + "\n".join(f"\t\t\t\t{k} = {v}" for k,v in mods) + m.group(3), s, count=1)

set_mod("rus_civil_war_scars", [("production_speed_buildings_factor", -0.15), ("industrial_capacity_factory", -0.10), ("consumer_goods_factor", 0.08)])
set_mod("rus_economic_miracle_idea", [
    ("industrial_capacity_factory", 0.20), ("industrial_capacity_dockyard", 0.15),
    ("production_speed_buildings_factor", 0.25), ("consumer_goods_factor", -0.10),
    ("research_speed_factor", 0.10), ("local_resources_factor", 0.15),
    ("production_factory_max_efficiency_factor", 0.10), ("production_factory_efficiency_gain_factor", 0.15),
    ("political_power_gain", 0.25), ("stability_factor", 0.05)])
set_mod("rus_army_of_the_republic", [
    ("army_org_factor", 0.10), ("army_attack_factor", 0.10), ("army_defence_factor", 0.10),
    ("training_time_factor", -0.15), ("experience_gain_army_factor", 0.15), ("command_power_gain_mult", 0.15),
    ("supply_consumption_factor", -0.05), ("conscription_factor", 0.05)])

s = re.sub(r"\n\t\t### Армия \(генерируется\) ###.*?### Конец армии ###\n", "\n", s, flags=re.S)
blk = """
		### Армия (генерируется) ###
		rus_air_force_of_the_republic = {
			picture = rus_air_force_of_the_republic
			allowed = { original_tag = SOV }
			removal_cost = -1
			modifier = {
				air_attack_factor = 0.10
				air_defence_factor = 0.10
				air_agility_factor = 0.05
				air_accidents_factor = -0.20
				air_training_xp_gain_factor = 0.15
				experience_gain_air_factor = 0.15
			}
		}
		rus_cw_war_economy = {
			picture = rus_cw_war_economy
			allowed = { original_tag = SOV }
			removal_cost = -1
			modifier = {
				industrial_capacity_factory = 0.10
				production_speed_arms_factory_factor = 0.20
				consumer_goods_factor = -0.05
				stability_factor = -0.05
			}
		}
		rus_cw_victory_doctrine = {
			picture = rus_cw_victory_doctrine
			allowed = { original_tag = SOV }
			removal_cost = -1
			modifier = {
				army_attack_factor = 0.10
				army_org_factor = 0.05
				war_support_factor = 0.05
				max_planning_factor = 0.10
			}
		}
		### Конец армии ###
"""
i = s.rindex("\t}\n}")
s = s[:i] + blk + s[i:]
open(IF, "w", encoding="utf-8").write(s)
L["rus_cw_war_economy"] = "Экономика гражданской войны"
L["rus_cw_war_economy_desc"] = "Заводы переведены на военные заказы, гражданское хозяйство подождёт до победы."
L["rus_cw_victory_doctrine"] = "Доктрина победы"
L["rus_cw_victory_doctrine_desc"] = "Опыт гражданской войны: манёвр, натиск и железная дисциплина."
L["rus_air_force_of_the_republic"] = "Авиация Республики"
L["rus_air_force_of_the_republic_desc"] = "Современные машины, лётные школы и аэродромы по всей стране. Русские лётчики снова среди лучших в мире."

# ---------------- история ----------------
HF = f"{M}/history/countries/SOV - Soviet union.txt"
h = open(HF, encoding="utf-8").read()
h = re.sub(r"\n\trus_war_debts\b", "", h)
h = re.sub(r"\n\trus_officer_discontent\b", "", h)
h = re.sub(r"\nrus_army_setup = yes\n", "\n", h)
h = h.rstrip("\n") + "\nrus_army_setup = yes\n"
open(HF, "w", encoding="utf-8").write(h)

for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_army_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k,v in L.items()), bom=True)
print("army steps", len(STEPS), "loc", len(L))
