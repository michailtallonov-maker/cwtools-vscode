# Мир вокруг РДФР: стартовый альянс (шаблон фракции), Монголия и Тува, гарантии защиты, польский договор,
# интервенции, «Факел свободы», внешняя политика, сведения об автономиях на штатах, ежемесячный пульс.
import sys, os, re, shutil
M = sys.argv[1]
VAN = sys.argv[2] if len(sys.argv) > 2 else None   # папка ванильных файлов (для colors.txt)
L = {}
def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

DEMNEU = "OR = { has_government = democratic has_government = neutrality }"
RADICAL = "OR = { has_government = fascism has_government = communism }"
RUS_OK = f"""original_tag = SOV
		{DEMNEU}
		NOT = {{ has_country_flag = rus_second_civil_war }}
		NOT = {{ has_country_flag = rus_denikin_regime }}"""

# ---------------- шаблоны фракций ----------------
w("common/factions/templates/RUS_factions.txt", """# Фракции РДФР (в 1.17+ фракции создаются из шаблонов; create_faction устарел)
faction_template_rus_free_peoples = {
	name = RUS_faction_free_peoples
	manifest = faction_manifest_defense_of_democracy
	icon = GFX_faction_logo_generic_democratic
	goals = {
		faction_goal_a_large_faction
		faction_goal_defeat_of_fascism
	}
	default_rules = {
		joining_rule_non_fascist
		joining_rule_non_communist
		change_leader_rule_never
		dismissal_rule_ideology_fascist
		dismissal_rule_ideology_communist
		faction_peace_rule_liberation_focus
		government_in_exile_allowed
		war_declaration_rule_faction_leader_only
	}
}

faction_template_rus_csto = {
	name = RUS_faction_csto
	manifest = faction_manifest_protector_of_peace
	icon = GFX_faction_logo_generic_democratic
	goals = {
		faction_goal_guardians_of_peace
		faction_goal_defeat_of_fascism
		faction_goal_defeat_of_communism
	}
	default_rules = {
		joining_rule_non_fascist
		joining_rule_non_communist
		joining_rule_has_no_offensive_war
		change_leader_rule_never
		dismissal_rule_ideology_fascist
		dismissal_rule_ideology_communist
		faction_peace_rule_liberation_focus
		government_in_exile_allowed
		war_declaration_rule_faction_leader_only
	}
}

faction_template_rus_free_world = {
	name = RUS_faction_free_world
	manifest = faction_manifest_defense_of_democracy
	icon = GFX_faction_logo_generic_democratic
	goals = {
		faction_goal_a_large_faction
		faction_goal_defeat_of_fascism
		faction_goal_defeat_of_communism
	}
	default_rules = {
		joining_rule_non_fascist
		joining_rule_non_communist
		change_leader_rule_never
		dismissal_rule_ideology_fascist
		dismissal_rule_ideology_communist
		faction_peace_rule_ideology_focus
		government_in_exile_allowed
		war_declaration_rule_faction_leader_only
	}
}
""")
L["RUS_faction_free_world"] = "Свободный мир"

# ---------------- Монголия и Тува ----------------
CH = [
 # id, имя, страна, идеология, подидеология
 ("MON_RUS_peljidiin_genden", "Пэлжидийн Гэндэн", "democratic", "socialism"),
 ("MON_RUS_tseren_ochiryn_dambadorj", "Цэрэн-Очирын Дамбадорж", "neutrality", "moderatism"),
 ("TAN_RUS_donggak_kuular", "Донгак Куулар", "democratic", "socialism"),
 ("TAN_RUS_buyan_badyrgy", "Буян-Бадыргы", "neutrality", "moderatism"),
]
chars = "characters = {\n"
for cid, name, ide, sub in CH:
    chars += f"""	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = "gfx/leaders/RUS/{cid}.dds"
				small = "gfx/leaders/RUS/small/{cid}.dds"
			}}
		}}
		country_leader = {{
			ideology = {sub}
			expire = "1965.1.1.1"
			id = -1
		}}
	}}
"""
    L[cid] = name
chars += "}\n"
w("common/characters/RUS_allies_characters.txt", chars)
PN = {
 "MON": {"democratic": ("Монгольская народная партия", "МНП"), "neutrality": ("Партия буддийского духовенства", "Ламы"), "communism": ("Монгольская народно-революционная партия", "МНРП")},
 "TAN": {"democratic": ("Тувинская народная партия", "ТНП"), "neutrality": ("Ламы и нойоны", "Нойоны"), "communism": ("Тувинская народно-революционная партия", "ТНРП")},
}
# Россия получает больше гражданских фабрик (часть съедают проблемы через потребительские товары)
CIV = {219:2, 195:2, 202:1, 221:1, 192:1, 206:1, 252:1, 653:1, 229:1, 231:1, 405:1, 586:1, 218:1, 249:1, 251:1, 227:1, 570:1}
setup = "rus_world_setup = {\n\tif = {\n\t\tlimit = { NOT = { has_global_flag = rus_world_setup_done } }\n\t\tset_global_flag = rus_world_setup_done\n"
setup += "\t\tSOV = { rus_army_setup = yes }\n"
setup += "\t\t# Новые гражданские фабрики в крупных центрах\n"
for st, n in CIV.items():
    setup += f"\t\t{st} = {{\n\t\t\tif = {{\n\t\t\t\tlimit = {{ is_owned_by = SOV }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}\n\t\t\t}}\n\t\t}}\n"
