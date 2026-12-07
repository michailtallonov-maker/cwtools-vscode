# Выборы в национальных автономиях: Украина, Беларусь, Закавказье, Алаш-Орда, Туркестан.
import sys, re
M = sys.argv[1]
SE = f"{M}/common/scripted_effects/RUS_scripted_effects.txt"
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import autonomies as _A
PARTIES, NAT_DUMA, NAT_GOS = _A.PARTIES, _A.NAT_DUMA, _A.NAT_GOS
# id: (название, мест в Думе, мест в Госсовете, теги, стартовый победитель, лидер победителя, {номер: (партия, вес)})
REG = {r: (v[0], v[1], v[2], v[3], v[4], v[6][v[4]][2], {n: (pp[0], pp[1]) for n, pp in v[6].items()}) for r, v in _A.REG.items()}
L = {}
NPN = {"kadets":"Кадеты","esers":"правые эсеры","agrarians":"Аграрная партия","patriots":"ВПС","nationals":"национальные фракции"}

se = open(SE, encoding="utf-8").read()
# --- национальная часть Думы: 346 мест, затем региональные квоты ---
se = se.replace("multiply_temp_variable = { rus_dem_seats = 450 }", f"multiply_temp_variable = {{ rus_dem_seats = {NAT_DUMA} }}")
se = se.replace("set_temp_variable = { rus_neu_seats = 450 }", f"set_temp_variable = {{ rus_neu_seats = {NAT_DUMA} }}")
if "rus_apply_regional_seats = yes" not in se:
    se = se.replace("""	set_variable = { rus_duma_patriots = rus_neu_seats }
	subtract_from_variable = { rus_duma_patriots = rus_duma_agrarians }
}""", """	set_variable = { rus_duma_patriots = rus_neu_seats }
	subtract_from_variable = { rus_duma_patriots = rus_duma_agrarians }
	# национальная часть (без автономий)
	set_variable = { rus_dn_kadets = rus_duma_kadets }
	set_variable = { rus_dn_esers = rus_duma_esers }
	set_variable = { rus_dn_agrarians = rus_duma_agrarians }
	set_variable = { rus_dn_patriots = rus_duma_patriots }
	rus_apply_regional_seats = yes
}""")
# --- Госсовет: 122 национальных места + 28 от автономий ---
new_gos = "rus_recalc_gossovet = {\n"
for p in ["kadets","esers","agrarians"]:
    new_gos += f"""	set_temp_variable = {{ rus_t = rus_dn_{p} }}
	multiply_temp_variable = {{ rus_t = {NAT_GOS} }}
	divide_temp_variable = {{ rus_t = {NAT_DUMA} }}
	add_to_variable = {{ rus_gn_{p} = rus_t }}
	divide_variable = {{ rus_gn_{p} = 2 }}
	round_variable = rus_gn_{p}
"""
new_gos += f"""	set_variable = {{ rus_gn_patriots = {NAT_GOS} }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_kadets }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_esers }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_agrarians }}
	rus_apply_regional_seats = yes
}}
# Полные выборы Госсовета (закон о выборном Госсовете)
rus_gossovet_full_election = {{
"""
for p in ["kadets","esers","agrarians"]:
    new_gos += f"""	set_variable = {{ rus_gn_{p} = rus_dn_{p} }}
	multiply_variable = {{ rus_gn_{p} = {NAT_GOS} }}
	divide_variable = {{ rus_gn_{p} = {NAT_DUMA} }}
	round_variable = rus_gn_{p}
"""
new_gos += f"""	set_variable = {{ rus_gn_patriots = {NAT_GOS} }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_kadets }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_esers }}
	subtract_from_variable = {{ rus_gn_patriots = rus_gn_agrarians }}
	rus_apply_regional_seats = yes
}}"""
se = re.sub(r"rus_recalc_gossovet = \{.*?\n\}(\n# Полные выборы Госсовета.*?\n\})?", new_gos, se, count=1, flags=re.S)
# --- старт: национальные части и стартовые победители ---
if "rus_regions_init = yes" not in se:
    se = se.replace("\trus_leaders_init = yes\n", "\trus_regions_init = yes\n\trus_leaders_init = yes\n", 1)

