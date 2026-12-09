#!/usr/bin/env python3
"""Подготовка ко второй гражданской войне, красные партизаны, ополчение автономий.

* Фокус «Тени Октября» -> событие rus_cwprep.1: выбор стороны (Республика / Советская Россия /
  Российское государство). Запускается 200-дневный таймер (миссия rus_cw_countdown).
  Во время таймера: красная и чёрная агитация, раскол армии, за 20 дней — «Убийство Керенского»
  (rus_cwlore.90), за 5 дней — переворот Деникина. По таймеру — событие rus_civilwar.1.
* Фокусы подготовки выбранной стороны (5 по 30 дней) — tools/cwprep_focuses.json, ставит focus.py.
* Решения подготовки (как у Испании): переброска снаряжения, промышленная база вне карты
  (до 10 гражданских и 10 военных заводов), до 5 элитных дивизий (6 пехоты + 1 артиллерия,
  поддержка: конная разведка, артиллерия, инженеры). Всё копится в «банке» (переменные SOV)
  и передаётся выбранной стороне в день начала войны.
* Две другие стороны тоже готовятся: 40-дневные миссии «Левые/Правительство/Правые готовятся»
  (цепочка из 5 одноразовых миссий: по истечении появляется следующая), пропадают с началом войны; за каждый цикл сторона получает подкрепления.
* Если игрок выбрал красных или чёрных, в день начала войны его сразу переключает на эту страну.
* Красные партизаны: во время войны в Республике и Российском государстве каждые ~90 дней
  восстают 5–7 дивизий (4 пехотных батальона) в разных густонаселённых штатах.
* Восставшие автономии раз в год могут созвать местное ополчение.

Запуск после cwcores.py:  python3 -I tools/cwprep.py democratic_russia
"""
import sys, os, json

M = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
NS = "rus_cwprep"

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

L = {}
SIDES = {"republic": ("SOV", "Республика"), "red": ("event_target:rus_red_state", "Советская Россия"),
         "black": ("RSG", "Российское государство")}
EXISTS = {"republic": "always = yes", "red": "event_target:rus_red_state = { exists = yes }",
          "black": "country_exists = RSG"}
ELITE = "Gvardeiskaya diviziya"
PARTISAN = "Krasnye partizany"

def tpl_effect(name, flag, regs, support):
    r = "".join(f"\t\t\t\t{t} = {{ x = {x} y = {y} }}\n" for t, x, y in regs)
    s = "".join(f"\t\t\t\t{t} = {{ x = 0 y = {i} }}\n" for i, t in enumerate(support))
    sup = f"\t\t\tsupport = {{\n{s}\t\t\t}}\n" if support else ""
    return (f"\tif = {{\n\t\tlimit = {{ NOT = {{ has_country_flag = rus_tpl_{flag} }} }}\n\t\tset_country_flag = rus_tpl_{flag}\n"
            f"\t\tdivision_template = {{\n\t\t\tname = \"{name}\"\n\t\t\tregiments = {{\n{r}\t\t\t}}\n{sup}\t\t}}\n\t}}\n")

ELITE_REGS = [("infantry", x, y) for x in (0, 1) for y in (0, 1, 2)] + [("artillery_brigade", 2, 0)]
PART_REGS = [("infantry", x, y) for x in (0, 1) for y in (0, 1)]

def unit(tpl, exp, eqf=1.0, n=1, extra=""):
    return (f'create_unit = {{ division = "division_template = \\"{tpl}\\" start_experience_factor = {exp} '
            f'start_equipment_factor = {eqf}" owner = PREV count = {n}{extra} }}')