setup += "\t\tSOV = { country_event = { id = rus_world.100 days = 2 } }\n\t}\n}\n"
# ---------------- автономии: сведения на штатах ----------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autonomies as _A
# id: (название, теги ядер, парламент, {номер: (партия, базовый вес, лидер)}, модификаторы штата)
REG = {r: (v[0], v[3], v[5], v[6], v[7]) for r, v in _A.REG.items()}
MODNAMES = {"local_building_slots": "§G+{v}§! слот застройки", "state_production_speed_buildings_factor": "скорость строительства {v:+.0%}",
            "state_resources_factor": "ресурсы {v:+.0%}", "local_manpower": "призывники §R{v:+.0%}§!"}
PARTIES = {1:"kadets", 2:"esers", 3:"agrarians", 4:"patriots", 5:"nationals"}
dm = ""
# уровни развития автономии (решения «Промышленные инвестиции» и «Дороги и связь»)
DEV_MAX = 5
DEV = {1: {"state_production_speed_buildings_factor": 0.04},
       2: {"state_production_speed_buildings_factor": 0.08, "local_building_slots": 1},
       3: {"state_production_speed_buildings_factor": 0.12, "local_building_slots": 1, "state_resources_factor": 0.05},
       4: {"state_production_speed_buildings_factor": 0.16, "local_building_slots": 2, "state_resources_factor": 0.05},
       5: {"state_production_speed_buildings_factor": 0.20, "local_building_slots": 2, "state_resources_factor": 0.10, "local_manpower": 0.05}}
DEVN = {"state_production_speed_buildings_factor": "скорость строительства §G{v:+.0%}§!", "local_building_slots": "§G+{v}§! слот(а) застройки",
        "state_resources_factor": "ресурсы §G{v:+.0%}§!", "local_manpower": "призывники §G{v:+.0%}§!"}