# --- генерируемый блок ---
se = re.sub(r"\n############################################################\n# Автономии \(генерируется[^)]*\).*?# Конец автономий\n", "\n", se, flags=re.S)
out = ["\n############################################################\n# Автономии (генерируется tools/regions.py)\n############################################################"]
# init: стартовые итоги 1933 года
init = "rus_regions_init = {\n"
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    init += f"\tset_variable = {{ rus_reg_{r}_winner = {w} }}\n"
# национальные части согласованы со стартовыми итогами (Дума 130/165/60/95, Госсовет 45/45/25/35)
reg_d = {p:0 for p in PARTIES.values()}; reg_g = {p:0 for p in PARTIES.values()}
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    reg_d[PARTIES[w]] += d; reg_g[PARTIES[w]] += g
tot_d = {"kadets":130,"esers":165,"agrarians":60,"patriots":95}; tot_g = {"kadets":45,"esers":45,"agrarians":25,"patriots":35}
for p in tot_d:
    init += f"\tset_variable = {{ rus_dn_{p} = {tot_d[p]-reg_d[p]} }}\n\tset_variable = {{ rus_gn_{p} = {tot_g[p]-reg_g[p]} }}\n"
assert sum(tot_d[p]-reg_d[p] for p in tot_d) == NAT_DUMA and sum(tot_g[p]-reg_g[p] for p in tot_g) == NAT_GOS
init += "\trus_apply_regional_seats = yes\n}\n"
out.append(init)
# применение квот
ap = "rus_apply_regional_seats = {\n"
for p in ["kadets","esers","agrarians","patriots"]:
    ap += f"\tset_variable = {{ rus_duma_{p} = rus_dn_{p} }}\n\tset_variable = {{ rus_gos_{p} = rus_gn_{p} }}\n"
ap += "\tset_variable = { rus_duma_nationals = 0 }\n\tset_variable = { rus_gos_nationals = 0 }\n"
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    for num,p in PARTIES.items():
        ap += f"\tif = {{ limit = {{ check_variable = {{ rus_reg_{r}_winner = {num} }} }} add_to_variable = {{ rus_duma_{p} = {d} }} add_to_variable = {{ rus_gos_{p} = {g} }} }}\n"
ap += "\trus_calc_government = yes\n}\n"
out.append(ap)
# региональные выборы
el = "rus_regional_elections = {\n\tset_variable = { rus_separatist_regions = 0 }\n"
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    el += "\trandom_list = {\n"
    for num,(pname,wt) in ps.items():
        p = PARTIES[num]
        el += f"\t\t{wt} = {{\n"
        if p != "nationals":
            el += f"\t\t\tmodifier = {{ factor = 1.3 has_country_flag = rus_ruling_{p} }}\n"
            el += f"\t\t\tmodifier = {{ factor = 2 has_country_flag = rus_reg_{r}_camp_{num} }}\n"
            el += f"\t\t\tmodifier = {{ factor = 1.3 has_country_flag = rus_federal_law }}\n" if p in ("esers","kadets") else ""
        else:
            el += f"\t\t\tmodifier = {{ factor = 1.8 has_idea = rus_restless_borderlands }}\n"
            el += f"\t\t\tmodifier = {{ factor = 0.4 has_country_flag = rus_federal_law }}\n"
            el += f"\t\t\tmodifier = {{ factor = 0.6 has_idea = rus_federal_state }}\n"
            el += f"\t\t\tmodifier = {{ factor = 0.4 has_country_flag = rus_reg_{r}_concessions }}\n"
            el += f"\t\t\tmodifier = {{ factor = 1.5 has_country_flag = rus_reg_{r}_separatist }}\n"
            el += "".join(f"\t\t\tmodifier = {{ factor = 0.85 check_variable = {{ rus_reg_{r}_loyalty > {k} }} }}\n" for k in range(_A.LOYALTY_MAX))
            el += "\t\t\tmodifier = { factor = 0 has_game_rule = { rule = RUS_autonomies option = LOYAL } }\n"
            el += "\t\t\tmodifier = { factor = 2.5 has_game_rule = { rule = RUS_autonomies option = SEPARATIST } }\n"
        el += f"\t\t\tset_variable = {{ rus_reg_{r}_winner = {num} }}\n\t\t}}\n"
    el += "\t}\n"
    el += "".join(f"\tclr_country_flag = rus_reg_{r}_camp_{num}\n" for num in ps if num != 5) + f"\tclr_country_flag = rus_reg_{r}_concessions\n"
    el += f"\tif = {{\n\t\tlimit = {{ check_variable = {{ rus_reg_{r}_winner = 5 }} }}\n\t\tset_country_flag = rus_reg_{r}_separatist\n\t\tadd_to_variable = {{ rus_separatist_regions = 1 }}\n\t}}\n\telse = {{ clr_country_flag = rus_reg_{r}_separatist }}\n"
    # влияние на общие выборы: сдвиг долей
    el += f"""	if = {{ limit = {{ check_variable = {{ rus_reg_{r}_winner = 1 }} }} add_to_variable = {{ rus_kadet_share = 0.01 }} }}
	if = {{ limit = {{ check_variable = {{ rus_reg_{r}_winner = 2 }} }} add_to_variable = {{ rus_kadet_share = -0.01 }} }}
	if = {{ limit = {{ check_variable = {{ rus_reg_{r}_winner = 3 }} }} add_to_variable = {{ rus_agrarian_share = 0.01 }} }}
	if = {{ limit = {{ check_variable = {{ rus_reg_{r}_winner = 4 }} }} add_to_variable = {{ rus_agrarian_share = -0.01 }} }}
"""
el += """	clamp_variable = { var = rus_kadet_share min = 0.1 max = 0.9 }
	clamp_variable = { var = rus_agrarian_share min = 0.1 max = 0.9 }
	# две и более автономии за сепаратистами — окраины снова неспокойны
	if = {
		limit = { check_variable = { rus_separatist_regions > 1 } NOT = { has_idea = rus_restless_borderlands } }
		add_ideas = rus_restless_borderlands
	}
}
"""
out.append(el)
out.append("# Конец автономий\n")
se = se.rstrip("\n") + "\n" + "\n".join(out)

