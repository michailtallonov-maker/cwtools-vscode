#!/usr/bin/env python3
"""Вторая гражданская война, переработка: Сибирь красным, Крым и Поволжье — Российскому государству,
Дальневосточное правительство Свободной России (тег FER), передача флота владельцу порта, казачьи дивизии,
Кавказская коалиция, гетман Скоропадский, Бухарский эмират, японская хунта в Приморье и её возврат,
Правительствующий Сенат, переименование городов и перенос столицы красных в Москву.

Запуск после cwlore.py:  python3 -I tools/cw2.py democratic_russia
"""
import sys, os, re
from PIL import Image, ImageDraw

M = sys.argv[1]
L = {}
NS = "rus_cw2"

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)
def rd(path): return open(f"{M}/{path}", encoding="utf-8-sig").read()

# =====================================================================
# Земли
# =====================================================================
# Советской России сверх Урала: Западная и Средняя Сибирь, Алтай, Енисей и север до Хатанги
RED_ADD = [403, 571, 570, 578, 40, 654, 569, 568, 573, 582, 580, 577, 579, 824, 581, 576, 516, 878]
# Свободной России: от Иркутска до Владивостока, Якутия, Колыма, Чукотка, Камчатка, Северный Сахалин
FER_STATES = [566, 567, 575, 565, 564, 563, 561, 657, 409, 408, 560, 562, 655, 637, 874, 644, 822, 875, 574, 876, 877]
# японская военная администрация — тихоокеанское побережье
JUNTA = [408, 409, 560, 562, 655, 637, 874, 875]
def ors(states): return "OR = { " + " ".join(f"state = {x}" for x in states) + " }"

# флот: корабли из OOB по базам; база -> штат порта
BASE_STATE = {3151: 195, 3686: 137, 957: 408, 3134: 213}
def fleets():
    src = rd("history/units/RUS_1936_naval_mtg.txt")
    out = []
    for m in re.finditer(r'\tfleet = \{\n\t\tname = "([^"]+)"\n\t\tnaval_base = (\d+)(.*?)\n\t\}\n', src, re.S):
        ships = re.findall(r'ship = \{ name = "([^"]+)" (?:pride_of_the_fleet = yes )?definition = (\w+)', m.group(3))
        out.append((m.group(1), BASE_STATE[int(m.group(2))], ships))
    legacy = rd("history/units/RUS_1936_naval_legacy.txt")
    for _, _, ships in out:   # имена в обоих OOB должны совпадать, иначе transfer_ship возьмёт чужой корабль
        for n, _ in ships: assert f'name = "{n}"' in legacy, n
    return out
FLEETS = fleets()

def unit(tpl, n, exp=0.1, eqf=1.0, owner="PREV"):
    return (f'create_unit = {{ division = "division_template = \\"{tpl}\\" start_experience_factor = {exp} start_equipment_factor = {eqf}" '
            f"owner = {owner} count = {n} }}")
def units_in(pairs, tpl, exp=0.1, eqf=1.0):
    """в скоупе страны: по n дивизий в штатах, если штат её; иначе — в столице"""
    s = ""
    for st, n in pairs:
        s += (f"\t\tif = {{\n\t\t\tlimit = {{ owns_state = {st} }}\n\t\t\t{st} = {{ {unit(tpl, n, exp, eqf)} }}\n\t\t}}\n"
              f"\t\telse = {{\n\t\t\tcapital_scope = {{ {unit(tpl, n, exp, eqf)} }}\n\t\t}}\n")
    return s

COSSACK = "Kazachya diviziya"
TPL_COSSACK = f"""rus_cw2_cossack_template = {{
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_tpl_cossacks }} }}
		set_country_flag = rus_tpl_cossacks
		division_template = {{
			name = "{COSSACK}"
			regiments = {{
				cavalry = {{ x = 0 y = 0 }}
				cavalry = {{ x = 0 y = 1 }}
				cavalry = {{ x = 1 y = 0 }}
				cavalry = {{ x = 1 y = 1 }}
			}}
			support = {{ artillery = {{ x = 0 y = 0 }} }}
		}}
	}}
}}
rus_cw2_rifle_template = {{
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_tpl_sib_rifles }} }}
		set_country_flag = rus_tpl_sib_rifles
		division_template = {{
			name = "Sibirskaya strelkovaya diviziya"
			regiments = {{
				infantry = {{ x = 0 y = 0 }}
				infantry = {{ x = 0 y = 1 }}
				infantry = {{ x = 0 y = 2 }}
				infantry = {{ x = 1 y = 0 }}
				infantry = {{ x = 1 y = 1 }}
				infantry = {{ x = 1 y = 2 }}
			}}
			support = {{ artillery = {{ x = 0 y = 0 }} }}
		}}
	}}
}}
rus_cw2_mountain_template = {{
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_tpl_mountain }} }}
		set_country_flag = rus_tpl_mountain
		division_template = {{
			name = "Gornaya strelkovaya diviziya"
			regiments = {{
				infantry = {{ x = 0 y = 0 }}
				infantry = {{ x = 0 y = 1 }}
				infantry = {{ x = 0 y = 2 }}
				infantry = {{ x = 1 y = 0 }}
				infantry = {{ x = 1 y = 1 }}
				infantry = {{ x = 1 y = 2 }}
			}}
			support = {{ artillery = {{ x = 0 y = 0 }} }}
		}}
	}}
}}
rus_cw2_legion_template = {{
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_tpl_legion }} }}
		set_country_flag = rus_tpl_legion
		division_template = {{
			name = "Inostranny legion"
			regiments = {{
				infantry = {{ x = 0 y = 0 }}
				infantry = {{ x = 0 y = 1 }}
				infantry = {{ x = 0 y = 2 }}
				infantry = {{ x = 1 y = 0 }}
				infantry = {{ x = 1 y = 1 }}
				infantry = {{ x = 1 y = 2 }}
			}}
			support = {{
				artillery = {{ x = 0 y = 0 }}
				engineer = {{ x = 0 y = 1 }}
			}}
		}}
	}}
}}
"""

# =====================================================================
# Главный эффект раскола (скоуп — Республика SOV)
# =====================================================================

# Региональные коалиции восставших окраин: в каждую — только свои (правила вступления в common/factions/rules)
COALITIONS = [  # флаг, лидеры по старшинству, члены, шаблон, событие
    ("rus_caucasus_formed", ["GEO", "ARM", "AZR"], ["GEO", "ARM", "AZR"], "faction_template_rus_caucasus", 32),
    ("rus_east_formed", ["UKR", "BLR"], ["UKR", "BLR"], "faction_template_rus_ukr_blr", 35),
    ("rus_turkestan_formed", ["BUK", "KAZ", "UZB"], ["BUK", "KAZ", "UZB"], "faction_template_rus_central_asia", 36),
]
def ally_add(target):
    """добавить в альянс лидера (скоуп лидера), временно разрешив вступление"""
    return (f"{target} = {{ set_rule = {{ can_join_factions = yes }} }}\n\t\t\t\t\tadd_to_faction = {target}\n"
            f"\t\t\t\t\t{target} = {{ set_rule = {{ can_join_factions = no }} }}")
SEP_ALLY = ""
for flag, leaders, members, tpl, evn in COALITIONS:
    for i, ld in enumerate(leaders):
        before = " ".join(f"NOT = {{ AND = {{ country_exists = {x} {x} = {{ has_country_flag = rus_sep_risen }} }} }}" for x in leaders[:i])
        SEP_ALLY += f"""	if = {{
		limit = {{
			NOT = {{ has_global_flag = {flag} }}
			country_exists = {ld}
			{ld} = {{ has_country_flag = rus_sep_risen }}
			{before}
		}}
		set_global_flag = {flag}
		{ld} = {{
			set_rule = {{ can_create_factions = yes }}
			if = {{
				limit = {{ is_in_faction = yes }}
				leave_faction = yes
			}}
			create_faction_from_template = {tpl}
			every_country = {{
				limit = {{
					OR = {{ {" ".join(f"tag = {m}" for m in members if m != ld)} }}
					exists = yes
					has_country_flag = rus_sep_risen
				}}
				if = {{
					limit = {{ is_in_faction = yes }}
					leave_faction = yes
				}}
				PREV = {{
					{ally_add("PREV")}
				}}
			}}
			country_event = {{ id = rus_cw2.{evn} days = 1 }}
		}}
	}}
"""
SEP_ALLY += """	# общий для всех сторон таймер Кавказа: через 150 дней — мир со всеми фракциями гражданской войны
	if = {
		limit = {
			has_global_flag = rus_caucasus_formed
			NOT = { has_global_flag = rus_caucasus_war }
		}
		set_global_flag = rus_caucasus_war
	}
	rus_cw2_lock_factions = yes
"""