info = "rus_autonomy_info_update = {\n"
sl = []
for r,(name, tags, sejm, ps, mods) in REG.items():
    for lvl in range(DEV_MAX + 1):
        mm = dict(mods)
        for a, b in DEV.get(lvl, {}).items():
            mm[a] = round(mm.get(a, 0) + b, 3)
        dm += f"rus_autonomy_{r}_{lvl} = {{\n\ticon = GFX_idea_rus_federal_state\n\tenable = {{ always = yes }}\n" + "".join(f"\t{a} = {b}\n" for a, b in mm.items() if b) + "}\n\n"
    dm += f"""rus_separatism_{r} = {{
	icon = GFX_idea_rus_restless_borderlands
	enable = {{ always = yes }}
	local_manpower = -0.15
	state_resources_factor = -0.10
	state_production_speed_buildings_factor = -0.10
}}

"""
    # эффективные веса = те же модификаторы, что и в rus_regional_elections
    info += f"\t# --- {name} ---\n\tset_temp_variable = {{ rus_wsum = 0 }}\n"
    for num,(pn,base,lead) in ps.items():
        p = PARTIES[num]; v = f"rus_w{num}"
        info += f"\tset_temp_variable = {{ {v} = {base} }}\n"
        if p != "nationals":
            info += f"\tif = {{ limit = {{ has_country_flag = rus_ruling_{p} }} multiply_temp_variable = {{ {v} = 1.3 }} }}\n"
            info += f"\tif = {{ limit = {{ has_country_flag = rus_reg_{r}_camp_{num} }} multiply_temp_variable = {{ {v} = 2 }} }}\n"
            if p in ("kadets","esers"):
                info += f"\tif = {{ limit = {{ has_country_flag = rus_federal_law }} multiply_temp_variable = {{ {v} = 1.3 }} }}\n"
        else:
            for cond, k in (("has_idea = rus_restless_borderlands",1.8),("has_country_flag = rus_federal_law",0.4),("has_idea = rus_federal_state",0.6),
                            (f"has_country_flag = rus_reg_{r}_concessions",0.4),(f"has_country_flag = rus_reg_{r}_separatist",1.5),
                            *[(f"check_variable = {{ rus_reg_{r}_loyalty > {k} }}",0.85) for k in range(_A.LOYALTY_MAX)],
                            ("has_game_rule = { rule = RUS_autonomies option = LOYAL }",0),("has_game_rule = { rule = RUS_autonomies option = SEPARATIST }",2.5)):
                info += f"\tif = {{ limit = {{ {cond} }} multiply_temp_variable = {{ {v} = {k} }} }}\n"
        info += f"\tadd_to_temp_variable = {{ rus_wsum = {v} }}\n"
    info += "\tif = { limit = { check_variable = { rus_wsum < 1 } } set_temp_variable = { rus_wsum = 1 } }\n"
    for num in ps:
        info += f"\tset_variable = {{ global.rus_reg_{r}_p{num} = rus_w{num} }}\n\tmultiply_variable = {{ global.rus_reg_{r}_p{num} = 100 }}\n\tdivide_variable = {{ global.rus_reg_{r}_p{num} = rus_wsum }}\n\tround_variable = global.rus_reg_{r}_p{num}\n"
    info += f"\tset_variable = {{ global.rus_reg_{r}_winner = rus_reg_{r}_winner }}\n\tset_variable = {{ global.rus_reg_{r}_loyalty = rus_reg_{r}_loyalty }}\n"
    core = "OR = { " + " ".join(f"is_core_of = {t}" for t in tags) + " }"
    info += f"\tset_variable = {{ global.rus_reg_{r}_dev = rus_reg_{r}_dev }}\n"
    for lvl in range(DEV_MAX + 1):
        info += f"""	every_state = {{
		limit = {{ has_dynamic_modifier = {{ modifier = rus_autonomy_{r}_{lvl} }} }}
		if = {{
			limit = {{ OR = {{ NOT = {{ is_owned_by = SOV }} SOV = {{ NOT = {{ check_variable = {{ rus_reg_{r}_dev = {lvl} }} }} }} }} }}
			remove_dynamic_modifier = {{ modifier = rus_autonomy_{r}_{lvl} }}
		}}
	}}
	if = {{
		limit = {{ check_variable = {{ rus_reg_{r}_dev = {lvl} }} }}
		every_state = {{
			limit = {{ {core} is_owned_by = SOV }}
			add_dynamic_modifier = {{ modifier = rus_autonomy_{r}_{lvl} }}
		}}
	}}
"""
    info += f"""	if = {{
		limit = {{ check_variable = {{ global.rus_reg_{r}_p5 > 29 }} }}
		every_state = {{
			limit = {{ {core} is_owned_by = SOV NOT = {{ has_dynamic_modifier = {{ modifier = rus_separatism_{r} }} }} }}
			add_dynamic_modifier = {{ modifier = rus_separatism_{r} }}
		}}
	}}
	every_state = {{
		limit = {{
			has_dynamic_modifier = {{ modifier = rus_separatism_{r} }}
			OR = {{
				NOT = {{ is_owned_by = SOV }}
				check_variable = {{ global.rus_reg_{r}_p5 < 30 }}
			}}
		}}
		remove_dynamic_modifier = {{ modifier = rus_separatism_{r} }}
	}}
"""
    # скриптовая локализация (глобальные переменные — работает в любом окне)
    for kind in ("winner","leader"):
        sl.append(f"defined_text = {{\n\tname = RUS_RegS_{r}_{kind}")
        for num,(pn,base,lead) in ps.items():
            sl.append(f"\ttext = {{\n\t\ttrigger = {{ check_variable = {{ global.rus_reg_{r}_winner = {num} }} }}\n\t\tlocalization_key = RUS_regs_{r}_{kind}{num}\n\t}}")
            L[f"RUS_regs_{r}_winner{num}"] = ("§R" if num == 5 else "§Y") + pn + "§!"
            L[f"RUS_regs_{r}_leader{num}"] = lead
        sl.append("}\n")
    for num in ps:
        sl.append(f"defined_text = {{\n\tname = RUS_RegS_{r}_bar{num}")
        for k in range(10, 0, -1):
            sl.append(f"\ttext = {{\n\t\ttrigger = {{ check_variable = {{ global.rus_reg_{r}_p{num} > {k*10-6} }} }}\n\t\tlocalization_key = RUS_bar_{'r' if num==5 else 'g'}{k}\n\t}}")
        sl.append(f"\ttext = {{\n\t\tlocalization_key = RUS_bar_{'r' if num==5 else 'g'}0\n\t}}\n}}\n")
    sl.append(f"defined_text = {{\n\tname = RUS_RegS_{r}_sep")
    for lim, key in ((44,"crit"),(29,"high"),(14,"mid")):
        sl.append(f"\ttext = {{\n\t\ttrigger = {{ check_variable = {{ global.rus_reg_{r}_p5 > {lim} }} }}\n\t\tlocalization_key = RUS_sep_{key}\n\t}}")
    sl.append("\ttext = {\n\t\tlocalization_key = RUS_sep_low\n\t}\n}\n")
    bars = "\\n".join(f" [RUS_RegS_{r}_bar{num}] {pn}: [?global.rus_reg_{r}_p{num}|0]%" for num,(pn,base,lead) in ps.items())
    _d = (f"§Y{name}§! — национальная автономия в составе РДФР.\\nПарламент: §H{sejm}§!\\nПравящая партия: [RUS_RegS_{r}_winner]\\n"
        f"Глава автономии: §H[RUS_RegS_{r}_leader]§!\\n\\n§YПопулярность партий§!:\\n{bars}\\n\\nАктивность сепаратистов: [RUS_RegS_{r}_sep] (§R[?global.rus_reg_{r}_p5|0]%§!)\\nЛояльность к федерации: [?global.rus_reg_{r}_loyalty|0]/{_A.LOYALTY_MAX}\\nУровень развития: §G[?global.rus_reg_{r}_dev|0]§!/{DEV_MAX} (растёт от решений «Промышленные инвестиции» и «Дороги и связь»)\\n\\nМестные эффекты: {"; ".join(MODNAMES[k].format(v=v) for k, v in mods.items())}")
    for lvl in range(DEV_MAX + 1):
        L[f"rus_autonomy_{r}_{lvl}"] = name if lvl == 0 else f"{name} (развитие {lvl}/{DEV_MAX})"
        L[f"rus_autonomy_{r}_{lvl}_desc"] = _d + ("" if lvl == 0 else "\\nРазвитие: " + ", ".join(DEVN[a].format(v=b) for a, b in DEV[lvl].items()))
    L[f"rus_separatism_{r}"] = f"Сепаратистское движение ({name})"
    L[f"rus_separatism_{r}_desc"] = f"Сепаратисты в автономии набрали силу ([?global.rus_reg_{r}_p5|0]%). Призывники уклоняются от службы, на рудниках и заводах саботаж."
info += "}\n"
for k in range(11):
    L[f"RUS_bar_g{k}"] = ("§G" + "|"*k + "§!" if k else "") + "§g" + "|"*(10-k) + "§!"
    L[f"RUS_bar_r{k}"] = ("§R" + "|"*k + "§!" if k else "") + "§g" + "|"*(10-k) + "§!"