# ---------------------------------------------------------------------------
# «Банк» подготовки: что получит сторона в день начала войны
# ---------------------------------------------------------------------------
# переменная: (максимум ступеней, шаг, эффект на одну ступень в скоупе получателя)
BANK = [
    ("civ", 14, 1, "add_offsite_building = { type = industrial_complex level = 1 }"),
    ("mil", 14, 1, "add_offsite_building = { type = arms_factory level = 1 }"),
    ("elite", 8, 1, "rus_cwprep_elite_template = yes\n\t\t\tcapital_scope = { " + unit(ELITE, 0.75) + " }"),
    ("inf", 30, 1, "add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 1000 }"),
    ("art", 10, 1, "add_equipment_to_stockpile = { type = artillery_equipment_1 amount = 100 }"),
    ("mp", 30, 5, "add_manpower = 5000"),
    ("xp", 16, 5, "army_experience = 5"),
]

def give(target, t="\t"):
    out = ""
    for var, n, step, eff in BANK:
        for k in range(n):
            lim = k * step
            out += (f"{t}if = {{\n{t}\tlimit = {{ check_variable = {{ rus_prep_{var} > {lim} }} }}\n"
                    f"{t}\t{target} = {{\n{t}\t\t{eff.replace(chr(10), chr(10) + t + chr(9))}\n{t}\t}}\n{t}}}\n")
    return out

# подкрепления соперникам за каждый 40-дневный цикл их подготовки
RIVAL_EFF = ("rus_cwprep_elite_template = yes\n\t\t\tcapital_scope = { " + unit(ELITE, 0.6) + " }\n"
             "\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 1500 }\n\t\t\tadd_manpower = 10000")

def rival_give(side, t="\t"):
    tgt = SIDES[side][0]
    out = ""
    for k in range(6):
        out += (f"{t}if = {{\n{t}\tlimit = {{ check_variable = {{ rus_prep_rival_{side} > {k} }} {EXISTS[side]} }}\n"
                f"{t}\t{tgt} = {{\n{t}\t\t{RIVAL_EFF.replace(chr(10), chr(10) + t + chr(9))}\n{t}\t}}\n{t}}}\n")
    return out

eff = f"""# Генерируется tools/cwprep.py
rus_cwprep_elite_template = {{
{tpl_effect(ELITE, "cwprep_elite", ELITE_REGS, ["recon", "artillery", "engineer"])}}}
rus_cwprep_partisan_template = {{
{tpl_effect(PARTISAN, "cwprep_partisan", PART_REGS, [])}}}

# Выбор стороны в событии «Тени Октября» (скоуп: SOV)
rus_cwprep_begin = {{
	set_country_flag = rus_side_chosen
	set_country_flag = rus_cw_prep_active
	set_country_flag = rus_cw_countdown_start
	set_global_flag = rus_cw_prep_started
	mark_focus_tree_layout_dirty = yes
	country_event = {{ id = {NS}.2 days = 30 }}
	country_event = {{ id = {NS}.3 days = 60 }}
	country_event = {{ id = {NS}.4 days = 100 }}
	country_event = {{ id = {NS}.5 days = 140 }}
	country_event = {{ id = {NS}.6 days = 165 }}
	country_event = {{ id = rus_cwlore.90 days = 180 }}
	country_event = {{ id = {NS}.7 days = 195 }}
}}

# В день начала войны (скоуп: SOV, вызывается из rus_start_three_way_civil_war)
rus_cwprep_deliver = {{
	clr_country_flag = rus_cw_prep_active
	# банк — выбранной стороне
"""
for side in SIDES:
    eff += f"\tif = {{\n\t\tlimit = {{ has_country_flag = rus_side_{side} {EXISTS[side]} }}\n{give(SIDES[side][0], chr(9)*2)}\t}}\n"
eff += "\t# подготовка соперников\n"
for side in SIDES:
    eff += f"\tif = {{\n\t\tlimit = {{ NOT = {{ has_country_flag = rus_side_{side} }} }}\n{rival_give(side, chr(9)*2)}\t}}\n"