# =====================================================================
# Авиация сторон гражданской войны: истребители, штурмовики, тактические бомбардировщики
# =====================================================================
AIR = {"red": (60, 40, 25), "rsg": (70, 50, 30), "fer": (30, 20, 10)}   # истребители, штурмовики, бомбардировщики
AIR_TXT = """
# Авиация сторон гражданской войны (генерируется tools/cw2.py)
rus_cw2_air_variants = {
	if = {
		limit = { NOT = { has_country_flag = rus_air_variants } has_dlc = "By Blood Alone" }
		set_country_flag = rus_air_variants
		create_equipment_variant = {
			name = "I-16 tip 10"
			type = small_plane_airframe_1
			modules = {
				fixed_main_weapon_slot = light_mg_4x
				engine_type_slot = engine_1_1x
				special_type_slot_1 = empty
			}
		}
		create_equipment_variant = {
			name = "R-5SSS"
			type = small_plane_cas_airframe_1
			modules = {
				fixed_main_weapon_slot = bomb_locks
				fixed_auxiliary_weapon_slot_1 = empty
				engine_type_slot = engine_1_1x
				special_type_slot_1 = empty
			}
		}
		create_equipment_variant = {
			name = "SB-2M"
			type = medium_plane_airframe_1
			modules = {
				fixed_main_weapon_slot = medium_bomb_bay
				fixed_auxiliary_weapon_slot_1 = bomb_locks
				engine_type_slot = engine_2_2x
				special_type_slot_1 = lmg_defense_turret_2x
			}
		}
	}
}
"""
for side, (f, c, t) in AIR.items():
    AIR_TXT += f"""rus_cw2_air_{side} = {{
	rus_cw2_air_variants = yes
	if = {{
		limit = {{ has_dlc = "By Blood Alone" }}
		add_equipment_to_stockpile = {{ type = small_plane_airframe_1 amount = {f} producer = ROOT variant_name = "I-16 tip 10" }}
		add_equipment_to_stockpile = {{ type = small_plane_cas_airframe_1 amount = {c} producer = ROOT variant_name = "R-5SSS" }}
		add_equipment_to_stockpile = {{ type = medium_plane_airframe_1 amount = {t} producer = ROOT variant_name = "SB-2M" }}
	}}
	else = {{
		add_equipment_to_stockpile = {{ type = fighter_equipment_1 amount = {f} producer = ROOT }}
		add_equipment_to_stockpile = {{ type = CAS_equipment_1 amount = {c} producer = ROOT }}
		add_equipment_to_stockpile = {{ type = tac_bomber_equipment_1 amount = {t} producer = ROOT }}
	}}
	air_experience = 25
	capital_scope = {{ add_building_construction = {{ type = air_base level = 3 instant_build = yes }} }}
}}
"""

E = "# Переработка второй гражданской войны (генерируется tools/cw2.py)\n" + TPL_COSSACK + AIR_TXT
E += "\n# Вызывается в rus_start_three_way_civil_war после отделения красных и Российского государства\nrus_cw2_start = {\n"
E += "\t# 1. Урал и Сибирь — Советской России\n\tif = {\n\t\tlimit = { event_target:rus_red_state = { exists = yes } }\n\t\tevent_target:rus_red_state = {\n"
for st in RED_ADD:
    E += f"\t\t\tif = {{\n\t\t\t\tlimit = {{ SOV = {{ owns_state = {st} }} {st} = {{ is_controlled_by = SOV }} }}\n\t\t\t\ttransfer_state = {st}\n\t\t\t}}\n"
E += "\t\t}\n\t}\n"
E += f"""	# 2. Дальний Восток — Дальневосточное правительство Свободной России
	every_owned_state = {{
		limit = {{
			{ors(FER_STATES)}
			is_controlled_by = ROOT
		}}
		add_core_of = FER
	}}
	if = {{
		limit = {{ NOT = {{ country_exists = FER }} }}
		release = FER
	}}
	else = {{
		every_owned_state = {{
			limit = {{
				{ors(FER_STATES)}
				is_controlled_by = ROOT
			}}
			transfer_state_to = FER
		}}
	}}
	if = {{
		limit = {{ country_exists = FER }}
		FER = {{ rus_cw2_fer_setup = yes }}
	}}
	# Монголия присоединяет Туву, обе выходят из Союза свободных народов
	if = {{
		limit = {{ country_exists = MON country_exists = TAN }}
		if = {{
			limit = {{ TAN = {{ is_subject_of = SOV }} }}
			end_puppet = TAN
		}}
		if = {{
			limit = {{ MON = {{ is_subject_of = SOV }} }}
			end_puppet = MON
		}}
		TAN = {{
			if = {{
				limit = {{ is_in_faction = yes }}
				leave_faction = yes
			}}
			every_owned_state = {{ add_core_of = MON }}
		}}
		MON = {{
			if = {{
				limit = {{ is_in_faction = yes }}
				leave_faction = yes
			}}
			annex_country = {{ target = TAN transfer_troops = yes }}
			country_event = {{ id = {NS}.91 days = 2 }}
		}}
	}}
	# 3. Флот — тому, кто держит порт его базы
	rus_cw2_navy_split = yes
	# Корнилов — главнокомандующий, диархия Деникина — Корнилова
	rus_cw2_kornilov = yes
	# весь мир узнаёт о второй гражданской войне в России
	every_country = {{
		limit = {{ exists = yes }}
		country_event = {{ id = {NS}.90 days = 1 }}
	}}
	# 4. Казачьи дивизии всем сторонам
	rus_cw2_cossack_template = yes
{units_in([(219, 3)], COSSACK, 0.2)}	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
		event_target:rus_red_state = {{
			rus_cw2_cossack_template = yes
			capital_scope = {{ {unit(COSSACK, 3, 0.2)} }}
			rus_cw2_air_red = yes
			# красногвардейские стрелковые дивизии Урала и Сибири
			rus_cw2_rifle_template = yes
{units_in([(653, 4), (398, 3), (399, 3), (651, 2)], "Sibirskaya strelkovaya diviziya", 0.1)}
		}}
	}}
	if = {{
		limit = {{ country_exists = RSG }}
		RSG = {{ rus_cw2_rsg_setup = yes }}
	}}
	# Авиация Республики делится: ~20% — красным, ~25% — Российскому государству, ~8% — Дальнему Востоку,
	# у Республики остаётся ~47% (доли считаются от остатка после каждой передачи).
	# Армия: после раскола (красным ушла четверть) ещё 30% дивизий переходит к красным и 25% — к Российскому государству:
	# у Республики остаётся ~40% довоенной армии (из ~110 дивизий — около 40-45)
	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
		transfer_units_fraction = {{ target = event_target:rus_red_state size = 0 stockpile_ratio = 0 army_ratio = 0.3 navy_ratio = 0 air_ratio = 0.2 }}
	}}
	if = {{
		limit = {{ country_exists = RSG }}
		transfer_units_fraction = {{ target = RSG size = 0 stockpile_ratio = 0 army_ratio = 0.25 navy_ratio = 0 air_ratio = 0.31 }}
	}}
	# разброд в армии Республики: офицеры перебегают, полки не верят приказам
	add_timed_idea = {{ idea = rus_republic_army_disarray days = 365 }}
	if = {{
		limit = {{ country_exists = FER }}
		transfer_units_fraction = {{ target = FER size = 0 stockpile_ratio = 0 army_ratio = 0 navy_ratio = 0 air_ratio = 0.15 }}
	}}
	# 5. Фашистские Германия, Италия и Япония помогают Российскому государству
	if = {{
		limit = {{ country_exists = RSG }}
		every_country = {{
			limit = {{
				OR = {{ tag = GER tag = ITA tag = JAP }}
				exists = yes
				has_government = fascism
			}}
			country_event = {{ id = {NS}.40 days = 7 }}
		}}
	}}
}}

# Флот: корабли базы уходят к тому, кто контролирует штат порта
rus_cw2_navy_split = {{
"""
for i, (name, st, ships) in enumerate(FLEETS):
    tgt = f"rus_port_holder_{i}"
    E += f"""	# {name}
	{st} = {{
		if = {{
			limit = {{ NOT = {{ is_controlled_by = SOV }} }}
			controller = {{ save_event_target_as = {tgt} }}
		}}
	}}
	if = {{
		limit = {{ has_event_target = {tgt} }}
		SOV = {{
""" + "".join(f'\t\t\ttransfer_ship = {{ prefer_name = "{n}" type = {d} target = event_target:{tgt} }}\n' for n, d in ships) + "\t\t}\n\t}\n"
E += "}\n"