L.update({"RUS_sep_low":"§Gнизкая§!","RUS_sep_mid":"§Yумеренная§!","RUS_sep_high":"§Rвысокая§!","RUS_sep_crit":"§Rкритическая§!"})
dm += """rus_autonomy_investments = {
	icon = GFX_idea_rus_corruption
	enable = { always = yes }
	consumer_goods_factor = rus_invest_cg
}
"""
L["rus_autonomy_investments"] = "Инвестиции в автономии"
L["rus_autonomy_investments_desc"] = "Федеральные стройки в национальных автономиях отвлекают часть гражданской промышленности."
w("common/dynamic_modifiers/RUS_dynamic_modifiers.txt", dm)
w("common/scripted_localisation/RUS_world_scripted_localisation.txt", "\n".join(sl))

# ---------------- соседи ----------------
# тег: штаты РДФР у границы (для «интервенции» соседа во время гражданской войны)
NB = {"JAP":[408,409,560,561], "MAN":[563,561], "POL":[206,204,194,201], "ROM":[834,192], "FIN":[216,213], "EST":[209],
      "LAT":[210], "TUR":[230,231], "PER":[229,584], "AFG":[742], "SIK":[586,588], "MON":[563,564]}
nb_or = "OR = { " + " ".join(f"tag = {t}" for t in NB) + " }"

# ---------------- инвестиции ----------------
invest = """# Инвестиции в автономии: временная нагрузка на потребительские товары (temp rus_inv), снимается через 180 дней
rus_investment_start = {
	add_to_variable = { rus_invest_cg = rus_inv }
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = rus_autonomy_investments } } }
		add_dynamic_modifier = { modifier = rus_autonomy_investments }
	}
	force_update_dynamic_modifier = yes
	if = {
		limit = { check_variable = { rus_inv > 0.015 } }
		country_event = { id = rus_world.110 days = 180 }
	}
	else = {
		country_event = { id = rus_world.111 days = 180 }
	}
	rus_autonomy_info_update = yes
}
"""

# ---------------- пульс ----------------
pulse = f"""# Ежемесячный пульс РДФР (событие rus_world.100)
rus_world_pulse = {{
	rus_autonomy_info_update = yes
	rus_vote_focus_update = yes

	if = {{
		limit = {{ rus_parliament_active = yes }}
		# Кризис коалиции: эсеры при Керенском не могут довести реформы до конца, Кадеты набирают вес
		if = {{
			limit = {{
				NOT = {{ has_country_flag = rus_first_election_done }}
				has_country_flag = rus_ruling_esers
				has_idea = rus_unfinished_land_reform
			}}
			add_to_variable = {{ rus_kadet_share = 0.007 }}
		}}
		# Чем дольше нет реформ, тем сильнее правые (ВПС) и радикалы обоих флангов
		set_temp_variable = {{ rus_unsolved = 0 }}
		if = {{ limit = {{ has_idea = rus_unfinished_land_reform }} add_to_temp_variable = {{ rus_unsolved = 1 }} }}
		if = {{ limit = {{ has_idea = rus_corruption }} add_to_temp_variable = {{ rus_unsolved = 1 }} }}
		if = {{ limit = {{ has_idea = rus_ministerial_leapfrog }} add_to_temp_variable = {{ rus_unsolved = 1 }} }}
		if = {{ limit = {{ has_idea = rus_fragile_republic }} add_to_temp_variable = {{ rus_unsolved = 1 }} }}
		if = {{
			limit = {{ check_variable = {{ rus_unsolved > 1 }} date > 1936.6.1 }}
			add_to_variable = {{ rus_agrarian_share = -0.003 }}
			add_popularity = {{ ideology = neutrality popularity = 0.001 }}
			add_popularity = {{ ideology = fascism popularity = 0.0015 }}
			add_popularity = {{ ideology = communism popularity = 0.0015 }}
		}}
		if = {{
			limit = {{ check_variable = {{ rus_unsolved > 2 }} date > 1937.1.1 }}
			add_popularity = {{ ideology = fascism popularity = 0.001 }}
			add_popularity = {{ ideology = communism popularity = 0.001 }}
		}}
		clamp_variable = {{ var = rus_kadet_share min = 0.1 max = 0.9 }}
		clamp_variable = {{ var = rus_agrarian_share min = 0.1 max = 0.9 }}
		# Имя нейтральной «партии» в окне идеологий — сильнейшая из двух (если правит не нейтральная партия)
		if = {{
			limit = {{ NOT = {{ has_country_flag = rus_ruling_agrarians }} NOT = {{ has_country_flag = rus_ruling_patriots }} }}
			if = {{
				limit = {{ check_variable = {{ rus_agrarian_share > 0.5 }} }}
				set_party_name = {{ ideology = neutrality long_name = RUS_party_agrarians_long name = RUS_party_agrarians }}
			}}
			else = {{
				set_party_name = {{ ideology = neutrality long_name = RUS_party_patriots_long name = RUS_party_patriots }}
			}}
		}}
	}}

	# Интервенция радикальных соседей во вторую гражданскую войну
	if = {{
		limit = {{ has_country_flag = rus_second_civil_war has_war = yes NOT = {{ has_country_flag = rus_interventions_sent }} }}
		set_country_flag = rus_interventions_sent
		every_country = {{
			limit = {{
				{nb_or}
				exists = yes
				OR = {{ {RADICAL} tag = JAP }}
				is_subject = no
				NOT = {{ has_war_with = SOV }}
				NOT = {{ is_in_faction_with = SOV }}
				NOT = {{ has_game_rule = {{ rule = RUS_civil_war_interventions option = OFF }} }}
			}}
			country_event = {{ id = rus_world.20 days = 5 random_days = 25 }}
		}}
	}}

	# Россия воюет с Германией вместе с Польшей — договор о территориальном обмене вступает в силу
	if = {{
		limit = {{
			has_global_flag = rus_polish_exchange_treaty
			NOT = {{ has_global_flag = rus_helped_poland }}
			has_war_with = GER
			POL = {{ has_war_with = GER }}
		}}
		set_global_flag = rus_helped_poland
	}}

	# Факел свободы
	if = {{
		limit = {{
			NOT = {{ has_country_flag = rus_torch_of_liberty }}
			has_government = democratic
			NOT = {{ has_country_flag = rus_second_civil_war }}
			NOT = {{ has_country_flag = rus_denikin_regime }}
			country_exists = USA
			USA = {{ NOT = {{ has_government = democratic }} }}
			OR = {{
				USA = {{ {RADICAL} }}
				AND = {{ country_exists = ENG ENG = {{ NOT = {{ has_government = democratic }} }} }}
				AND = {{ country_exists = FRA FRA = {{ NOT = {{ has_government = democratic }} }} }}
			}}
		}}
		country_event = rus_world.30
	}}
}}

{info}
"""
w("common/scripted_effects/RUS_world_effects.txt", setup + "\n" + invest + "\n" + pulse)