eff += f"""	# красные партизаны в тылу Республики и Российского государства
	country_event = {{ id = {NS}.20 days = 45 }}
	if = {{
		limit = {{ country_exists = RSG }}
		RSG = {{ country_event = {{ id = {NS}.20 days = 60 }} }}
	}}
	# игрок сразу переходит за выбранную сторону
	if = {{
		limit = {{
			is_ai = no
			has_country_flag = rus_side_red
			event_target:rus_red_state = {{ exists = yes }}
		}}
		event_target:rus_red_state = {{
			change_tag_from = ROOT
			country_event = {{ id = {NS}.10 }}
		}}
	}}
	else_if = {{
		limit = {{
			is_ai = no
			has_country_flag = rus_side_black
			country_exists = RSG
		}}
		RSG = {{
			change_tag_from = ROOT
			country_event = {{ id = {NS}.10 }}
		}}
	}}
}}
"""
w("common/scripted_effects/RUS_cwprep_effects.txt", eff)

# ---------------------------------------------------------------------------
# Решения подготовки и миссии-таймеры
# ---------------------------------------------------------------------------
PREP_VIS = "has_country_flag = rus_cw_prep_active\n\t\tNOT = { has_country_flag = rus_second_civil_war }"
dec = f"""# Генерируется tools/cwprep.py
rus_cwprep_category = {{
	# Таймер до гражданской войны
	rus_cw_countdown = {{
		icon = generic_civil_support
		allowed = {{ original_tag = SOV }}
		activation = {{ has_country_flag = rus_cw_countdown_start }}
		available = {{
			hidden_trigger = {{ always = no }}
		}}
		is_good = no
		fire_only_once = yes
		days_mission_timeout = 200
		timeout_effect = {{
			clr_country_flag = rus_cw_countdown_start
			country_event = rus_civilwar.1
		}}
	}}
"""
RIVAL_NAMES = {"red": "Левые готовятся", "republic": "Правительство готовится", "black": "Правые готовятся"}
RIVAL_ICON = {"red": "generic_ignite_civil_war", "republic": "generic_political_discourse", "black": "generic_prepare_civil_war"}
# Таймеры соперников: цепочка из 5 одноразовых миссий по 40 дней на сторону (k-я активируется, когда закончилась k-1-я).
# Не самоповторяющаяся миссия: повторная активация той же миссии в момент истечения роняла игру.
RIVAL_N = 5
for side in SIDES:
    for k in range(1, RIVAL_N + 1):
        dec += f"""	rus_cwprep_rival_{side}_{k} = {{
		priority = 10
		icon = {RIVAL_ICON[side]}
		allowed = {{ original_tag = SOV }}
		visible = {{
			NOT = {{ has_country_flag = rus_side_{side} }}
		}}
		activation = {{
			has_country_flag = rus_cw_prep_active
			NOT = {{ has_country_flag = rus_side_{side} }}
			NOT = {{ has_country_flag = rus_second_civil_war }}
			check_variable = {{ rus_prep_rival_{side} = {k - 1} }}
		}}
		available = {{
			hidden_trigger = {{ always = no }}
		}}
		is_good = no
		fire_only_once = yes
		days_mission_timeout = 40
		cancel_trigger = {{ has_country_flag = rus_second_civil_war }}
		timeout_effect = {{
			custom_effect_tooltip = rus_cwprep_rival_{side}_tt
			add_to_variable = {{ rus_prep_rival_{side} = 1 }}
		}}
	}}
"""
        L[f"rus_cwprep_rival_{side}_{k}"] = RIVAL_NAMES[side]
        L[f"rus_cwprep_rival_{side}_{k}_desc"] = (f"{SIDES[side][1]} тоже готовится к войне. Каждые §Y40 дней§! подготовки дают этой стороне "
                                                  "в начале войны §Rэлитную дивизию, 1500 винтовок и 10 тыс. человек§!.")
    L[f"rus_cwprep_rival_{side}_tt"] = f"§R{SIDES[side][1]}§! получит в начале войны элитную дивизию, 1500 винтовок и 10 тыс. человек."