E += f"""
# Российское государство: 12 казачьих дивизий Дона и Кубани; опыт для своих шаблонов
rus_cw2_rsg_setup = {{
	rus_cw2_cossack_template = yes
	rus_cw2_air_rsg = yes
	army_experience = 30
{units_in([(234, 4), (238, 4), (218, 4)], COSSACK, 0.25)}}}

# Дальневосточное правительство Свободной России
rus_cw2_fer_setup = {{
	set_country_flag = rus_fer_free
	save_global_event_target_as = rus_fer
	set_cosmetic_tag = RUS_FREE_RUSSIA
	inherit_technology = SOV
	set_politics = {{ ruling_party = democratic elections_allowed = no }}
	set_popularities = {{
		democratic = 60
		neutrality = 20
		communism = 15
		fascism = 5
	}}
	set_party_name = {{ ideology = democratic long_name = FER_duma_party_long name = FER_duma_party }}
	if = {{
		limit = {{ NOT = {{ has_character = RUS_fer_provisional_duma }} }}
		recruit_character = RUS_fer_provisional_duma
	}}
	promote_character = RUS_fer_provisional_duma
	if = {{
		limit = {{ NOT = {{ has_character = RUS_vasily_boldyrev }} }}
		recruit_character = RUS_vasily_boldyrev
	}}
	if = {{
		limit = {{ owns_state = 408 }}
		set_capital = {{ state = 408 }}
	}}
	add_ideas = rus_fer_provisional_duma_idea
	rus_cw2_air_fer = yes
	add_manpower = 60000
	add_equipment_to_stockpile = {{ type = infantry_equipment_1 amount = 12000 producer = SOV }}
	add_equipment_to_stockpile = {{ type = artillery_equipment_1 amount = 400 producer = SOV }}
	add_equipment_to_stockpile = {{ type = support_equipment_1 amount = 300 producer = SOV }}
	# 6 стрелковых, 10 ополченских и 2 казачьи дивизии
	rus_cw2_rifle_template = yes
	rus_militia_template = yes
	rus_cw2_cossack_template = yes
{units_in([(408, 2), (409, 2), (563, 2)], "Sibirskaya strelkovaya diviziya", 0.15)}{units_in([(566, 3), (563, 3), (409, 2), (561, 2)], "Opolchenie", 0.05, 0.8)}{units_in([(563, 1), (409, 1)], COSSACK, 0.2)}	# временная независимость: хунту не признаёт, ни с кем не воюет, пока сам не выберет сторону (дерево rus_fer_focus)
	country_event = {{ id = {NS}.1 days = 1 }}
	# через три месяца — выборы во Временную думу (решением)
	country_event = {{ id = {NS}.10 days = 90 }}
}}

# Красный переворот на Дальнем Востоке: союз с Советской Россией
rus_cw2_fer_coup = {{
	set_country_flag = rus_fer_red
	drop_cosmetic_tag = yes
	set_politics = {{ ruling_party = communism elections_allowed = no }}
	set_popularities = {{
		communism = 55
		democratic = 30
		neutrality = 10
		fascism = 5
	}}
	if = {{
		limit = {{ NOT = {{ has_character = RUS_fer_dalrevkom }} }}
		recruit_character = RUS_fer_dalrevkom
	}}
	promote_character = RUS_fer_dalrevkom
	remove_ideas = rus_fer_provisional_duma_idea
	if = {{
		limit = {{ is_in_faction = yes }}
		leave_faction = yes
	}}
	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
		if = {{
			limit = {{ has_war_with = event_target:rus_red_state }}
			white_peace = event_target:rus_red_state
		}}
		event_target:rus_red_state = {{
			if = {{
				limit = {{ is_in_faction = no }}
				create_faction_from_template = faction_template_rus_comintern
			}}
			if = {{
				limit = {{ is_faction_leader = yes }}
				add_to_faction = FER
			}}
		}}
	}}
	if = {{
		limit = {{ NOT = {{ has_war_with = SOV }} }}
		declare_war_on = {{ target = SOV type = annex_everything }}
	}}
	if = {{
		limit = {{ country_exists = RSG NOT = {{ has_war_with = RSG }} }}
		declare_war_on = {{ target = RSG type = annex_everything }}
	}}
	# Япония может ввести войска в Приморье
	if = {{
		limit = {{
			country_exists = JAP
			JAP = {{ OR = {{ has_government = fascism has_government = neutrality }} }}
		}}
		JAP = {{ country_event = {{ id = {NS}.20 days = 10 }} }}
	}}
}}

# Япония (скоуп JAP): военная администрация на побережье, остальное — Советской России
rus_cw2_japan_junta = {{
	FER = {{
		every_owned_state = {{
			limit = {{ {ors(JUNTA)} }}
			add_core_of = VLA
		}}
		if = {{
			limit = {{ NOT = {{ country_exists = VLA }} }}
			release = VLA
		}}
		else = {{
			every_owned_state = {{
				limit = {{ {ors(JUNTA)} }}
				transfer_state_to = VLA
			}}
		}}
	}}
	if = {{
		limit = {{ country_exists = VLA }}
		VLA = {{ rus_cw2_vla_setup = yes }}
		puppet = VLA
		# Тихоокеанский флот — тому, кто теперь держит Владивосток
		FER = {{ transfer_navy = {{ target = VLA }} }}
	}}
	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} country_exists = FER }}
		event_target:rus_red_state = {{
			annex_country = {{ target = FER transfer_troops = yes }}
			country_event = {{ id = {NS}.21 days = 1 }}
		}}
	}}
}}
rus_cw2_vla_setup = {{
	set_country_flag = rus_primorye_junta
	set_cosmetic_tag = RUS_PRIMORYE_JUNTA
	inherit_technology = JAP
	set_politics = {{ ruling_party = neutrality elections_allowed = no }}
	set_popularities = {{
		neutrality = 70
		fascism = 20
		democratic = 5
		communism = 5
	}}
	if = {{
		limit = {{ NOT = {{ has_character = VLA_RUS_umezu_yoshijiro }} }}
		recruit_character = VLA_RUS_umezu_yoshijiro
	}}
	promote_character = VLA_RUS_umezu_yoshijiro
	if = {{
		limit = {{ owns_state = 408 }}
		set_capital = {{ state = 408 }}
	}}
	add_manpower = 10000
	rus_militia_template = yes
	capital_scope = {{ {unit("Opolchenie", 3, 0.1)} }}
}}

# Конец войны (скоуп — победитель): Приморье, красный Дальний Восток
rus_cw2_after_victory = {{
	save_global_event_target_as = rus_cw_winner
	remove_ideas = rus_denikin_kornilov_diarchy
	if = {{
		limit = {{
			country_exists = VLA
			country_exists = JAP
			VLA = {{ is_subject_of = JAP }}
		}}
		if = {{
			limit = {{ original_tag = RSG }}
			set_variable = {{ rus_jap_chance = 90 }}
			rus_cw2_jap_roll = yes
		}}
		else_if = {{
			limit = {{ tag = SOV }}
			set_variable = {{ rus_jap_chance = 50 }}
			set_country_flag = rus_jap_talks_open
			country_event = {{ id = {NS}.55 days = 3 }}
		}}
	}}
	if = {{
		limit = {{
			has_country_flag = rus_red_rebels
			country_exists = FER
			FER = {{ has_country_flag = rus_fer_red }}
		}}
		country_event = {{ id = {NS}.61 days = 2 }}
	}}
}}
# Бросок: вернёт ли Япония Приморье (скоуп — русский победитель)
rus_cw2_jap_roll = {{
	set_temp_variable = {{ rus_jap_roll = 0 }}
	set_temp_variable_to_random = {{ var = rus_jap_roll min = 0 max = 100 integer = yes }}
	if = {{
		limit = {{ check_variable = {{ rus_jap_roll < rus_jap_chance }} }}
		JAP = {{ set_country_flag = rus_jap_will_return }}
	}}
	else = {{
		JAP = {{ clr_country_flag = rus_jap_will_return }}
	}}
	JAP = {{ country_event = {{ id = {NS}.50 days = 3 }} }}
}}
# Япония возвращает побережье (скоуп JAP, FROM — русский победитель); Северный Сахалин остаётся Японии
rus_cw2_jap_return = {{
	if = {{
		limit = {{ VLA = {{ owns_state = 655 }} }}
		transfer_state = 655
	}}
	FROM = {{
		annex_country = {{ target = VLA transfer_troops = yes }}
		country_event = {{ id = {NS}.51 days = 1 }}
	}}
}}
# Республика восстановила выборы: демократический Дальний Восток может мирно воссоединиться
rus_cw2_restore_elections = {{
	remove_ideas = rus_denikin_kornilov_diarchy
	if = {{
		limit = {{
			tag = SOV
			country_exists = FER
			FER = {{
				has_country_flag = rus_fer_free
				NOT = {{ has_country_flag = rus_fer_red }}
				NOT = {{ has_war_with = SOV }}
			}}
		}}
		FER = {{ country_event = {{ id = {NS}.60 days = 5 }} }}
	}}
}}

# Сепаратисты: гетман, демократии Закавказья, эмир
rus_cw2_ukr_hetmanate = {{
	set_cosmetic_tag = RUS_UKR_HETMANATE
	set_politics = {{ ruling_party = neutrality elections_allowed = no }}
	set_popularities = {{
		neutrality = 55
		democratic = 25
		communism = 10
		fascism = 10
	}}
	set_party_name = {{ ideology = neutrality long_name = UKR_hetman_party_long name = UKR_hetman_party }}
	if = {{
		limit = {{ NOT = {{ has_character = UKR_RUS_pavlo_skoropadsky }} }}
		recruit_character = UKR_RUS_pavlo_skoropadsky
	}}
	promote_character = UKR_RUS_pavlo_skoropadsky
}}
"""
for tag, ch, pop, nd in (("geo", "GEO_RUS_noe_zhordania", 65, 4), ("arm", "ARM_RUS_hovhannes_kajaznuni", 60, 3), ("azr", "AZR_RUS_mahammad_amin_rasulzade", 60, 3)):
    E += f"""rus_cw2_{tag}_republic = {{
	# горные стрелковые дивизии сверх ополчения
	rus_cw2_mountain_template = yes
	add_manpower = 15000
	add_equipment_to_stockpile = {{ type = infantry_equipment_1 amount = 3000 producer = SOV }}
	add_equipment_to_stockpile = {{ type = artillery_equipment_1 amount = 100 producer = SOV }}
	capital_scope = {{ {unit("Gornaya strelkovaya diviziya", nd, 0.15)} }}
	set_politics = {{ ruling_party = democratic elections_allowed = yes }}
	set_popularities = {{
		democratic = {pop}
		neutrality = {85 - pop}
		communism = 10
		fascism = 5
	}}
	if = {{
		limit = {{ NOT = {{ has_character = {ch} }} }}
		recruit_character = {ch}
	}}
	promote_character = {ch}
}}
"""
E += f"""rus_cw2_buk_emirate = {{
	set_cosmetic_tag = RUS_BUKHARA_EMIRATE
	set_politics = {{ ruling_party = neutrality elections_allowed = no }}
	set_popularities = {{
		neutrality = 70
		fascism = 10
		democratic = 10
		communism = 10
	}}
	if = {{
		limit = {{ NOT = {{ has_character = BUK_RUS_alim_khan }} }}
		recruit_character = BUK_RUS_alim_khan
	}}
	promote_character = BUK_RUS_alim_khan
}}

# Союзы восставших (скоуп — Республика, в конце национальных восстаний)
rus_cw2_sep_alliances = {{
""" + SEP_ALLY + f"""}}

# Восстание Кавказа в землях Российского государства (скоуп RSG)
rus_caucasus_uprisings = {{
	if = {{
		limit = {{ any_owned_state = {{ is_core_of = GEO }} NOT = {{ country_exists = GEO }} }}
		release = GEO
		GEO = {{
			rus_separatist_rise = yes
			rus_cw2_geo_republic = yes
		}}
	}}
	if = {{
		limit = {{ any_owned_state = {{ is_core_of = ARM }} NOT = {{ country_exists = ARM }} }}
		release = ARM
		ARM = {{
			rus_separatist_rise = yes
			rus_cw2_arm_republic = yes
		}}
	}}
	if = {{
		limit = {{ any_owned_state = {{ is_core_of = AZR }} NOT = {{ country_exists = AZR }} }}
		release = AZR
		AZR = {{
			rus_separatist_rise = yes
			rus_cw2_azr_republic = yes
		}}
	}}
}}

# До конца гражданской войны восставшие окраины и Монголия не вступают ни в какие другие альянсы
rus_cw2_lock_factions = {{
	every_country = {{
		limit = {{
			exists = yes
			OR = {{
				has_country_flag = rus_sep_risen
				tag = MON
			}}
			NOT = {{ has_global_flag = rus_cw_over }}
		}}
		set_country_flag = rus_cw_faction_locked
		set_rule = {{ can_join_factions = no can_create_factions = no }}
	}}
}}
# Конец войны (скоуп любой): запрет снят
rus_cw2_unlock_factions = {{
	every_country = {{
		limit = {{ has_country_flag = rus_cw_faction_locked }}
		clr_country_flag = rus_cw_faction_locked
		set_rule = {{ can_join_factions = yes can_create_factions = yes }}
	}}
}}

# «Фасадная демократия»: Сенат вместо Думы и Государственного совета
rus_cw2_facade_democracy = {{
	set_country_flag = rus_facade_democracy
	remove_ideas = rus_rs_autocracy
	add_ideas = rus_rs_facade_democracy_idea
	add_stability = 0.05
	add_popularity = {{ ideology = democratic popularity = 0.05 }}
}}
rus_cw2_clear_senate = {{
	remove_ideas = rus_senate_monarchists
	remove_ideas = rus_senate_octobrists
	remove_ideas = rus_senate_national_union
	remove_ideas = rus_senate_progressists
}}
"""