# ---------------- идеи ----------------
w("common/ideas/RUS_world_ideas.txt", """ideas = {
	country = {
		rus_torch_of_liberty = {
			picture = rus_february_legacy
			allowed = { original_tag = SOV }
			removal_cost = -1
			modifier = {
				political_power_factor = 0.15
				stability_factor = 0.05
				war_support_factor = 0.10
				justify_war_goal_time = -0.25
				send_volunteer_size = 2
			}
		}
	}
}
""")
L["rus_torch_of_liberty"] = "Факел свободы"
L["rus_torch_of_liberty_desc"] = "Великие западные демократии пали или отреклись от свободы. Теперь Россия несёт факел свободы для всего мира."

# ---------------- решения ----------------
cats = f"""rus_protection_category = {{
	icon = generic_foreign_policy
	allowed = {{ original_tag = SOV }}
	visible = {{
		{RUS_OK}
	}}
	priority = 90
}}

rus_foreign_policy_category = {{
	icon = generic_foreign_policy
	allowed = {{ original_tag = SOV }}
	visible = {{
		{RUS_OK}
		OR = {{ has_country_flag = rus_csto has_country_flag = rus_joined_allies has_country_flag = rus_torch_of_liberty }}
	}}
	priority = 89
}}
"""
w("common/decisions/categories/RUS_world_categories.txt", cats)
L["rus_protection_category"] = "Восточноевропейская безопасность"
L["rus_protection_category_desc"] = ("Россия может предложить защиту от германской агрессии соседям, где правят демократы или нейтралы. Решать им: Варшава, Прага и Бухарест помнят старые обиды.\\n\\n"
  "Если в соседней стране к власти пришли коммунисты или фашисты, а за ней не стоят Германия, Италия или Япония, Россия может вмешаться, чтобы вернуть ей демократию.")
L["rus_foreign_policy_category"] = "Внешняя политика РДФР"
L["rus_foreign_policy_category_desc"] = "Россия поддерживает правительства по всему миру, которые противостоят фашизму и коммунизму: демократические и нейтральные. Европа, Азия, Ближний Восток, Африка и Америка."

PROT = ["POL","EST","LAT","LIT","ROM","YUG","CZE"]
dec = ["rus_protection_category = {"]
dec.append(f"""	rus_offer_protection = {{
		icon = generic_army_support
		cost = 50
		targets = {{ {' '.join(PROT)} }}
		target_trigger = {{
			FROM = {{
				exists = yes
				{DEMNEU}
				is_subject = no
				NOT = {{ has_country_flag = rus_protection_offered }}
				NOT = {{ has_country_flag = rus_under_rus_protection }}
				NOT = {{ has_war_with = ROOT }}
			}}
		}}
		visible = {{ {DEMNEU} }}
		available = {{ date > 1938.1.1 }}
		complete_effect = {{
			FROM = {{
				set_country_flag = rus_protection_offered
				country_event = rus_world.1
			}}
		}}
		ai_will_do = {{ factor = 1 }}
	}}

	rus_polish_treaty = {{
		icon = generic_political_discourse
		cost = 75
		visible = {{
			POL = {{ has_country_flag = rus_under_rus_protection {DEMNEU} }}
			NOT = {{ has_global_flag = rus_polish_exchange_treaty }}
			NOT = {{ has_country_flag = rus_polish_treaty_refused }}
		}}
		complete_effect = {{
			POL = {{ country_event = rus_world.5 }}
		}}
		ai_will_do = {{ factor = 1 }}
	}}

	rus_polish_exchange_execute = {{
		icon = generic_form_nation
		cost = 0
		fire_only_once = yes
		visible = {{ has_global_flag = rus_polish_exchange_treaty }}
		available = {{
			has_global_flag = rus_helped_poland
			country_exists = POL
			OR = {{
				NOT = {{ country_exists = GER }}
				GER = {{ has_capitulated = yes }}
			}}
		}}
		complete_effect = {{
			rus_polish_exchange = yes
		}}
		ai_will_do = {{ factor = 100 }}
	}}

	rus_intervention = {{
		icon = generic_prepare_civil_war
		cost = 100
		targets = {{ {' '.join(t for t in NB if t not in ('JAP',))} LIT }}
		target_trigger = {{
			FROM = {{
				exists = yes
				{RADICAL}
				is_major = no
				is_subject = no
				NOT = {{ is_in_faction_with = GER }}
				NOT = {{ is_in_faction_with = ITA }}
				NOT = {{ is_in_faction_with = JAP }}
				NOT = {{ any_allied_country = {{ is_major = yes NOT = {{ tag = ROOT }} }} }}
				NOT = {{ has_war_with = ROOT }}
			}}
		}}
		visible = {{ {DEMNEU} }}
		available = {{
			has_completed_focus = RUS_army_of_the_republic
			has_war_support > 0.3
			NOT = {{ any_enemy_country = {{ is_major = yes }} }}
		}}
		days_remove = 30
		modifier = {{
			war_support_factor = 0.05
			mobilization_speed = 0.10
		}}
		complete_effect = {{
			custom_effect_tooltip = rus_intervention_prep_tt
			add_war_support = 0.03
			FROM = {{ set_country_flag = {{ flag = rus_intervention_target days = 40 }} }}
		}}
		remove_effect = {{
			if = {{
				limit = {{
					FROM = {{
						exists = yes
						{RADICAL}
						NOT = {{ is_in_faction_with = GER }}
						NOT = {{ is_in_faction_with = ITA }}
						NOT = {{ is_in_faction_with = JAP }}
						NOT = {{ has_war_with = ROOT }}
					}}
				}}
				declare_war_on = {{ target = FROM type = topple_government }}
			}}
		}}
		ai_will_do = {{
			factor = 1
			modifier = {{ factor = 0 has_war = yes }}
		}}
	}}
}}
""")
REGIONS = {"europe":("Европа","is_on_continent = europe"), "asia":("Азия","OR = { is_on_continent = asia is_on_continent = australia }"),
           "middle_east":("Ближний Восток","is_on_continent = middle_east"), "africa":("Африка","is_on_continent = africa"),
           "americas":("Америка","OR = { is_on_continent = north_america is_on_continent = south_america }")}