# --- восстания: сепаратисты у власти в автономии повышают шанс ---
TAGREG = {}
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    for t in tags: TAGREG[t] = r
for t,r in TAGREG.items():
    se = re.sub(rf"(release = {t} {t} = \{{)", r"\1", se)  # no-op guard
    pat = rf"(\t\trandom_list = \{{\n\t\t\t\d+ = \{{ modifier = \{{ factor = 0\.4 SOV = \{{ has_country_flag = rus_federal_law \}} \}} )(release = {t} )"
    se = re.sub(pat, rf"\1modifier = {{ factor = 2 SOV = {{ has_country_flag = rus_reg_{r}_separatist }} }} \2", se)
open(SE, "w", encoding="utf-8").write(se)

# --- закон о выборном Госсовете ---
dp = f"{M}/common/decisions/RUS_decisions.txt"
d = open(dp, encoding="utf-8").read()
d = re.sub(r"\t\t\tset_country_flag = rus_gossovet_elected\n.*?\t\t\trus_calc_government = yes\n",
           "\t\t\tset_country_flag = rus_gossovet_elected\n\t\t\trus_gossovet_full_election = yes\n", d, flags=re.S)
open(dp, "w", encoding="utf-8").write(d)

# --- события ---
ev = """add_namespace = rus_regions

# Скрытое: выборы в автономиях (перед общероссийскими)
country_event = {
	id = rus_regions.1
	hidden = yes
	is_triggered_only = yes
	immediate = {
		rus_regional_elections = yes
		country_event = rus_regions.2
	}
}

# Итоги выборов в автономиях
country_event = {
	id = rus_regions.2
	title = rus_regions.2.t
	desc = rus_regions.2.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_regions.2.a
		country_event = rus_elections.1
	}
}
"""
open(f"{M}/events/RUS_regions.txt","w",encoding="utf-8").write(ev)
ep = f"{M}/events/RUS_elections.txt"
e = open(ep, encoding="utf-8").read()
e = e.replace("\t\tname = rus_elections.0.a\n\t\tcountry_event = rus_elections.1\n", "\t\tname = rus_elections.0.a\n\t\tcountry_event = rus_regions.1\n")
open(ep,"w",encoding="utf-8").write(e)

# --- скриптовая локализация ---
sl = []
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    sl.append(f"defined_text = {{\n\tname = RUS_Reg_{r}_winner")
    for num,(pname,wt) in ps.items():
        sl.append(f"\ttext = {{\n\t\ttrigger = {{ check_variable = {{ rus_reg_{r}_winner = {num} }} }}\n\t\tlocalization_key = RUS_reg_{r}_p{num}\n\t}}")
        L[f"RUS_reg_{r}_p{num}"] = f"{pname} ({'§R'+NPN['nationals']+'§!' if num==5 else 'союзники: '+NPN[PARTIES[num]]})"
    sl.append("}\n")
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    sl.append(f"defined_text = {{\n\tname = RUS_Reg_{r}_campaign")
    for num,(pname,wt) in ps.items():
        if num == 5: continue
        sl.append(f"\ttext = {{\n\t\ttrigger = {{ has_country_flag = rus_reg_{r}_camp_{num} }}\n\t\tlocalization_key = RUS_reg_{r}_camp{num}\n\t}}")
        L[f"RUS_reg_{r}_camp{num}"] = f"кампания за «{pname}»"
    sl.append("\ttext = {\n\t\tlocalization_key = RUS_reg_no_campaign\n\t}\n}\n")