import glob
ARMY_CHIEFS_ = sorted(set(re.findall(r"idea_token = (\w+_army_chief)", "".join(open(f, encoding="utf-8-sig").read() for f in glob.glob(f"{M}/common/characters/*.txt") if not f.endswith("RUS_cw2_characters.txt")))))
E += """
# Корнилов — Верховный главнокомандующий, диархия с Деникиным (скоуп — Республика, в начале войны)
rus_cw2_kornilov = {
	if = {
		limit = { NOT = { has_character = RUS_lavr_kornilov } }
		recruit_character = RUS_lavr_kornilov
	}
""" + "".join(f"\tif = {{\n\t\tlimit = {{ has_character = {t[:-11]} }}\n\t\tdeactivate_advisor = {t}\n\t}}\n" for t in ARMY_CHIEFS_) + """	activate_advisor = RUS_lavr_kornilov_army_chief
	add_ideas = rus_denikin_kornilov_diarchy
}

# Конец таймера Кавказского фронта: мир на статус-кво со всеми сторонами гражданской войны
rus_cw2_caucasus_peace = {
	if = {
		limit = { NOT = { has_global_flag = rus_caucasus_peace } }
		set_global_flag = rus_caucasus_peace
		every_country = {
			limit = {
				OR = { rus_is_russian_gov = yes tag = FER tag = VLA }
				exists = yes
				any_country = {
					OR = { tag = GEO tag = ARM tag = AZR }
					exists = yes
					has_war_with = PREV
				}
			}
			every_country = {
				limit = {
					OR = { tag = GEO tag = ARM tag = AZR }
					exists = yes
					has_war_with = PREV
				}
				white_peace = PREV
			}
			country_event = { id = rus_cw2.31 days = 1 }
		}
		every_country = {
			limit = { OR = { tag = GEO tag = ARM tag = AZR } exists = yes }
			country_event = { id = rus_cw2.31 days = 1 }
		}
	}
}
"""

# --- переименование городов Советской Россией ---
REN = [  # (провинция ПП, новое имя, штат, переименовать штат?)
 (3529, "Толстойград", "Tolstoygrad", 217, True),
 (1821, "Свердловск", "Sverdlovsk", 653, True),
 (392, "Ульяновск", "Ulyanovsk", 250, True),
 (11375, "Горький", "Gorky", 252, True),
 (11225, "Куйбышев", "Kuibyshev", 251, True),
 (6124, "Киров", "Kirov", 400, True),
 (3734, "Краснодар", "Krasnodar", 234, True),
 (3151, "Ленинград", "Leningrad", 195, True),
 (6245, "Калинин", "Kalinin", 247, True),
 (6474, "Донецк", "Donetsk", 227, True),
 (7274, "Новосибирск", "Novosibirsk", 570, True),
]
E += "\n# Советская Россия переименовывает города в своих штатах\nrus_cw2_rename_cities = {\n"
LEN = {}
for prov, ru, en, st, sn in REN:
    k = f"RUS_SOVNAME_{prov}"; L[k] = ru; LEN[k] = en
    E += f"\tif = {{\n\t\tlimit = {{ owns_state = {st} NOT = {{ has_global_flag = rus_renamed_{prov} }} }}\n\t\tset_global_flag = rus_renamed_{prov}\n\t\tset_province_name = {{ id = {prov} name = {k} }}\n"
    if sn:
        sk = f"RUS_SOVSTATE_{st}"; L[sk] = ru; LEN[sk] = en
        E += f"\t\t{st} = {{ set_state_name = {sk} }}\n"
    E += "\t}\n"
E += "}\n"
CAN_RENAME = "OR = {\n" + "".join(f"\t\t\t\tAND = {{ owns_state = {st} NOT = {{ has_global_flag = rus_renamed_{prov} }} }}\n" for prov, _, _, st, _ in REN) + "\t\t\t}"
w("common/scripted_effects/RUS_cw2_effects.txt", E)

# =====================================================================
# События
# =====================================================================
EV = []
def ev(n, title, desc, pic, opts, hidden=False, immediate=None, trigger=None):
    k = f"{NS}.{n}"
    s = f"country_event = {{\n\tid = {k}\n"
    if hidden:
        s += "\thidden = yes\n"
    else:
        s += f"\ttitle = {k}.t\n\tdesc = {k}.d\n\tpicture = GFX_report_event_{pic}\n"
        L[f"{k}.t"] = title; L[f"{k}.d"] = desc
    s += "\tis_triggered_only = yes\n"
    if trigger: s += f"\ttrigger = {{\n\t\t{trigger}\n\t}}\n"
    if immediate: s += f"\timmediate = {{\n\t\t{immediate}\n\t}}\n"
    for i, o in enumerate(opts):
        txt, eff, ai = o[0], o[1], o[2]
        key = f"{k}.{'abcdef'[i]}"; L[key] = txt
        s += f"\toption = {{\n\t\tname = {key}\n"
        if len(o) > 3 and o[3]: s += f"\t\ttrigger = {{ {o[3]} }}\n"
        if ai is not None: s += f"\t\tai_chance = {{ {ai if not str(ai).isdigit() else 'base = ' + str(ai)} }}\n"
        if eff: s += "\t\t" + eff.replace("\n", "\n\t\t") + "\n"
        s += "\t}\n"
    EV.append(s + "}\n")

ev(1, "Дальневосточное правительство Свободной России",
   "Пока в Москве Деникин разгоняет Государственный совет, во Владивостоке собрались депутаты Думы от Сибири и Дальнего Востока. Они объявили, что не признают ни диктатуры генералов, ни красных, ни чернорубашечников: до освобождения России от Иркутска до Владивостока правит §YВременная дума§!.\n\n"
   "Воевать вместе с Республикой Владивосток отказался: в Москве правит военная хунта, а Дума хунте не верит. Дальний Восток получил §Yвременную независимость§! — он ни с кем не воюет, пока сам не выберет сторону или пока в Москве не восстановят выборы.\n\n"
   "Через три месяца будут проведены выборы во Временную думу.",
   "generic_read_write", [("Россия ещё свободна!", "add_war_support = 0.05", None)])
ev(10, None, None, None, [("ОК", None, None)], hidden=True, immediate="set_country_flag = rus_fer_elections_ready")
ev(11, "Выборы на Дальнем Востоке",
   "Три месяца Временная дума правила от имени всей свободной России. Теперь на избирательные участки идут рабочие Владивостока, золотоискатели Бодайбо, казаки Забайкалья и крестьяне Амура.\n\n"
   "Восточные кадеты генерала §YВасилия Болдырева§! обещают закон и порядок. Но во Владивостокском порту и на Транссибе сильны большевики: Дальревком готовится взять власть, если выборы будут проиграны.",
   "gathering_protest",
   [("Побеждают Восточные кадеты", """set_country_flag = rus_fer_democracy
set_party_name = { ideology = democratic long_name = FER_east_kadets_long name = FER_east_kadets }
set_politics = { ruling_party = democratic elections_allowed = yes }
promote_character = RUS_vasily_boldyrev
remove_ideas = rus_fer_provisional_duma_idea
add_stability = 0.10
add_political_power = 50""", 70),
    ("Коммунистический переворот", f"country_event = {{ id = {NS}.12 }}", 30)])
ev(12, "Красный Владивосток",
   "Ночью красногвардейцы порта и железнодорожных мастерских заняли почтамт, телеграф и здание Думы. Депутаты арестованы, генерал Болдырев бежал в Харбин. Власть перешла к §RДальневосточному революционному комитету§!.\n\n"
   "Дальревком объявил о союзе с Советской Россией и о войне Республике и Российскому государству.",
   "generic_riot", [("Вся власть Дальревкому!", "rus_cw2_fer_coup = yes", None)])