dec += f"""
	# Переброска снаряжения (не нужна Республике: склады и так её)
	rus_cwprep_transfer_equipment = {{
		icon = generic_army_support
		allowed = {{ original_tag = SOV }}
		visible = {{
			{PREP_VIS}
			NOT = {{ has_country_flag = rus_side_republic }}
		}}
		available = {{
			has_equipment = {{ infantry_equipment > 1999 }}
			check_variable = {{ rus_prep_inf < 30 }}
		}}
		cost = 15
		days_re_enable = 7
		complete_effect = {{
			add_equipment_to_stockpile = {{ type = infantry_equipment_1 amount = -2000 }}
			add_to_variable = {{ rus_prep_inf = 2 }}
			custom_effect_tooltip = rus_cwprep_transfer_equipment_tt
		}}
		ai_will_do = {{ factor = 0 }}
	}}
	# Промышленная база вне карты
	rus_cwprep_civ_base = {{
		icon = generic_construction
		allowed = {{ original_tag = SOV }}
		visible = {{ {PREP_VIS} }}
		available = {{ check_variable = {{ rus_prep_civ_dec < 10 }} }}
		cost = 30
		days_re_enable = 10
		complete_effect = {{
			add_to_variable = {{ rus_prep_civ_dec = 1 }}
			add_to_variable = {{ rus_prep_civ = 1 }}
			custom_effect_tooltip = rus_cwprep_civ_base_tt
		}}
		ai_will_do = {{ factor = 3 }}
	}}
	rus_cwprep_mil_base = {{
		icon = generic_industry
		allowed = {{ original_tag = SOV }}
		visible = {{ {PREP_VIS} }}
		available = {{ check_variable = {{ rus_prep_mil_dec < 10 }} }}
		cost = 30
		days_re_enable = 10
		complete_effect = {{
			add_to_variable = {{ rus_prep_mil_dec = 1 }}
			add_to_variable = {{ rus_prep_mil = 1 }}
			custom_effect_tooltip = rus_cwprep_mil_base_tt
		}}
		ai_will_do = {{ factor = 3 }}
	}}
	# Элитная дивизия
	rus_cwprep_elite_division = {{
		icon = generic_prepare_civil_war
		allowed = {{ original_tag = SOV }}
		visible = {{ {PREP_VIS} }}
		available = {{
			check_variable = {{ rus_prep_elite_dec < 5 }}
			has_manpower > 12000
			has_equipment = {{ infantry_equipment > 999 }}
		}}
		cost = 40
		days_re_enable = 14
		complete_effect = {{
			add_manpower = -12000
			add_equipment_to_stockpile = {{ type = infantry_equipment_1 amount = -1000 }}
			add_to_variable = {{ rus_prep_elite_dec = 1 }}
			add_to_variable = {{ rus_prep_elite = 1 }}
			custom_effect_tooltip = rus_cwprep_elite_division_tt
		}}
		ai_will_do = {{ factor = 2 }}
	}}
}}

# Восставшие автономии: местное ополчение раз в год
rus_sep_militia_category = {{
	rus_sep_call_militia = {{
		icon = generic_prepare_civil_war
		allowed = {{ OR = {{ original_tag = UKR original_tag = BLR original_tag = GEO original_tag = ARM original_tag = AZR original_tag = KAZ original_tag = UZB original_tag = BUK }} }}
		visible = {{
			has_country_flag = rus_sep_risen
			has_global_flag = rus_civil_war_happened
			NOT = {{ has_global_flag = rus_cw_over }}
		}}
		available = {{ has_war = yes }}
		cost = 25
		days_re_enable = 365
		complete_effect = {{
			rus_sep_militia_template = yes
			custom_effect_tooltip = rus_sep_call_militia_tt
			hidden_effect = {{
				every_owned_state = {{
					limit = {{ is_core_of = ROOT is_controlled_by = ROOT }}
					set_temp_variable = {{ rus_mil_n = THIS.state_population_k }}
					divide_temp_variable = {{ rus_mil_n = 900 }}
					round_temp_variable = rus_mil_n
					clamp_temp_variable = {{ var = rus_mil_n min = 1 max = 3 }}
					create_unit = {{
						division = "division_template = \\"Natsionalnoe Opolchenie\\" start_experience_factor = 0.05 start_equipment_factor = 0.8"
						owner = PREV
						count = rus_mil_n
					}}
				}}
			}}
			add_manpower = 10000
		}}
		ai_will_do = {{ factor = 10 }}
	}}
}}
"""
w("common/decisions/RUS_cwprep_decisions.txt", dec)
w("common/decisions/categories/RUS_cwprep_categories.txt", """# Генерируется tools/cwprep.py
rus_cwprep_category = {
	icon = GFX_decision_category_generic_crisis
	picture = GFX_decision_cat_picture_spr_the_inevitable_civil_war
	allowed = { original_tag = SOV }
	visible = {
		has_country_flag = rus_cw_prep_active
		NOT = { has_country_flag = rus_second_civil_war }
	}
	priority = 110
}
rus_sep_militia_category = {
	icon = generic_political_actions
	allowed = { OR = { original_tag = UKR original_tag = BLR original_tag = GEO original_tag = ARM original_tag = AZR original_tag = KAZ original_tag = UZB original_tag = BUK } }
	visible = { has_country_flag = rus_sep_risen }
	priority = 100
}
""")
L.update({
 "rus_cwprep_category": "Подготовка к гражданской войне",
 "rus_cwprep_category_desc": "Война неизбежна. Всё, что мы успеем подготовить, будет передано нашей стороне в день её начала.\\n\\nВ запасе: гражданских заводов §Y[?rus_prep_civ]§!, военных заводов §Y[?rus_prep_mil]§! (вне карты), элитных дивизий §Y[?rus_prep_elite]§!, винтовок §Y[?rus_prep_inf]§! тыс., орудий §Y[?rus_prep_art]§!00, людей §Y[?rus_prep_mp]§! тыс., опыта армии §Y[?rus_prep_xp]§!.",
 "rus_cw_countdown": "До гражданской войны",
 "rus_cw_countdown_desc": "Страна катится в пропасть. Когда таймер истечёт, начнётся §Rвторая гражданская война§!, и вы сразу возглавите выбранную сторону.",
 "rus_cwprep_transfer_equipment": "Переброска снаряжения",
 "rus_cwprep_transfer_equipment_desc": "Тайно вывозим винтовки со складов Республики в надёжные руки.",
 "rus_cwprep_transfer_equipment_tt": "§Y2000§! винтовок будут переданы нашей стороне в начале войны.",
 "rus_cwprep_civ_base": "Промышленная база: гражданский завод",
 "rus_cwprep_civ_base_desc": "Готовим предприятия, которые будут работать на нас. Не более §Y10§!.",
 "rus_cwprep_civ_base_tt": "В начале войны наша сторона получит §Y+1 гражданский завод§! вне карты.",
 "rus_cwprep_mil_base": "Промышленная база: военный завод",
 "rus_cwprep_mil_base_desc": "Готовим оружейные мастерские, которые будут работать на нас. Не более §Y10§!.",
 "rus_cwprep_mil_base_tt": "В начале войны наша сторона получит §Y+1 военный завод§! вне карты.",
 "rus_cwprep_elite_division": "Элитная дивизия",
 "rus_cwprep_elite_division_desc": "Отбираем лучших бойцов и офицеров. 6 пехотных батальонов и артиллерийский дивизион; в поддержке — конная разведка, артиллерия и инженерная рота. Не более §Y5§!.",
 "rus_cwprep_elite_division_tt": "В начале войны наша сторона получит §Yгвардейскую дивизию§! с большим опытом.",
 "rus_sep_militia_category": "Защита независимости",
 "rus_sep_militia_category_desc": "Русские снова воюют между собой, а наша свобода держится на штыках.",
 "rus_sep_call_militia": "Созвать местное ополчение",
 "rus_sep_call_militia_desc": "Каждое село и город выставляют добровольцев. Можно раз в год.",
 "rus_sep_call_militia_tt": "В каждом нашем национальном штате появится §Y1–3§! дивизии §Yнационального ополчения§!.",
})
for fid in ("rus_cwprep_transfer_equipment", "rus_cwprep_civ_base", "rus_cwprep_mil_base", "rus_cwprep_elite_division"):
    pass