FP_T = f"""FROM = {{
				exists = yes
				NOT = {{ tag = ROOT }}
				{DEMNEU}
				NOT = {{ has_war_with = ROOT }}
				NOT = {{ is_in_faction_with = GER }}
				NOT = {{ is_in_faction_with = ITA }}
				NOT = {{ is_in_faction_with = JAP }}
				__CONT__
			}}"""
dec.append("rus_foreign_policy_category = {")
for rid,(rn,cont) in REGIONS.items():
    tt = FP_T.replace("__CONT__", f"capital_scope = {{ {cont} }}")
    dec.append(f"""	rus_fp_econ_{rid} = {{
		icon = generic_industry
		cost = 50
		days_re_enable = 120
		target_trigger = {{
			{tt}
		}}
		complete_effect = {{
			FROM = {{
				random_owned_controlled_state = {{
					limit = {{ free_building_slots = {{ building = industrial_complex size > 0 include_locked = yes }} }}
					add_building_construction = {{ type = industrial_complex level = 1 instant_build = yes }}
				}}
				add_stability = 0.03
				add_opinion_modifier = {{ target = ROOT modifier = rus_csto_partner }}
			}}
		}}
		ai_will_do = {{ factor = 1 }}
	}}

	rus_fp_arms_{rid} = {{
		icon = generic_military
		cost = 25
		days_re_enable = 90
		target_trigger = {{
			{tt}
		}}
		complete_effect = {{
			send_equipment = {{ equipment = infantry_equipment amount = 1000 target = FROM }}
			FROM = {{ army_experience = 10 }}
		}}
		ai_will_do = {{ factor = 1 modifier = {{ factor = 0 has_war = yes }} }}
	}}
""")
    L[f"rus_fp_econ_{rid}"] = f"{rn}: экономическая помощь [From.GetNameDef]"
    L[f"rus_fp_econ_{rid}_desc"] = "Кредиты и русские инженеры помогут правительству, которое противостоит фашизму и коммунизму. Получатель строит гражданский завод."
    L[f"rus_fp_arms_{rid}"] = f"{rn}: военные поставки [From.GetNameDef]"
    L[f"rus_fp_arms_{rid}_desc"] = "Винтовки и инструкторы для армии дружественного правительства."
tt = FP_T.replace("__CONT__", "")
dec.append(f"""	rus_fp_guarantee = {{
		icon = generic_army_support
		cost = 25
		target_trigger = {{
			{tt}
			NOT = {{ has_guaranteed = FROM }}
		}}
		complete_effect = {{ give_guarantee = FROM }}
		ai_will_do = {{ factor = 0 }}
	}}

	rus_fp_advisers = {{
		icon = generic_army_support
		cost = 35
		days_re_enable = 180
		target_trigger = {{
			{tt}
		}}
		complete_effect = {{
			FROM = {{ army_experience = 25 add_opinion_modifier = {{ target = ROOT modifier = rus_csto_partner }} }}
			army_experience = 5
		}}
		ai_will_do = {{ factor = 1 }}
	}}

	rus_fp_invite = {{
		icon = generic_political_discourse
		cost = 50
		days_re_enable = 180
		visible = {{ is_faction_leader = yes }}
		target_trigger = {{
			{tt}
			FROM = {{ is_in_faction = no is_subject = no }}
		}}
		complete_effect = {{ FROM = {{ country_event = rus_alliance.1 }} }}
		ai_will_do = {{ factor = 1 }}
	}}
}}
""")
w("common/decisions/RUS_world_decisions.txt", "\n".join(dec))
L.update({
 "rus_offer_protection":"Предложить защиту: [From.GetNameDef]",
 "rus_offer_protection_desc":"Гарантия независимости от германской агрессии. Решать будет само правительство страны.",
 "rus_polish_treaty":"Договор с Польшей о территориальном обмене",
 "rus_polish_treaty_desc":"Если Россия поможет Польше в войне с Германией, после победы Польша получит земли до Одера и Нейсе и всю Восточную Пруссию с Кёнигсбергом. Украинские и белорусские земли отойдут к автономиям РДФР, а Вильно — Литве.",
 "rus_polish_exchange_execute":"Осуществить территориальный обмен",
 "rus_polish_exchange_execute_desc":"Германия побеждена. Пора выполнить договор с Варшавой.",
 "rus_intervention":"Интервенция: [From.GetNameDef]",
 "rus_intervention_prep_tt":"Подготовка интервенции займёт §Y30 дней§!. Если за это время режим не падёт и не найдёт покровителей, Россия §Rобъявит войну§!.",
 "rus_intervention_desc":"В [From.GetNameDef] к власти пришли радикалы. За ними не стоят великие державы, так что Россия может вмешаться и восстановить там демократию.",
 "rus_fp_guarantee":"Гарантия независимости: [From.GetNameDef]",
 "rus_fp_guarantee_desc":"Россия защитит это правительство от агрессии.",
 "rus_fp_advisers":"Военные советники: [From.GetNameDef]",
 "rus_fp_advisers_desc":"Русские офицеры обучат армию дружественного правительства.",
 "rus_fp_invite":"Пригласить в альянс: [From.GetNameDef]",
 "rus_fp_invite_desc":"Предложить вступить в наш альянс.",
})