ev(20, "Красные во Владивостоке",
   "Во Владивостоке власть захватили большевики, Дальний Восток объявил о союзе с Советской Россией. Военное министерство требует ввести войска в Приморье: Квантунская армия рядом, а русские слишком заняты своей войной, чтобы сопротивляться.\n\n"
   "Военная администрация под началом генерала §YУмэдзу Ёсидзиро§! займёт тихоокеанское побережье без единого выстрела. Остальной Дальний Восток отойдёт к Советской России.",
   "generic_military_parade",
   [("Ввести войска в Приморье", "rus_cw2_japan_junta = yes", 80),
    ("Не вмешиваться в русские дела", "add_political_power = 25", "base = 20\n\t\t\tmodifier = { add = 60 FER = { has_country_flag = rus_fer_us_friend } }")])
ev(21, "Дальний Восток — советский",
   "Японские войска заняли тихоокеанское побережье, где теперь правит военная администрация. Дальревком распустил своё правительство: Иркутск, Чита и Якутия вошли в состав Советской России.",
   "generic_read_write", [("Мы ещё вернёмся во Владивосток", "add_war_support = 0.05", None)])
ev(31, "Мир на Кавказе",
   "Сто пятьдесят дней русские армии пытались сломить Кавказ, но горные перевалы так и не были взяты. В Тифлисе подписан мир на условиях §Yстатус-кво§!: Грузия, Армения и Азербайджан больше не воюют ни с одной из сторон гражданской войны в России.",
   "generic_read_write", [("Мир подписан", "add_stability = 0.03", None)])
ev(32, "Кавказская коалиция",
   "Грузия, Армения и Азербайджан, недавно воевавшие друг с другом, объединились перед лицом русской угрозы. Главой коалиции стала Грузия: в Тифлисе собрались правительства Жордании, Качазнуни и Расулзаде.\n\n"
   "Если русским армиям не удастся победить Кавказ до срока (таймер — в решениях «Кавказский фронт»; по умолчанию §Y150 дней§!, срок задаётся правилом игры), кавказские республики заключат мир на условиях статус-кво со всеми сторонами гражданской войны.",
   "generic_read_write", [("Кавказ свободен!", "add_war_support = 0.05", None)])
ev(35, "Восточная коалиция",
   "[ROOT.GetNameDefCap] создаёт Восточную коалицию — оборонительный союз против любой русской армии. Если восстала и Беларусь, белорусская Рада тоже входит в коалицию.\n\n"
   "До конца гражданской войны в России восставшие окраины не вступают ни в какие другие альянсы.",
   "generic_read_write", [("Вместе мы выстоим", "add_war_support = 0.05", None)])
ev(36, "Туркестанская коалиция",
   "Эмир Бухары, Алаш-Орда и туркестанские автономисты договорились воевать вместе: если русские армии двинутся на Ташкент, Бухару или Семипалатинск, союзники придут на помощь.\n\n"
   "До конца гражданской войны в России восставшие окраины не вступают ни в какие другие альянсы.",
   "generic_read_write", [("Туркестан — туркестанцам", "add_war_support = 0.05", None)])
ev(40, "Русские националисты просят помощи",
   "Национальный Союз Родзаевского поднял восстание против Республики и большевиков. Из Ростова приходят просьбы о винтовках, пушках и добровольцах: «Мы сражаемся с тем же врагом, что и вы».",
   "spain_civil_war_volunteers_02",
   [("Послать снаряжение и добровольцев", """send_equipment = { equipment = infantry_equipment amount = 3000 target = RSG }
send_equipment = { equipment = artillery_equipment amount = 150 target = RSG }
RSG = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
RSG = { country_event = { id = rus_cw2.41 days = 5 } }""", 90),
    ("Это не наша война", None, 10)])
ev(41, "Иностранные добровольцы",
   "В Ростов прибыли добровольцы и эшелоны с оружием из [FROM.GetNameDef]. Офицеры легиона уже рвутся на фронт.",
   "spain_civil_war_volunteers_02",
   [("Благодарим союзников!", """rus_cw2_legion_template = yes
if = {
	limit = { owns_state = 218 }
	218 = { """ + unit("Inostranny legion", 2, 0.3) + """ }
}
else = {
	capital_scope = { """ + unit("Inostranny legion", 2, 0.3) + """ }
}
add_opinion_modifier = { target = FROM modifier = rus_ideological_friend }""", None)])
ev(50, "Судьба Приморья",
   "Гражданская война в России окончена. Новое правительство в Москве требует вывести японские войска с Дальнего Востока и вернуть тихоокеанское побережье. Генштаб считает, что держать хунту в Приморье дорого, но флот не хочет уходить из Владивостока.\n\n"
   "Северный Сахалин с его нефтью Япония оставит себе в любом случае.",
   "generic_read_write",
   [("Вернуть побережье России", "rus_cw2_jap_return = yes", "base = 0\n\t\t\tmodifier = { add = 100 has_country_flag = rus_jap_will_return }"),
    ("Хунта остаётся в Приморье", f"FROM = {{ country_event = {{ id = {NS}.52 days = 1 }} }}", "base = 0\n\t\t\tmodifier = { add = 100 NOT = { has_country_flag = rus_jap_will_return } }")])
ev(51, "Приморье возвращено",
   "Японские войска уходят из Владивостока, Хабаровска и Николаевска. Над портом снова поднят русский флаг. Только Северный Сахалин остался у Японии.",
   "generic_read_write", [("Владивосток — наш!", "add_stability = 0.05\nadd_war_support = 0.05", None)])
ev(52, "Токио отказал",
   "Япония не собирается уходить из Приморья: военная администрация остаётся во Владивостоке под защитой японских штыков.",
   "generic_read_write", [("Это ещё не конец", "add_war_support = 0.05", None)])
ev(55, "Переговоры с Токио",
   "Война окончена, но японские войска стоят во Владивостоке. В Токио готовы обсуждать вывод войск, однако ждут уступок: концессий на сибирские ресурсы, заказов для японских фабрик и политических гарантий.\n\n"
   "Шанс, что Япония вернёт побережье, — §Y[?rus_jap_chance|0]%§!. Уступки повысят его.",
   "generic_read_write", [("Начать переговоры", None, None)])
ev(60, "Объединение с Республикой",
   "В Москве восстановлены выборы и созвана Дума. Республика предлагает Дальнему Востоку мирно воссоединиться с Россией: Владивосток получит место в Думе, а Свободная Россия выполнила свою задачу.",
   "generic_read_write",
   [("Воссоединиться с Россией", f"SOV = {{ annex_country = {{ target = ROOT transfer_troops = yes }} country_event = {{ id = {NS}.62 days = 1 }} }}", 100),
    ("Сохранить независимость", "add_political_power = 50", 0)])
ev(61, "Дальний Восток воссоединяется",
   "Дальревком, союзник Советской России в войне, объявил о вхождении Дальнего Востока в состав Советской республики. От Балтики до Тихого океана — снова одна страна.",
   "generic_read_write", [("Привет Владивостоку!", "annex_country = { target = FER transfer_troops = yes }\nadd_stability = 0.05", None)])
ev(80, "Москва предлагает союз",
   "Хунта Деникина пала, в Москве снова Дума и свободные выборы. Республика предлагает нам вернуться в Российскую Федерацию на правах широкой автономии: своя конституция, свой язык, своё правительство — и общая армия против любого врага.\n\n"
   "Пока правили генералы, никто на Кавказе не верил Москве. Поверим ли теперь?",
   "generic_read_write",
   [("Вернуться в Федерацию", "SOV = { annex_country = { target = ROOT transfer_troops = yes } country_event = { id = rus_cw2.81 days = 1 } }",
     "base = 35\n\t\t\tmodifier = { factor = 2 SOV = { has_country_flag = rus_federal_law } }\n\t\t\tmodifier = { factor = 0 has_government = communism }\n\t\t\tmodifier = { factor = 0 has_country_flag = rus_geo_federation }"),
    ("Остаться независимыми", "SOV = { country_event = { id = rus_cw2.82 days = 1 } }", 65)])
ev(81, "Кавказ возвращается",
   "[FROM.GetNameDefCap] возвращается в Российскую Федерацию на правах автономии. В Тифлисе, Ереване и Баку снова поднят триколор — рядом с национальным флагом.",
   "generic_read_write", [("Добро пожаловать домой", "add_stability = 0.05\nadd_political_power = 50", None)])
ev(82, "Кавказ отказался",
   "[FROM.GetNameDefCap] отказывается возвращаться в Россию: слишком свежа память о войне и о генеральской хунте.",
   "generic_read_write", [("Это их право", "add_political_power = 25", None)])
ev(90, "Вторая гражданская война в России",
   "Из Москвы приходят тревожные телеграммы. Российская Демократическая Федеративная Республика раскололась: генерал Деникин разогнал Государственный совет и правит вместе с генералом Корниловым, на Урале и в Сибири Троцкий провозгласил Советскую Россию, на юге чернорубашечники Родзаевского создали Российское государство, а во Владивостоке собралось Дальневосточное правительство Свободной России.\n\n"
   "Украина, Кавказ и Туркестан готовятся объявить независимость. Двадцать лет спустя Россия снова в огне.",
   "rus_second_civil_war", [("Россия снова в огне", None, None)])
ev(91, "Тува входит в Монголию",
   "Россия охвачена гражданской войной, и Москве больше не до Центральной Азии. Улан-Батор и Кызыл объявили о воссоединении: Тувинская Народная Республика входит в состав Монголии. Обе страны вышли из Союза свободных народов — у России сейчас нет сил их защищать.",
   "generic_read_write", [("Все монголы — вместе", "add_stability = 0.05\nadd_political_power = 50", None)])