# ---------------------------------------------------------------------------
# События
# ---------------------------------------------------------------------------
def opt(name, body, ai=None, trig=None):
    s = f"\toption = {{\n\t\tname = {name}\n"
    if trig: s += f"\t\ttrigger = {{ {trig} }}\n"
    if ai is not None: s += f"\t\tai_chance = {{ base = {ai} }}\n"
    return s + "\t\t" + body.strip().replace("\n", "\n\t\t") + "\n\t}\n"

def ev(n, title, desc, options, pic="GFX_report_event_generic_read_write", extra=""):
    L[f"{NS}.{n}.t"] = title; L[f"{NS}.{n}.d"] = desc
    o = ""
    for i, (txt, body, *rest) in enumerate(options):
        k = f"{NS}.{n}.{'abcdef'[i]}"; L[k] = txt
        o += opt(k, body, *rest)
    return (f"country_event = {{\n\tid = {NS}.{n}\n\ttitle = {NS}.{n}.t\n\tdesc = {NS}.{n}.d\n\tpicture = {pic}\n"
            f"\tis_triggered_only = yes\n{extra}{o}}}\n\n")

E = f"# Генерируется tools/cwprep.py\nadd_namespace = {NS}\n\n"
E += ev(1, "Тени Октября",
    "Республика доживает последние месяцы. На Урале подпольные ячейки Коммунистов России открыто вооружают рабочих, на юге чернорубашечники Национального Союза маршируют под имперскими знамёнами, а генералы в Ставке всё чаще говорят о «твёрдой руке».\\n\\nДо взрыва — около §Yполугода§!. Кого вы поведёте в бой?",
    [("За Республику: играть за Российское Временное правительство",
      "set_country_flag = rus_side_republic\ncustom_effect_tooltip = rus_cwprep.1.a_tt\nrus_cwprep_begin = yes", 100),
     ("За красных: играть за Советскую Россию",
      "set_country_flag = rus_side_red\ncustom_effect_tooltip = rus_cwprep.1.b_tt\nrus_cwprep_begin = yes", 0),
     ("За Национальный Союз: играть за Российское государство",
      "set_country_flag = rus_side_black\ncustom_effect_tooltip = rus_cwprep.1.c_tt\nrus_cwprep_begin = yes", 0)])