# польский обмен (эффект)
POL_WEST = [5, 763, 63, 66, 67, 68]          # Ермланд-Мазуры, Кёнигсберг, Хинтерпоммерн (Штеттин), Нижняя и Верхняя Силезия, Остмарк
RUS_EAST = [89, 91, 93, 94, 95, 96]           # Станиславов, Львов, Волынь, Полесье, Новогрудок, Вилейка
ex = "rus_polish_exchange = {\n\tset_global_flag = rus_polish_exchange_done\n"
for s in POL_WEST:
    ex += f"\tif = {{\n\t\tlimit = {{ {s} = {{ NOT = {{ is_owned_by = POL }} }} }}\n\t\tPOL = {{ transfer_state = {s} }}\n\t}}\n\t{s} = {{ add_core_of = POL }}\n"
for s in RUS_EAST:
    ex += f"\tif = {{\n\t\tlimit = {{ {s} = {{ is_owned_by = POL }} }}\n\t\tSOV = {{ transfer_state = {s} }}\n\t}}\n"
ex += """	if = {
		limit = { country_exists = LIT 784 = { OR = { is_owned_by = POL is_owned_by = SOV } } }
		LIT = { transfer_state = 784 }
	}
	SOV = { rus_autonomy_info_update = yes }
	POL = { country_event = rus_world.8 }
	if = { limit = { country_exists = LIT } LIT = { country_event = rus_world.9 } }
}
"""
open(f"{M}/common/scripted_effects/RUS_world_effects.txt","a",encoding="utf-8").write("\n" + ex)

# ---------------- события ----------------
EV = ["add_namespace = rus_world\n"]
def ev(n, title, desc, opts, hidden=False, extra=""):
    s = f"country_event = {{\n\tid = rus_world.{n}\n"
    if hidden: s += "\thidden = yes\n"
    else: s += f"\ttitle = rus_world.{n}.t\n\tdesc = rus_world.{n}.d\n\tpicture = GFX_report_event_generic_read_write\n"
    s += "\tis_triggered_only = yes\n" + extra
    for i,(text, body) in enumerate(opts):
        k = f"rus_world.{n}.{'abcd'[i]}"
        s += f"\toption = {{\n\t\tname = {k}\n\t\t{body}\n\t}}\n"; L[k] = text
    s += "}\n"; EV.append(s)
    if not hidden: L[f"rus_world.{n}.t"] = title; L[f"rus_world.{n}.d"] = desc

ev(1, "Россия предлагает защиту", "Посол РДФР передал предложение Москвы: Россия гарантирует нашу независимость от германской агрессии. Взамен ничего не требуют, но многие в правительстве помнят, что ещё недавно Россия была империей.",
   [("Принять гарантии.", """ai_chance = {
			base = 50
			modifier = { factor = 0.6 tag = POL }
			modifier = { factor = 0.3 tag = CZE }
			modifier = { factor = 1.5 has_opinion = { target = FROM value > 49 } }
			modifier = { factor = 2 GER = { has_government = fascism } threat > 0.4 }
		}
		set_country_flag = rus_under_rus_protection
		add_opinion_modifier = { target = FROM modifier = rus_csto_partner }
		FROM = { give_guarantee = ROOT country_event = rus_world.2 }"""),
    ("Мы справимся сами.", """ai_chance = { base = 50 }
		set_country_flag = { flag = rus_protection_offered days = 365 }
		FROM = { country_event = rus_world.3 }""")])
ev(2, "Гарантии приняты", "[From.GetNameDefCap] приняла гарантии независимости. Если Германия нападёт, Россия выступит на её стороне.", [("Хорошо.", "add_political_power = 10")])
ev(3, "Гарантии отвергнуты", "[From.GetNameDefCap] отказалась от русских гарантий. Можно будет повторить предложение через год.", [("Жаль.", "add_political_power = -10")])
ev(5, "Предложение Москвы", "Россия предлагает договор: если Германия нападёт, русская армия придёт на помощь. После победы Польша получит Силезию, Померанию до Одера и всю Восточную Пруссию с Кёнигсбергом, но уступит украинские и белорусские воеводства, а Вильно отдаст Литве.",
   [("Подписать договор.", """ai_chance = { base = 40 modifier = { factor = 2 GER = { has_government = fascism } threat > 0.5 } }
		set_global_flag = rus_polish_exchange_treaty
		FROM = { country_event = rus_world.6 }"""),
    ("Ни пяди восточных земель!", """ai_chance = { base = 60 }
		FROM = { set_country_flag = { flag = rus_polish_treaty_refused days = 365 } country_event = rus_world.7 }""")])