ev(62, "Россия снова едина",
   "Депутаты от Сибири и Дальнего Востока приехали в Москву. Дальневосточное правительство Свободной России сложило полномочия: Россия снова едина от Балтики до Тихого океана.",
   "generic_read_write", [("Да здравствует Республика!", "add_stability = 0.05\nadd_political_power = 50", None)])
SEN = [("monarchists", "Союз русского народа", "Монархисты взяли большинство: Сенат будет послушным эхом престола.", 40),
       ("octobrists", "Октябристы", "Умеренные промышленники и земцы получили большинство: Сенат займётся хозяйством.", 25),
       ("national_union", "Национальный Союз", "Чернорубашечники прошли в Сенат: государь сделал ставку на силу.", 25),
       ("progressists", "Прогрессисты", "Профессора и инженеры в Сенате: государь доверился образованным людям.", 10)]
ev(70, "Выборы в Правительствующий Сенат",
   "Губернаторы получили списки, полиция — указания, газеты — темники. Формально выборы в Правительствующий Сенат свободны, но всем известно: решение примет §Yгосударь§!. Его Величество должен назвать, какая партия получит большинство.",
   "royal_parade",
   [(f"Большинство — {n}", f"rus_cw2_clear_senate = yes\nadd_ideas = rus_senate_{k}\nset_country_flag = {{ flag = rus_senate_elected days = 700 }}", ai) for k, n, _, ai in SEN])
w("events/RUS_cw2.txt", f"add_namespace = {NS}\n\n" + "\n".join(EV))

# =====================================================================
# Решения
# =====================================================================
CATS = {
 "rus_fer_category": ("original_tag = FER", "has_country_flag = rus_fer_free\n\t\tNOT = { has_country_flag = rus_fer_elections_done }", "Временная дума",
                      "До освобождения России Дальним Востоком правит Временная дума. Через три месяца после начала войны пройдут выборы."),
 "rus_jap_talks_category": ("original_tag = SOV", "has_country_flag = rus_jap_talks_open\n\t\tcountry_exists = VLA", "Переговоры с Японией",
                            "Япония держит военную администрацию в Приморье. Шанс, что Токио вернёт побережье: §Y[?rus_jap_chance|0]%§!. Уступки действуют §Y365 дней§!."),
 "rus_senate_category": ("original_tag = SOV", "has_country_flag = rus_facade_democracy", "Правительствующий Сенат",
                         "Сенат заменил Думу и Государственный совет. Выборы проходят раз в два года, но победителя назначает государь."),
 "rus_soviet_category": ("original_tag = SOV", "has_country_flag = rus_red_rebels", "Советское строительство",
                         "Советская власть меняет облик страны: новые имена городов и новая столица."),
}
cat = ""
for k, (al, vis, n, d) in CATS.items():
    cat += f"{k} = {{\n\ticon = generic_political_actions\n\tallowed = {{ {al} }}\n\tvisible = {{\n\t\t{vis}\n\t}}\n\tpriority = 99\n}}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/decisions/categories/RUS_cw2_categories.txt", cat)
D = []
def dec(cat_, did, name, desc, icon, cost, eff, avail="always = yes", vis=None, reen=None, ai="factor = 5"):
    L[did] = name; L[did + "_desc"] = desc
    s = f"\t{did} = {{\n\t\ticon = {icon}\n\t\tcost = {cost}\n"
    if reen: s += f"\t\tdays_re_enable = {reen}\n"
    if vis: s += f"\t\tvisible = {{\n\t\t\t{vis}\n\t\t}}\n"
    s += f"\t\tavailable = {{\n\t\t\t{avail}\n\t\t}}\n\t\tcomplete_effect = {{\n\t\t\t{eff}\n\t\t}}\n\t\tai_will_do = {{ {ai} }}\n\t}}\n"
    D.append((cat_, s))
dec("rus_fer_category", "rus_fer_hold_elections", "Выборы на Дальнем Востоке", "Временная дума уступает место избранному правительству.",
    "generic_political_rally", 0, f"set_country_flag = rus_fer_elections_done\n\t\t\tcountry_event = {{ id = {NS}.11 }}",
    avail="custom_trigger_tooltip = {\n\t\t\t\ttooltip = rus_fer_elections_ready_tt\n\t\t\t\thas_country_flag = rus_fer_elections_ready\n\t\t\t}", ai="factor = 10")
L["rus_fer_elections_ready_tt"] = "Прошло три месяца с начала гражданской войны"
TALK = [("resources", "Концессии на ресурсы", "Японские компании получат право добывать уголь, лес и золото Сибири.", "generic_industry", 0,
         "add_timed_idea = { idea = rus_jap_resource_concession days = 365 }\n\t\t\tJAP = { add_timed_idea = { idea = rus_jap_concession_gain days = 365 } }", 15),
        ("factories", "Заказы японским фабрикам", "Наши заводы будут выполнять японские заказы.", "generic_construction", 0,
         "add_timed_idea = { idea = rus_jap_factory_concession days = 365 }\n\t\t\tJAP = { add_timed_idea = { idea = rus_jap_concession_gain days = 365 } }", 15),
        ("politics", "Политические гарантии", "Москва обещает не вмешиваться в дела Маньчжурии и Кореи.", "generic_political_discourse", 150,
         "JAP = { add_political_power = 100 }", 20)]
for k, n, d, icon, cost, eff, plus in TALK:
    did = f"rus_jap_concede_{k}"
    L[did + "_tt"] = f"Шанс возврата побережья: §G+{plus}%§!"
    dec("rus_jap_talks_category", did, n, d, icon, cost,
        f"set_country_flag = {did}\n\t\t\tadd_to_variable = {{ rus_jap_chance = {plus} }}\n\t\t\tcustom_effect_tooltip = {did}_tt\n\t\t\t{eff}",
        vis=f"NOT = {{ has_country_flag = {did} }}", ai="factor = 3")
dec("rus_jap_talks_category", "rus_jap_conclude", "Завершить переговоры", "Отправить в Токио окончательное предложение.",
    "generic_political_discourse", 0, "clr_country_flag = rus_jap_talks_open\n\t\t\tcustom_effect_tooltip = rus_jap_conclude_tt\n\t\t\trus_cw2_jap_roll = yes",
    ai="factor = 1\n\t\tmodifier = { factor = 10 check_variable = { rus_jap_chance > 79 } }")
L["rus_jap_conclude_tt"] = "Япония решит судьбу Приморья. Шанс возврата: §Y[?rus_jap_chance|0]%§!"
dec("rus_senate_category", "rus_senate_elections", "Выборы в Сенат", "Губернаторы получат списки, а государь назовёт победителя.",
    "generic_political_rally", 50, f"country_event = {{ id = {NS}.70 }}", avail="NOT = { has_country_flag = rus_senate_elected }", ai="factor = 3")
dec("rus_soviet_category", "rus_red_rename_cities", "Переименовать города", "Царицын станет Толстойградом, Екатеринбург — Свердловском, Симбирск — Ульяновском. Новые имена получат все крупные города в наших землях.",
    "generic_political_discourse", 25, "rus_cw2_rename_cities = yes\n\t\t\tadd_political_power = 10", avail=CAN_RENAME, vis=CAN_RENAME, reen=60)
dec("rus_soviet_category", "rus_red_capital_moscow", "Перенести столицу в Москву", "Москва — сердце России. Советское правительство переезжает в Кремль.",
    "generic_construction", 50, "set_capital = { state = 219 }\n\t\t\tadd_stability = 0.05\n\t\t\tadd_political_power = 50",
    avail="owns_state = 219\n\t\t\tcontrols_state = 219", vis="NOT = { capital_scope = { state = 219 } }", ai="factor = 10")
CATS["rus_caucasus_front_category"] = ("OR = { original_tag = SOV original_tag = RSG original_tag = FER original_tag = GEO original_tag = ARM original_tag = AZR }",
    "has_global_flag = rus_caucasus_war\n\t\tNOT = { has_global_flag = rus_caucasus_peace }", "Кавказский фронт",
    "Грузия, Армения и Азербайджан воюют за независимость. Когда истечёт срок, кавказские республики заключат мир на условиях статус-кво со всеми сторонами гражданской войны в России.")
L["rus_caucasus_deadline"] = "Мир на Кавказе"
L["rus_caucasus_deadline_desc"] = "Если до конца срока Кавказ не будет побеждён, Грузия, Армения и Азербайджан заключат белый мир со всеми сторонами гражданской войны."
L["rus_caucasus_deadline_tt"] = "Мир наступит, когда истечёт срок"
D.append(("rus_caucasus_front_category", """	rus_caucasus_deadline = {
		icon = generic_prepare_civil_war
		allowed = { OR = { original_tag = SOV original_tag = RSG original_tag = FER original_tag = GEO original_tag = ARM original_tag = AZR } }
		activation = {
			has_global_flag = rus_caucasus_war
			NOT = { has_global_flag = rus_caucasus_peace }
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = rus_caucasus_deadline_tt
				always = no
			}
		}
		cancel_trigger = { has_global_flag = rus_caucasus_peace }
		is_good = no
		fire_only_once = yes
		days_mission_timeout = 150
		timeout_effect = {
			rus_cw2_caucasus_peace = yes
		}
		ai_will_do = { factor = 0 }
	}
"""))
CATS["rus_caucasus_return_category"] = ("original_tag = SOV",
    "tag = SOV\n\t\tany_country = {\n\t\t\tOR = { tag = GEO tag = ARM tag = AZR }\n\t\t\texists = yes\n\t\t}", "Возвращение Кавказа",
    "Кавказские республики могут вернуться в Федерацию добровольно — но не пока Россией правит военная хунта.")