L["rus_cwprep.1.a_tt"] = "Вы останетесь за §YРеспублику§!. Через §Y200 дней§! Деникин возьмёт власть, а красные и чёрные поднимут оружие."
L["rus_cwprep.1.b_tt"] = "Через §Y200 дней§! вы возглавите §RСоветскую Россию§! (Урал и Поволжье, столица — Свердловск). Подготовка пойдёт ей."
L["rus_cwprep.1.c_tt"] = "Через §Y200 дней§! вы возглавите §OРоссийское государство§! (Юг России, Дон, Кубань и Кавказ). Подготовка пойдёт ему.\\nКавказ окажется под его властью — §RГрузия, Армения и Азербайджан§! восстанут против него."
E += ev(2, "Красная агитация",
    "На путиловских и уральских заводах снова создаются Советы. Листовки Коммунистов России призывают к «второму Октябрю», рабочие дружины открыто ходят с винтовками.",
    [("Красные выходят из подполья.", "add_ideas = rus_red_agitation\nadd_popularity = { ideology = communism popularity = 0.06 }\nadd_stability = -0.03")])
E += ev(3, "Чёрные марши",
    "Колонны чернорубашечников Национального Союза идут по Ростову, Новочеркасску и Екатеринодару. Атаманы казачьих войск принимают Родзаевского как почётного гостя.",
    [("Национальный Союз набирает силу.", "add_ideas = rus_national_union_marches\nadd_popularity = { ideology = fascism popularity = 0.06 }\nadd_stability = -0.03")])