L["RUS_reg_no_campaign"] = "кампании нет"
open(f"{M}/common/scripted_localisation/RUS_regions_scripted_localisation.txt","w",encoding="utf-8").write("\n".join(sl))

# --- решения ---
cat = """rus_autonomies_category = {
	icon = generic_political_actions
	allowed = { original_tag = SOV }
	visible = { rus_parliament_active = yes }
	priority = 98
}
"""
open(f"{M}/common/decisions/categories/RUS_autonomies_category.txt","w",encoding="utf-8").write(cat)
dec = ["rus_autonomies_category = {"]
cdec = ["rus_campaign_category = {"]
for r,(n,d_,g,tags,w,lead,ps) in REG.items():
    anycamp = " ".join(f"has_country_flag = rus_reg_{r}_camp_{num}" for num in ps if num != 5)
    for num,(pname,wt) in ps.items():
        if num == 5: continue
        p = PARTIES[num]
        cdec.append(f"""	rus_reg_{r}_camp_{num}_decision = {{
		icon = generic_political_rally
		cost = 40
		visible = {{
			rus_campaign_season = yes
			NOT = {{ OR = {{ {anycamp} }} }}
		}}
		available = {{ rus_campaign_season = yes }}
		complete_effect = {{
			set_country_flag = rus_reg_{r}_camp_{num}
			custom_effect_tooltip = rus_reg_campaign_tt
		}}
		ai_will_do = {{
			factor = 0
			modifier = {{ add = 1 has_country_flag = rus_ruling_{p} }}
		}}
	}}""")
        L[f"rus_reg_{r}_camp_{num}_decision"] = f"{n}: кампания за «{pname}»"
        L[f"rus_reg_{r}_camp_{num}_decision_desc"] = f"Поддержим партию «{pname}» (союзник: {NPN[p]}) на ближайших выборах в автономии. В каждой автономии можно провести одну кампанию за выборы."
    dec.append(f"""	rus_reg_{r}_concessions_decision = {{
		icon = generic_civil_support
		cost = 50
		visible = {{ NOT = {{ has_country_flag = rus_reg_{r}_concessions }} }}
		complete_effect = {{
			set_country_flag = rus_reg_{r}_concessions
			add_stability = -0.01
			custom_effect_tooltip = rus_reg_concessions_tt
		}}
		ai_will_do = {{ factor = 1 }}
	}}""")
    core = _A.core_or(r)
    dec.append(f"""	rus_reg_{r}_invest_industry = {{
		icon = generic_construction
		cost = 75
		days_re_enable = 180
		available = {{ any_owned_state = {{ {core} }} }}
		complete_effect = {{
			random_owned_controlled_state = {{
				limit = {{ {core} free_building_slots = {{ building = industrial_complex size > 0 include_locked = yes }} }}
				add_building_construction = {{ type = industrial_complex level = 1 instant_build = yes }}
			}}
			add_to_variable = {{ rus_reg_{r}_loyalty = 1 }}
			clamp_variable = {{ var = rus_reg_{r}_loyalty max = {_A.LOYALTY_MAX} }}
			add_to_variable = {{ rus_reg_{r}_dev = 1 }}
			clamp_variable = {{ var = rus_reg_{r}_dev max = 5 }}
			custom_effect_tooltip = rus_reg_dev_tt
			set_temp_variable = {{ rus_inv = 0.02 }}
			rus_investment_start = yes
		}}
		ai_will_do = {{ factor = 1 modifier = {{ factor = 0 has_war = yes }} }}
	}}
	rus_reg_{r}_invest_infra = {{
		icon = generic_construction
		cost = 40
		days_re_enable = 120
		available = {{ any_owned_state = {{ {core} }} }}
		complete_effect = {{
			random_owned_controlled_state = {{
				limit = {{ {core} infrastructure < 5 }}
				add_building_construction = {{ type = infrastructure level = 1 instant_build = yes }}
			}}
			random_owned_controlled_state = {{
				limit = {{ {core} infrastructure < 5 }}
				add_building_construction = {{ type = infrastructure level = 1 instant_build = yes }}
			}}
			add_to_variable = {{ rus_reg_{r}_loyalty = 1 }}
			clamp_variable = {{ var = rus_reg_{r}_loyalty max = {_A.LOYALTY_MAX} }}
			add_to_variable = {{ rus_reg_{r}_dev = 1 }}
			clamp_variable = {{ var = rus_reg_{r}_dev max = 5 }}
			custom_effect_tooltip = rus_reg_dev_tt
			set_temp_variable = {{ rus_inv = 0.01 }}
			rus_investment_start = yes
		}}
		ai_will_do = {{ factor = 1 modifier = {{ factor = 0 has_war = yes }} }}
	}}""")
    L[f"rus_reg_{r}_invest_industry"] = f"Промышленные инвестиции: {n}"
    L[f"rus_reg_{r}_invest_industry_desc"] = "Федеральные деньги на новый завод в автономии. Лояльность автономии растёт, сепаратисты слабеют, но полгода инвестиции съедают §Y2%§! потребительских товаров."
    L[f"rus_reg_{r}_invest_infra"] = f"Дороги и связь: {n}"
    L[f"rus_reg_{r}_invest_infra_desc"] = "Строим дороги, телеграф и мосты в автономии. Лояльность растёт, но полгода стройки съедают §Y1%§! потребительских товаров."
    L[f"rus_reg_{r}_concessions_decision"] = f"Уступки автономии: {n}"
    L[f"rus_reg_{r}_concessions_decision_desc"] = "Языковые и бюджетные уступки ослабят сепаратистов на ближайших выборах."