L["rus_no_junta_tt"] = "В Москве нет военной хунты: Деникин отдал власть, выборы восстановлены"
for t, n in (("GEO", "Грузию"), ("ARM", "Армению"), ("AZR", "Азербайджан")):
    dec("rus_caucasus_return_category", f"rus_invite_{t.lower()}", f"Пригласить {n} в Федерацию", "Широкая автономия, своя конституция и общая армия.",
        "generic_political_discourse", 75, f"{t} = {{ country_event = {{ id = {NS}.80 days = 1 }} }}",
        avail=f"custom_trigger_tooltip = {{\n\t\t\t\ttooltip = rus_no_junta_tt\n\t\t\t\tNOT = {{ has_country_flag = rus_denikin_regime }}\n\t\t\t\tNOT = {{ has_idea = rus_denikin_kornilov_diarchy }}\n\t\t\t}}\n\t\t\tNOT = {{ has_war_with = {t} }}\n\t\t\t{t} = {{ NOT = {{ has_government = communism }} }}",
        vis=f"country_exists = {t}", reen=180, ai="factor = 2")
cat = ""
for k, (al, vis, n, d) in CATS.items():
    cat += f"{k} = {{\n\ticon = generic_political_actions\n\tallowed = {{ {al} }}\n\tvisible = {{\n\t\t{vis}\n\t}}\n\tpriority = 99\n}}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/decisions/categories/RUS_cw2_categories.txt", cat)
dout = ""
for c in CATS:
    dout += f"{c} = {{\n" + "".join(s for c_, s in D if c_ == c) + "}\n"
w("common/decisions/RUS_cw2_decisions.txt", dout)

# =====================================================================
# Идеи
# =====================================================================
IDEAS = {
 "rus_denikin_kornilov_diarchy": ("SOV", "rus_denikin_regime", "Диархия Деникина — Корнилова",
     "Страной правят двое: Деникин — Верховный правитель, Корнилов — Верховный главнокомандующий. Армия получила твёрдую руку, но генералы спорят обо всём, кроме ненависти к красным и чёрным.",
     [("army_org_factor", 0.05), ("command_power_gain_mult", 0.15), ("max_planning_factor", 0.05), ("conscription_factor", 0.05), ("political_power_gain", -0.10), ("stability_factor", -0.03)]),
 "rus_fer_provisional_duma_idea": ("FER", "rus_federal_state", "Временная дума", "Депутаты Думы от Сибири и Дальнего Востока правят до выборов.",
     [("stability_factor", 0.05), ("war_support_factor", 0.05)]),
 "rus_rs_okhrana_idea": ("SOV", "rus_denikin_regime", "Охранное отделение", "Жандармы и охранка снова следят за каждым.",
     [("stability_factor", 0.10), ("political_power_gain", 0.10), ("drift_defence_factor", 0.25)]),
 "rus_rs_facade_democracy_idea": ("SOV", "rus_ministerial_leapfrog", "Фасадная демократия", "Сенат избирается, но списки утверждает государь.",
     [("stability_factor", 0.05), ("political_power_gain", 0.05), ("democratic_drift", 0.02)]),
 "rus_senate_monarchists": ("SOV", "rus_patriot_national_power", "Сенат: Союз русского народа", "Послушный Сенат одобряет любой указ.",
     [("stability_factor", 0.05), ("political_power_gain", 0.10)]),
 "rus_senate_octobrists": ("SOV", "rus_kadet_modern_state", "Сенат: октябристы", "Промышленники в Сенате заботятся о хозяйстве.",
     [("production_speed_industrial_complex_factor", 0.10), ("consumer_goods_factor", -0.03)]),
 "rus_senate_national_union": ("SOV", "rus_black_legion_idea", "Сенат: Национальный Союз", "Чернорубашечники в Сенате требуют силы.",
     [("war_support_factor", 0.10), ("conscription_factor", 0.10)]),
 "rus_senate_progressists": ("SOV", "rus_economic_giant", "Сенат: прогрессисты", "Профессора и инженеры в Сенате.",
     [("research_speed_factor", 0.05), ("stability_factor", 0.02)]),
 "rus_jap_resource_concession": ("SOV", "rus_foreign_concessions", "Японские концессии", "Японские компании добывают сибирские ресурсы.",
     [("local_resources_factor", -0.15)]),
 "rus_jap_factory_concession": ("SOV", "rus_foreign_concessions", "Японские заказы", "Наши фабрики работают на японские заказы.",
     [("industrial_capacity_factory", -0.10)]),
 "rus_republic_army_disarray": ("SOV", "rus_denikin_regime", "Разброд в армии",
     "Половина офицеров перебежала к красным или чёрным, полки не верят приказам из Петрограда. Нужен год, чтобы армия Республики снова стала армией.",
     [("army_attack_factor", -0.15), ("army_defence_factor", -0.10), ("army_morale_factor", -0.10), ("army_org_factor", -0.10)]),
 "rus_jap_concession_gain": ("JAP", "rus_foreign_concessions", "Русские концессии", "Японские компании работают в Сибири.",
     [("local_resources_factor", 0.05), ("industrial_capacity_factory", 0.03)]),
}
ib = "ideas = {\n\tcountry = {\n"
for k, (tag, pic, n, d, mods) in IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tallowed = {{ original_tag = {tag} }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/ideas/RUS_cw2_ideas.txt", ib + "\t}\n}\n")

# =====================================================================
# Фракции
# =====================================================================
w("common/factions/templates/RUS_cw2_factions.txt", """# Фракции второй гражданской войны (генерируется tools/cw2.py)
faction_template_rus_comintern = {
	name = RUS_faction_comintern
	manifest = faction_manifest_spread_of_communism
	icon = GFX_faction_logo_comintern
	goals = {
		faction_goal_a_large_faction
		faction_goal_defeat_of_fascism
	}
	default_rules = {
		joining_rule_communist_only
		change_leader_rule_never
		faction_peace_rule_puppeting_focus
		war_declaration_rule_faction_leader_only
	}
}

faction_template_rus_caucasus = {
	name = RUS_faction_caucasus
	manifest = faction_manifest_defense_of_democracy
	icon = GFX_faction_logo_generic_democratic
	goals = {
		faction_goal_a_large_faction
		faction_goal_defeat_of_fascism
	}
	default_rules = {
		joining_rule_rus_caucasus_only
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

faction_template_rus_ukr_blr = {
	name = RUS_faction_ukr_blr
	manifest = faction_manifest_protector_of_peace
	icon = GFX_faction_logo_generic
	goals = {
		faction_goal_guardians_of_peace
		faction_goal_a_large_faction
	}
	default_rules = {
		joining_rule_rus_east_only
		change_leader_rule_never
		faction_peace_rule_liberation_focus
		government_in_exile_allowed
		war_declaration_rule_faction_leader_only
	}
}
""")
L["RUS_faction_caucasus"] = "Кавказская коалиция"
L["RUS_faction_ukr_blr"] = "Восточная коалиция"
L["RUS_faction_central_asia"] = "Туркестанская коалиция"
w("common/factions/templates/RUS_cw2_factions_ca.txt", """# Туркестанская коалиция (генерируется tools/cw2.py)
faction_template_rus_central_asia = {
	name = RUS_faction_central_asia
	manifest = faction_manifest_protector_of_peace
	icon = GFX_faction_logo_generic
	goals = {
		faction_goal_guardians_of_peace
		faction_goal_a_large_faction
	}
	default_rules = {
		joining_rule_rus_turkestan_only
		change_leader_rule_never
		faction_peace_rule_liberation_focus
		government_in_exile_allowed
		war_declaration_rule_faction_leader_only
	}
}
""")
RULES = {"joining_rule_rus_caucasus_only": (["GEO", "ARM", "AZR"], "Только Кавказ", "Вступить могут только Грузия, Армения и Азербайджан."),
         "joining_rule_rus_east_only": (["UKR", "BLR"], "Только Украина и Беларусь", "Вступить могут только Украина и Беларусь."),
         "joining_rule_rus_turkestan_only": (["BUK", "KAZ", "UZB"], "Только Туркестан", "Вступить могут только Бухара, Алаш-Орда и Туркестан.")}
rr = "# Правила вступления в коалиции окраин (генерируется tools/cw2.py)\n"
for k, (tags, n, d) in RULES.items():
    rr += (f"{k} = {{\n\ttype = joining_rules\n\tvisible = {{ always = yes }}\n\tavailable = {{ always = yes }}\n"
           f"\ttrigger = {{\n\t\tOR = {{ " + " ".join(f"original_tag = {t}" for t in tags) + " }\n\t}\n}\n\n")
    L[k] = n; L[k + "_desc"] = d
w("common/factions/rules/RUS_cw2_joining_rules.txt", rr)
# новые правила должны входить в группу правил, иначе их не видно в интерфейсе фракции: копия ванильного файла групп с добавкой
V = sys.argv[2] if len(sys.argv) > 2 else None
if V and os.path.exists(f"{V}/common/factions/rules/groups/rule_groups.txt"):
    g = open(f"{V}/common/factions/rules/groups/rule_groups.txt", encoding="utf-8-sig").read()
    a = "rule_group_geographical = {\n"
    i = g.index("rules = {\n", g.index(a)) + len("rules = {\n")
    g = g[:i] + "".join(f"\t\t{k}\n" for k in RULES) + g[i:]
    w("common/factions/rules/groups/rule_groups.txt", g)