E += ev(4, "Красная гвардия",
    "Рабочие Урала и Поволжья создают Красную гвардию. В казармах находят листовки, в полках — солдатские комитеты. Правительство уже не может арестовать агитаторов: их слишком много.",
    [("Рабочие вооружаются.", "add_popularity = { ideology = communism popularity = 0.05 }\nadd_stability = -0.05\nadd_political_power = -30")])
E += ev(5, "Поход на Петроград",
    "Национальный Союз объявил «поход на Петроград». Колонны чернорубашечников остановлены у Луги, но в Ставке шепчутся: половина офицеров сочувствует им.",
    [("Правые на пороге столицы.", "add_popularity = { ideology = fascism popularity = 0.05 }\nadd_stability = -0.05\nadd_war_support = 0.05")])
E += ev(6, "Раскол офицерского корпуса",
    "Армия больше не едина. Левые командиры тайно сносятся с красными, правые — с Национальным Союзом. Деникин и Шапошников пытаются удержать Ставку, но у каждой стороны уже есть свои полки.",
    [("Армия расколота.", "custom_effect_tooltip = RUS_army_split_tt\nadd_stability = -0.03")])
E += ev(7, "Переворот Деникина",
    "Ночью войска генерала Антона Деникина заняли Таврический дворец. Государственный совет распущен, Деникин объявил себя Верховным правителем до «восстановления порядка».\\n\\nКрасные и чёрные не станут ждать: до войны считанные дни.",
    [("Порядок любой ценой.", "if = {\n\tlimit = { NOT = { has_country_flag = rus_denikin_regime } }\n\trus_denikin_seizes_power = yes\n}\nadd_war_support = 0.05")])
E += ev(10, "Вы ведёте свою сторону",
    "Вторая Смута началась, и вы — во главе своей стороны. Всё, что было подготовлено за эти полгода — заводы, оружие, гвардейские дивизии, — теперь ваше.",
    [("В бой!", "add_political_power = 50")])

# Красные партизаны: скоуп — Республика (SOV) или Российское государство
PSTATE = ("is_owned_and_controlled_by = ROOT\n\t\t\t\tNOT = { has_state_flag = rus_partisan_tmp }\n"
          "\t\t\t\tstate_population_k > 300")
def spawn():
    return (f"random_state = {{\n\t\t\tlimit = {{\n\t\t\t\t{PSTATE}\n\t\t\t}}\n\t\t\tset_state_flag = rus_partisan_tmp\n"
            f"\t\t\t{unit(PARTISAN, 0.1, 0.8, 1, ' allow_spawning_on_enemy_provs = yes')}\n\t\t}}")
PART = "\n\t\t".join([spawn()] * 5)
PART_EXTRA = "\n\t\t".join([f"random = {{\n\t\t\tchance = 50\n\t\t\t{spawn()}\n\t\t}}"] * 2)
E += f"""# Красные партизаны: 5–7 дивизий по 4 пехотных батальона в разных штатах
country_event = {{
	id = {NS}.20
	title = {NS}.20.t
	desc = {NS}.20.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	trigger = {{
		has_war = yes
		NOT = {{ has_global_flag = rus_cw_over }}
		NOT = {{ has_country_flag = rus_red_rebels }}
		event_target:rus_red_state = {{ exists = yes has_war_with = ROOT }}
		check_variable = {{ rus_partisan_waves < 4 }}
	}}
	immediate = {{
		add_to_variable = {{ rus_partisan_waves = 1 }}
		event_target:rus_red_state = {{
		rus_cwprep_partisan_template = yes
		{PART}
		{PART_EXTRA}
		}}
		every_state = {{
			limit = {{ has_state_flag = rus_partisan_tmp }}
			clr_state_flag = rus_partisan_tmp
		}}
		country_event = {{ id = {NS}.20 days = 90 random_days = 20 }}
	}}
	option = {{
		name = {NS}.20.a
		add_stability = -0.03
	}}
}}

"""
L[f"{NS}.20.t"] = "Красные партизаны"
L[f"{NS}.20.d"] = "В рабочих предместьях наших городов поднялись красные партизаны. Склады разграблены, мосты взорваны, а отряды в несколько тысяч штыков ударили нам в тыл."
L[f"{NS}.20.a"] = "Подавить мятеж!"
w("events/RUS_cwprep.txt", E)