dec.append("}\n")
open(f"{M}/common/decisions/RUS_autonomies_decisions.txt","w",encoding="utf-8").write("\n".join(dec))
cdec.append("}\n")
open(f"{M}/common/decisions/RUS_autonomy_campaign_decisions.txt","w",encoding="utf-8").write("\n".join(cdec))
L["rus_reg_dev_tt"] = "§YУровень развития§! автономии §G+1§! (не выше 5): навсегда усиливает местные эффекты — скорость строительства, слоты застройки, ресурсы."
L["rus_reg_campaign_tt"] = "На ближайших выборах в автономии шансы этой партии §Gудвоятся§!."
L["rus_reg_concessions_tt"] = "На ближайших выборах в автономии шансы сепаратистов §Gснизятся на 60%§!."

lines = []
for r,(n,d,g,tags,w,lead,ps) in REG.items():
    lines.append(f" §Y{n}§! ({d} мест в Думе, {g} в Госсовете): [RUS_Reg_{r}_winner]\\n    сепаратисты: §R[?global.rus_reg_{r}_p5|0]%§! ([RUS_RegS_{r}_sep]), лояльность: [?rus_reg_{r}_loyalty|0]/{_A.LOYALTY_MAX}")
clines = [f" {REG[r][0]}: [RUS_Reg_{r}_campaign]" for r in REG]
L["rus_autonomies_category"] = "Национальные автономии"
L["rus_autonomies_category_desc"] = ("Автономии избирают свои парламенты одновременно с общероссийскими выборами. Партия-победитель в автономии получает её квоту мест в §YДуме§! и §YГосударственном Совете§!: эти места достаются её общероссийскому союзнику. Если побеждают сепаратисты, места уходят §Rнациональным фракциям§! в оппозиции, а риск восстаний растёт.\\n\\n"
  + "\\n".join(lines) + "\\n\\nЛояльность автономии растёт от инвестиций и уступок и ослабляет сепаратистов (каждый уровень −15%).\\n\\n§RНациональные фракции§!: Дума [?rus_duma_nationals|0], Госсовет [?rus_gos_nationals|0]\\n\\n§YПредвыборная кампания§! ([RUS_CampaignSeason]):\\n" + "\\n".join(clines))
L["rus_regions.2.t"] = "Выборы в автономиях"
L["rus_regions.2.d"] = ("Национальные автономии избрали свои парламенты. Их депутаты займут региональные квоты в Думе и Государственном Совете.\\n\\n"
  + "\\n".join(lines) + "\\n\\nВ Киеве, Минске, Тифлисе, Эривани, Баку, Семипалатинске и Коканде победители поздравили сторонников с итогами голосования.")
L["rus_regions.2.a"] = "Теперь — общероссийские итоги."
for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_regions_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')
print("ok")