# =====================================================================
# Персонажи (портреты подставляет tools/kr_portraits.py)
# =====================================================================
CH = [  # id, имя, идеология, роли
 ("RUS_fer_provisional_duma", "Временная дума", "liberalism"),
 ("RUS_vasily_boldyrev", "Василий Болдырев", "liberalism"),
 ("RUS_fer_dalrevkom", "Дальревком", "marxism"),
 ("VLA_RUS_umezu_yoshijiro", "Умэдзу Ёсидзиро", "despotism"),
 ("UKR_RUS_pavlo_skoropadsky", "Павел Скоропадский", "despotism"),
 ("GEO_RUS_noe_zhordania", "Ной Жордания", "socialism"),
 ("ARM_RUS_hovhannes_kajaznuni", "Ованес Качазнуни", "socialism"),
 ("AZR_RUS_mahammad_amin_rasulzade", "Мамед Эмин Расулзаде", "liberalism"),
 ("BUK_RUS_alim_khan", "Сеид Алим-хан", "despotism"),
]
cs = "characters = {\n"
for cid, n, ide in CH:
    cs += (f"\t{cid} = {{\n\t\tname = {cid}\n\t\tportraits = {{\n\t\t\tcivilian = {{\n\t\t\t\tlarge = \"gfx/leaders/RUS/{cid}.dds\"\n"
           f"\t\t\t\tsmall = \"gfx/leaders/RUS/small/{cid}.dds\"\n\t\t\t}}\n\t\t}}\n"
           f"\t\tcountry_leader = {{\n\t\t\tideology = {ide}\n\t\t\texpire = \"1965.1.1.1\"\n\t\t\tid = -1\n\t\t}}\n\t}}\n")
    L[cid] = n
cs += """	RUS_lavr_kornilov = {
		name = RUS_lavr_kornilov
		portraits = {
			army = {
				large = "gfx/leaders/RUS/RUS_lavr_kornilov.dds"
				small = "gfx/leaders/RUS/small/RUS_lavr_kornilov.dds"
			}
		}
		field_marshal = {
			traits = { old_guard harsh_leader }
			skill = 4
			attack_skill = 4
			defense_skill = 3
			planning_skill = 3
			logistics_skill = 2
		}
		advisor = {
			slot = army_chief
			idea_token = RUS_lavr_kornilov_army_chief
			cost = 100
			allowed = { OR = { original_tag = SOV original_tag = RSG } }
			traits = { army_chief_offensive_2 }
			ai_will_do = { base = 1 }
		}
	}
"""
L["RUS_lavr_kornilov"] = "Лавр Корнилов"
w("common/characters/RUS_cw2_characters.txt", cs + "}\n")

L.update({
 "FER_duma_party": "Временная дума", "FER_duma_party_long": "Временная дума Дальнего Востока",
 "FER_east_kadets": "Восточные кадеты", "FER_east_kadets_long": "Восточная партия народной свободы",
 "UKR_hetman_party": "Гетманцы", "UKR_hetman_party_long": "Украинский союз хлеборобов-государственников",
})

# =====================================================================
# Косметические теги и флаги
# =====================================================================
COS = {  # ключ: (название, полное, прилагательное, цвет)
 "RUS_FREE_RUSSIA": ("Дальневосточная Россия", "Дальневосточное Правительство Свободной России", "дальневосточный", (46, 120, 92)),
 "RUS_PRIMORYE_JUNTA": ("Приморье", "Приморская военная администрация", "приморский", (196, 150, 150)),
 "RUS_UKR_HETMANATE": ("Украинская Держава", "Украинская Держава", "украинский", (70, 110, 190)),
 "RUS_BUKHARA_EMIRATE": ("Бухарский эмират", "Бухарский эмират", "бухарский", (40, 120, 70)),
}
CP = f"{M}/common/countries/cosmetic.txt"
c = open(CP, encoding="utf-8-sig").read()
c = re.sub(r"\n# --- РДФР: переработка гражданской войны ---\n.*?# --- конец ---\n", "\n", c, flags=re.S)
c = c.rstrip() + "\n\n# --- РДФР: переработка гражданской войны ---\n"
for k, (n, dn, adj, col) in COS.items():
    c += f"{k} = {{\n\tcolor = rgb {{ {col[0]} {col[1]} {col[2]} }}\n\tcolor_ui = rgb {{ {min(255, col[0] + 50)} {min(255, col[1] + 50)} {min(255, col[2] + 50)} }}\n}}\n"
    for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
        L[k + ide] = n; L[k + ide + "_DEF"] = dn; L[k + ide + "_ADJ"] = adj
c += "# --- конец ---\n"
open(CP, "w", encoding="utf-8").write(c)
def tricolor(d, x0, y0, x1, y1):
    for i, col in enumerate(((250, 250, 250), (0, 57, 166), (213, 43, 30))):
        d.rectangle([x0, y0 + (y1 - y0) * i / 3, x1, y0 + (y1 - y0) * (i + 1) / 3], fill=col + (255,))
def f_free(W, H):   # сибирский бело-зелёный флаг с российским триколором в крыже
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H / 2], fill=(250, 250, 250, 255)); d.rectangle([0, H / 2, W, H], fill=(30, 120, 60, 255))
    tricolor(d, 0, 0, W * 0.4, H * 0.5); return im
def f_junta(W, H):
    im = Image.new("RGBA", (W, H), (250, 250, 250, 255)); d = ImageDraw.Draw(im)
    d.ellipse([W * 0.36, H * 0.22, W * 0.64, H * 0.78], fill=(190, 0, 40, 255))
    d.rectangle([0, H * 0.86, W, H], fill=(0, 57, 166, 255)); return im
def f_ukr(W, H):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H / 2], fill=(0, 87, 183, 255)); d.rectangle([0, H / 2, W, H], fill=(255, 215, 0, 255)); return im
def f_buk(W, H):
    im = Image.new("RGBA", (W, H), (30, 110, 60, 255)); d = ImageDraw.Draw(im)
    d.ellipse([W * 0.32, H * 0.2, W * 0.62, H * 0.8], fill=(245, 210, 60, 255))
    d.ellipse([W * 0.39, H * 0.2, W * 0.67, H * 0.75], fill=(30, 110, 60, 255)); return im
FL = {"RUS_FREE_RUSSIA": f_free, "RUS_PRIMORYE_JUNTA": f_junta, "RUS_UKR_HETMANATE": f_ukr, "RUS_BUKHARA_EMIRATE": f_buk}
for sub, (fw, fh) in {"": (82, 52), "medium": (41, 26), "small": (10, 7)}.items():
    dd = os.path.join(M, "gfx/flags", sub); os.makedirs(dd, exist_ok=True)
    for k, f in FL.items():
        im = f(82, 52)
        if sub: im = im.resize((fw, fh), Image.LANCZOS)
        for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
            im.save(os.path.join(dd, k + ide + ".tga"))

# =====================================================================
# Привязки к существующим файлам
# =====================================================================
EP = "events/RUS_civil_war.txt"
e = rd(EP)
# национальные восстания — только в землях Республики: восток Украины и Кавказ Российского государства не отпадают
e = e.replace("limit = { rus_is_russian_gov = yes }\n\t\t\trus_national_uprisings = yes", "limit = { tag = SOV }\n\t\t\trus_national_uprisings = yes")
# Кавказ восстаёт против Российского государства (раньше остальных окраин, чтобы успела сложиться коалиция);
# событие о восстании получает и Российское государство — с выбором «играть за Грузию»
a = "\t\tevery_country = {\n\t\t\tlimit = { tag = SOV }\n\t\t\trus_national_uprisings = yes"
if "rus_caucasus_uprisings" not in e:
    e = e.replace(a, "\t\tif = {\n\t\t\tlimit = { country_exists = RSG }\n\t\t\tRSG = { rus_caucasus_uprisings = yes }\n\t\t}\n" + a)
    a = "\t\tcountry_event = { id = rus_civilwar.11 days = 1 }\n"
    e = e.replace(a, a + "\t\tif = {\n\t\t\tlimit = { country_exists = RSG }\n\t\t\tRSG = { country_event = { id = rus_civilwar.11 days = 1 } }\n\t\t}\n", 1)
for a in ("rus_denikin_takes_power = yes\n", "set_country_flag = rus_red_victory\n", "set_country_flag = rus_black_victory\n"):
    i = e.index(a) + len(a)
    if not e[i:].lstrip("\t").startswith("rus_cw2_after_victory"):
        e = e[:i] + "\t\trus_cw2_after_victory = yes\n" + e[i:]
open(f"{M}/{EP}", "w", encoding="utf-8").write(e)

SF = "common/national_focus/soviet.txt"
s = rd(SF)
i = s.index("\t\tid = RUS_restore_elections\n"); j = s.index("completion_reward = {\n", i) + len("completion_reward = {\n")
end = s.index("\n\t\t}\n", j)
if "rus_cw2_restore_elections" not in s[j:end]:
    s = s[:j] + "\t\t\trus_cw2_restore_elections = yes\n" + s[j:]
    open(f"{M}/{SF}", "w", encoding="utf-8").write(s)

src = "/home/user/michailtallonov-maker/kaiserreich-hoi4/gfx/event_pictures/Europe/Russia/GFX_report_event_RUS_army_1.png"
os.makedirs(f"{M}/gfx/event_pictures", exist_ok=True)
Image.open(src).convert("RGBA").resize((210, 176), Image.LANCZOS).save(f"{M}/gfx/event_pictures/rus_second_civil_war.dds")
w("interface/RUS_cw2_event_pictures.gfx", """spriteTypes = {
	spriteType = {
		name = "GFX_report_event_rus_second_civil_war"
		texturefile = "gfx/event_pictures/rus_second_civil_war.dds"
	}
}
""")

def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    LL = dict(L)
    if lang == "english": LL.update(LEN)
    w(f"localisation/{lang}/rus_cw2_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{esc(v)}"\n' for k, v in LL.items() if v is not None), bom=True)
print("cw2: fleets", len(FLEETS), "events", len(EV), "decisions", len(D), "loc", len(L))