ev(6, "Договор с Польшей подписан", "Польша согласилась на территориальный обмен. Договор вступит в силу, если Россия будет воевать с Германией вместе с Польшей и Германия будет побеждена.", [("Варшава и Москва вместе!", "add_political_power = 25")])
ev(7, "Польша отвергла договор", "Варшава не готова уступить восточные воеводства. Вернуться к вопросу можно через год.", [("Подождём.", "add_political_power = -10")])
ev(8, "Новые границы Польши", "Договор выполнен. Польша получила Силезию, Померанию со Штеттином и всю Восточную Пруссию с Кёнигсбергом. Восточные воеводства отошли к украинской и белорусской автономиям РДФР.", [("Новая Польша.", "add_stability = 0.05")])
ev(9, "Вильно возвращается", "По русско-польскому договору Вильно возвращается Литве. Древняя столица снова литовская.", [("Vilnius mūsų!", "add_stability = 0.10")])
ev(20, "Смута в России", "В России снова гражданская война. Правительство в Москве слабо, и многие советуют воспользоваться моментом.",
   [("Поддержать единомышленников в России.", """trigger = { any_country = { rus_is_russian_gov = yes NOT = { tag = SOV } has_war_with = SOV has_government = ROOT } }
		ai_chance = { base = 50 }
		random_country = {
			limit = { rus_is_russian_gov = yes NOT = { tag = SOV } has_war_with = SOV has_government = ROOT }
			ROOT = { add_to_war = { targeted_alliance = PREV enemy = SOV } }
		}"""),
    ("Занять приграничные земли.", "ai_chance = { base = 30 modifier = { factor = 2 tag = JAP } }\n\t\t" + "\n\t\t".join(
        f"if = {{ limit = {{ tag = {t} }} declare_war_on = {{ target = SOV type = take_state_focus generator = {{ {' '.join(map(str,s))} }} }} }}" for t,s in NB.items())),
    ("Не вмешиваться.", "ai_chance = { base = 40 }")])
ev(30, "Факел свободы", "Великие демократии Запада пали или отреклись от свободы. Американская республика больше не защищает свободный мир. Взгляды угнетённых всего мира обращены к Москве: Россия несёт факел свободы.",
   [("Россия — оплот свободы!", """add_ideas = rus_torch_of_liberty
		set_country_flag = rus_torch_of_liberty
		if = {
			limit = { is_faction_leader = yes }
			set_faction_name = RUS_faction_free_world
		}
		else_if = {
			limit = { is_in_faction = no }
			create_faction_from_template = faction_template_rus_free_world
		}
		else = {
			# Россия возглавляет альянс, в котором состоит (главная роль — у неё, а не у США)
			set_faction_leader = yes
			set_faction_name = RUS_faction_free_world
		}
		every_country = {
			limit = { exists = yes has_government = democratic is_in_faction = no is_subject = no NOT = { tag = ROOT } NOT = { has_war_with = ROOT } }
			country_event = rus_alliance.1
		}""")])
ev(101, "", "", [("", "rus_world_setup = yes")], hidden=True,
   extra="\tfire_only_once = yes\n\ttrigger = {\n\t\ttag = SOV\n\t\tNOT = { has_global_flag = rus_world_setup_done }\n\t}\n\tmean_time_to_happen = { days = 1 }\n")
for n, v in ((110, 0.02), (111, 0.01)):
    ev(n, "", "", [("", f"subtract_from_variable = {{ rus_invest_cg = {v} }}\n\t\tclamp_variable = {{ var = rus_invest_cg min = 0 }}\n\t\tforce_update_dynamic_modifier = yes")], hidden=True)
ev(100, "", "", [("", "rus_world_pulse = yes")], hidden=True,
   extra="\timmediate = {\n\t\tcountry_event = { id = rus_world.100 days = 30 }\n\t}\n")
w("events/RUS_world.txt", "\n".join(EV))

# ---------------- цвет страны (тёмно-зелёный) ----------------
GREEN, GREEN_UI = "46 100 58", "62 132 76"
if VAN and os.path.exists(f"{VAN}/common/countries/colors.txt"):
    c = open(f"{VAN}/common/countries/colors.txt", encoding="utf-8-sig").read()
    c = re.sub(r"(\nSOV = \{\s*color = rgb \{)[^}]*(\}\s*color_ui = rgb \{)[^}]*(\})", rf"\1 {GREEN} \2 {GREEN_UI} \3", c, count=1)
    # Алаш-Орда (KAZ) — тёмно-синяя
    c = c.rstrip() + "\n\n# --- РДФР: Республика Алаш-Орда ---\nKAZ = {\n\tcolor = rgb { 22 42 112 }\n\tcolor_ui = rgb { 44 78 180 }\n}\n"
    w("common/countries/colors.txt", c)
    s = open(f"{VAN}/common/countries/Soviet Union.txt", encoding="utf-8-sig").read()
    w("common/countries/Soviet Union.txt", re.sub(r"color = \{[^}]*\}", f"color = {{ {GREEN} }}", s, count=1))

# Казахстан называется «Республика Алаш-Орда» при любой идеологии
KAZ_L = {}
for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
    KAZ_L["KAZ" + ide] = "Республика Алаш-Орда"; KAZ_L["KAZ" + ide + "_DEF"] = "Республика Алаш-Орда"; KAZ_L["KAZ" + ide + "_ADJ"] = "алашский"
for lang in ("russian","english"):
    w(f"localisation/{lang}/replace/rus_kaz_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k,v in KAZ_L.items()), bom=True)
for lang in ("russian","english"):
    w(f"localisation/{lang}/rus_world_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k,v in L.items()), bom=True)
print("ok", len(L), "loc keys")