# фокусы подготовки: локализация
FOC = json.load(open(os.path.join(HERE, "cwprep_focuses.json"), encoding="utf-8"))
FL = {
 "RUS_PREP_REP_officer_loyalty": ("Присяга офицеров", "Ставка требует от каждого офицера новой присяги Республике. Кто откажется — будет уволен."),
 "RUS_PREP_REP_petrograd_garrison": ("Гарнизон Петрограда", "Столицу должны защищать надёжные полки, а не распропагандированные запасные батальоны."),
 "RUS_PREP_REP_gold_reserve": ("Золотой запас", "Золото Государственного банка вывозится в безопасные хранилища. На него Республика построит заводы."),
 "RUS_PREP_REP_cadet_schools": ("Юнкерские училища", "Юнкера и студенты — самая верная Республике молодёжь. Вооружим их."),
 "RUS_PREP_REP_emergency_powers": ("Чрезвычайные полномочия", "Правительство получает право мобилизовать заводы и войска без решения Госсовета."),
 "RUS_PREP_RED_underground_cells": ("Подпольные ячейки", "На каждом заводе — ячейка, в каждом полку — комитет."),
 "RUS_PREP_RED_red_guard": ("Красная гвардия", "Рабочие дружины сводятся в батальоны под командой бывших офицеров."),
 "RUS_PREP_RED_ural_workers": ("Рабочий Урал", "Заводы Урала будут ковать оружие революции."),
 "RUS_PREP_RED_arms_caches": ("Тайные склады", "Винтовки и пушки прячут в шахтах, на кладбищах и в заводских подвалах."),
 "RUS_PREP_RED_revcom": ("Ревком", "Военно-революционный комитет готов взять власть в день восстания."),
 "RUS_PREP_BLK_blackshirts": ("Чернорубашечники", "Национальный Союз сводит своих дружинников в штурмовые отряды."),
 "RUS_PREP_BLK_cossack_atamans": ("Казачьи атаманы", "Атаманы Дона и Кубани обещают Вождю свои полки."),
 "RUS_PREP_BLK_officer_union": ("Офицерский союз", "Тайный союз офицеров-монархистов вступает в союз с Национальным Союзом."),
 "RUS_PREP_BLK_don_arsenal": ("Донской арсенал", "Арсеналы Новочеркасска переходят под контроль наших людей."),
 "RUS_PREP_BLK_vozhd_order": ("Приказ Вождя", "Родзаевский отдаёт приказ: готовиться к выступлению."),
}
WHAT = {"civ": "гражданских заводов вне карты: §Y+{}§!", "mil": "военных заводов вне карты: §Y+{}§!", "elite": "гвардейских дивизий: §Y+{}§!",
        "inf": "винтовок: §Y+{}000§!", "art": "орудий: §Y+{}00§!", "mp": "людей: §Y+{}000§!", "xp": "опыта армии: §Y+{}§!"}
import re
for side, items in FOC.items():
    for fid, icon, e in items:
        n, d = FL[fid]
        L[fid] = n; L[fid + "_desc"] = d
        parts = [WHAT[k].format(v) for k, v in re.findall(r"rus_prep_(\w+) = (\d+)", e)]
        L[fid + "_tt"] = "В день начала войны наша сторона получит:\\n" + "\\n".join(parts)

for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_cwprep_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("cwprep: ok", len(L))
