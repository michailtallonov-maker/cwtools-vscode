"""Законопроекты РДФР: голосование в Думе и Госсовете, компромиссы с левыми и правыми, поправки.
Заменяет старые решения-законы (rus_law_*) и земельное голосование (rus_land.*).
Запуск: python3 -I tools/bills.py democratic_russia"""
import sys, os, re
M = sys.argv[1]
def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

T = "\n\t\t\t"
def civ(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}
			}}"""
def mil(n):
    return civ(n).replace("industrial_complex", "arms_factory")
def infra(n):
    return T.join(["""random_owned_controlled_state = {
				limit = { is_core_of = ROOT infrastructure < 5 }
				add_building_construction = { type = infrastructure level = 1 instant_build = yes }
			}"""] * n)

CONSCRIPTION_STEP = """if = {
				limit = { has_idea = volunteer_only }
				add_ideas = limited_conscription
			}
			else_if = {
				limit = { has_idea = limited_conscription }
				add_ideas = extensive_conscription
			}
			else_if = {
				limit = { has_idea = extensive_conscription }
				add_ideas = service_by_requirement
			}"""

# key: (название, описание, стоимость ПВ, кто вносит (триггер), разовый?, базовый эффект,
#       поправки левых (эффект, описание), поправки правых (эффект, описание))
PARL = "rus_parliament_active = yes"
B = {
 # ---------- общие ----------
 "land_reform": ("Закон о земле", "Окончательная передача помещичьих земель крестьянам.", 50,
    f"{PARL}\n\t\t\thas_idea = rus_unfinished_land_reform", True,
    "remove_ideas = rus_unfinished_land_reform" + T + "add_stability = 0.05" + T + "add_popularity = { ideology = communism popularity = -0.03 }",
    ("add_manpower = 40000" + T + "add_stability = 0.03" + T + "add_political_power = -50", "без выкупа: крестьяне довольны, помещикам — облигации вместо денег"),
    ("add_political_power = 50" + T + "add_stability = -0.03" + T + "add_popularity = { ideology = communism popularity = 0.02 }", "полный выкуп: казна платит помещикам, деревня ворчит")),
 "industrial_code": ("Промышленный кодекс", "Налоговые льготы для новых заводов.", 75, PARL, True,
    civ(2),
    ("add_stability = 0.03" + T + "add_political_power = -25", "права профсоюзов и фабричная инспекция"),
    (civ(1) + T + "add_stability = -0.02", "свобода найма и снижение налогов для промышленников")),
 "defense_budget": ("Оборонный бюджет", "Увеличение военных расходов.", 75, PARL, True,
    "rus_ad_officers_honor = yes" + T + "army_experience = 25" + T + mil(2),
    ("add_stability = 0.02" + T + "army_experience = -15", "урезанный бюджет, деньги — на социальные нужды"),
    (mil(1) + T + "add_war_support = 0.03" + T + "add_stability = -0.02", "расширенный бюджет и новые арсеналы")),
 "gossovet_reform": ("Закон о выборном Госсовете", "Государственный Совет будет полностью избираться по итогам выборов в Думу.", 100,
    f"{PARL}\n\t\t\thas_completed_focus = RUS_parliamentary_reform", True,
    "set_country_flag = rus_gossovet_elected" + T + "rus_gossovet_full_election = yes" + T + "add_popularity = { ideology = democratic popularity = 0.03 }",
    ("add_popularity = { ideology = democratic popularity = 0.02 }", "всеобщие равные выборы и в верхнюю палату"),
    ("add_stability = 0.02" + T + "add_popularity = { ideology = democratic popularity = -0.02 }", "имущественный ценз для членов Госсовета")),
 "federal_law": ("Закон о национальных автономиях", "Права автономий снизят риск национальных восстаний.", 75, PARL, True,
    "set_country_flag = rus_federal_law" + T + "remove_ideas = rus_restless_borderlands" + T + "add_stability = 0.05",
    ("add_political_power = -25" + T + "custom_effect_tooltip = RUS_bill_federal_left_tt" + T + "hidden_effect = { " + " ".join(f"add_to_variable = {{ rus_reg_{r}_loyalty = 1 }} clamp_variable = {{ var = rus_reg_{r}_loyalty max = 5 }}" for r in ("ukr","blr","geo","arm","azr","alash","turk")) + " rus_autonomy_info_update = yes }",
     "широкие права языков и местных бюджетов"),
    ("add_stability = 0.02" + T + "add_war_support = 0.02", "единые армия, таможня и государственный язык")),
 "conscription": ("Закон о воинской повинности", "Переход к следующей ступени призыва: добровольцы → ограниченный призыв → расширенный призыв → призыв по требованию. Изменить призыв можно только этим законом.", 50,
    f"{PARL}\n\t\t\thas_completed_focus = RUS_military_service_law\n\t\t\tNOT = {{ has_idea = service_by_requirement }}", False,
    CONSCRIPTION_STEP + T + "add_war_support = 0.03",
    ("add_stability = 0.03" + T + "add_war_support = -0.03", "студенческие и семейные отсрочки, сокращённый срок службы"),
    ("add_manpower = 50000" + T + "add_stability = -0.03" + T + "army_experience = 15", "без отсрочек, призыв казаков и инородцев")),
 # ---------- Кадеты ----------
 "kadet_judiciary": ("Судебная реформа", "Несменяемые судьи и суд присяжных по всей стране.", 75,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_kadets", True,
    "remove_ideas = rus_corruption" + T + "add_stability = 0.03",
    ("add_stability = 0.03" + T + "add_political_power = -50", "выборные мировые судьи и амнистия"),
    ("add_political_power = 50" + T + "add_stability = -0.02", "сильная прокуратура и полиция")),
 "kadet_enterprise": ("Закон о свободе предпринимательства", "Отмена сословных ограничений и упрощение регистрации компаний.", 75,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_kadets", True,
    civ(2) + T + "add_political_power = 25",
    ("add_stability = 0.03" + T + "add_political_power = -25", "социальное страхование рабочих"),
    (civ(1) + T + "add_stability = -0.03", "минимальные налоги и свобода цен")),
 # ---------- эсеры ----------
 "eser_labor": ("Закон о восьмичасовом рабочем дне", "Восемь часов труда, восемь — отдыха, восемь — сна.", 50,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_esers", True,
    "add_stability = 0.05" + T + "add_popularity = { ideology = democratic popularity = 0.03 }" + T + "add_popularity = { ideology = communism popularity = -0.02 }",
    ("add_stability = 0.03" + T + "add_popularity = { ideology = communism popularity = -0.02 }" + T + "add_political_power = -25", "оплачиваемые отпуска и пособия по безработице"),
    (civ(1) + T + "add_stability = -0.02", "сверхурочные на оборонных и новых заводах")),
 "eser_cooperatives": ("Закон о кооперации", "Государственная поддержка крестьянских и потребительских кооперативов.", 75,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_esers", True,
    civ(1) + T + "add_manpower = 30000" + T + "add_stability = 0.02",
    ("add_stability = 0.03" + T + "add_political_power = -25", "кредиты кооперативам без процентов"),
    (civ(1) + T + "add_stability = -0.02", "кооперативы наравне с частными компаниями")),
 # ---------- аграрии ----------
 "agr_credit": ("Закон о сельском кредите", "Дешёвые займы на машины, семена и мелиорацию.", 50,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_agrarians", True,
    "add_manpower = 40000" + T + "add_stability = 0.03" + T + infra(1),
    ("add_stability = 0.03" + T + "add_political_power = -25", "списание крестьянских долгов"),
    (civ(1) + T + "add_stability = -0.02", "кредиты через частные банки")),
 "agr_granaries": ("Закон о государственных зернохранилищах", "Хлебные резервы на случай войны и неурожая.", 50,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_agrarians", True,
    "add_stability = 0.04" + T + "add_war_support = 0.02" + T + infra(1),
    ("add_stability = 0.03" + T + "add_war_support = -0.02", "твёрдые закупочные цены для крестьян"),
    ("add_war_support = 0.03" + T + "add_stability = -0.02", "резервы — в первую очередь армии")),
 # ---------- ВПС ----------
 "pat_security": ("Закон о государственной безопасности", "Особые полномочия против подрывных партий.", 75,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_patriots", True,
    "add_stability = 0.05" + T + "add_popularity = { ideology = communism popularity = -0.03 }" + T + "add_popularity = { ideology = fascism popularity = -0.02 }",
    ("add_popularity = { ideology = democratic popularity = 0.02 }" + T + "add_stability = -0.02", "судебный контроль над полицией"),
    ("add_stability = 0.03" + T + "add_popularity = { ideology = democratic popularity = -0.03 }", "запрет экстремистских партий")),
 "pat_industry": ("Закон о национальной промышленности", "Казённые заказы и пошлины для защиты русских заводов.", 75,
    f"{PARL}\n\t\t\thas_country_flag = rus_ruling_patriots", True,
    mil(2) + T + "add_war_support = 0.02",
    (civ(1) + T + "army_experience = -10", "часть заказов — на гражданские товары"),
    (mil(1) + T + "add_stability = -0.03", "все заказы — оборонной промышленности")),
}

# ---------- убрать старые законы ----------
DP = f"{M}/common/decisions/RUS_decisions.txt"
s = open(DP, encoding="utf-8").read()
s = re.sub(r"\n\trus_law_\w+ = \{.*?\n\t\}\n", "\n", s, flags=re.S)
open(DP, "w", encoding="utf-8").write(s)
for p in ("events/RUS_land.txt", "localisation/russian/rus_land_l_russian.yml", "localisation/english/rus_land_l_english.yml"):
    if os.path.exists(f"{M}/{p}"): os.remove(f"{M}/{p}")

LEFT = ("esers", "agrarians"); RIGHT = ("kadets", "patriots")
L = {}
L["RUS_before_first_election_tt"] = "Прошли §Yпервые выборы§! в Учредительное собрание и Государственную Думу"
L["RUS_coal_incompatible_kadets_tt"] = "В правительстве нет §YВсероссийского Патриотического Союза§! — кадеты с ним не сотрудничают"
L["RUS_coal_incompatible_esers_tt"] = "В правительстве нет §YВсероссийского Патриотического Союза§! — эсеры с ним не сотрудничают"
L["RUS_coal_incompatible_patriots_tt"] = "В правительстве нет §Yкадетов§! и §Yэсеров§! — патриоты с ними не сотрудничают"
dec = ["rus_parliament_category = {"]
eff = []
ev = ["add_namespace = rus_bills\n"]
for i, (k, (name, desc, cost, vis, once, base, (le, ld), (re_, rd))) in enumerate(B.items(), 1):
    E = i * 10
    flag_ok = f"rus_bill_{k}_passed"
    dec.append(f"""	rus_bill_{k} = {{
		icon = generic_political_discourse
		cost = {cost}
		days_re_enable = 60
		visible = {{
			{vis}
			NOT = {{ has_country_flag = rus_bill_{k}_pending }}{f'''
			NOT = {{ has_country_flag = {flag_ok} }}''' if once else ''}
		}}
		available = {{
			custom_trigger_tooltip = {{
				tooltip = RUS_before_first_election_tt
				has_country_flag = rus_first_election_done
			}}
		}}
		complete_effect = {{
			rus_bill_{k}_propose = yes
		}}
		ai_will_do = {{ factor = 1 }}
	}}""")
    L[f"rus_bill_{k}"] = f"Законопроект: {name}"
    L[f"rus_bill_{k}_desc"] = desc
    # голосование
    def comp(side, parties):
        out = f"\tset_country_flag = rus_bill_{k}_{side}\n"
        for p in parties:
            out += (f"\tif = {{ limit = {{ NOT = {{ has_country_flag = rus_coal_{p} }} }}\n"
                    f"\t\tadd_to_variable = {{ rus_bill_{k}_xd = rus_duma_{p} }}\n"
                    f"\t\tadd_to_variable = {{ rus_bill_{k}_xg = rus_gos_{p} }}\n\t}}\n")
        return out
    eff.append(f"""rus_bill_{k}_propose = {{
	custom_effect_tooltip = RUS_bill_vote_tt
	set_country_flag = rus_bill_{k}_pending
	set_variable = {{ rus_bill_{k}_xd = 0 }}
	set_variable = {{ rus_bill_{k}_xg = 0 }}
	clr_country_flag = rus_bill_{k}_left
	clr_country_flag = rus_bill_{k}_right
	rus_bill_{k}_vote = yes
}}
rus_bill_{k}_vote = {{
	set_variable = {{ rus_vote_duma = rus_gov_duma }}
	add_to_variable = {{ rus_vote_duma = rus_bill_{k}_xd }}
	clamp_variable = {{ var = rus_vote_duma max = 450 }}
	set_variable = {{ rus_vote_gos = rus_gov_gos }}
	add_to_variable = {{ rus_vote_gos = rus_bill_{k}_xg }}
	clamp_variable = {{ var = rus_vote_gos max = 150 }}
	if = {{
		limit = {{
			check_variable = {{ rus_vote_duma > 225 }}
			check_variable = {{ rus_vote_gos > 75 }}
		}}
		country_event = {{ id = rus_bills.{E+2} hours = 6 }}
	}}
	else = {{
		country_event = {{ id = rus_bills.{E+1} hours = 6 }}
	}}
}}
rus_bill_{k}_compromise_left = {{
{comp("left", LEFT)}	rus_bill_{k}_vote = yes
}}
rus_bill_{k}_compromise_right = {{
{comp("right", RIGHT)}	rus_bill_{k}_vote = yes
}}
""")
    # провал
    ev.append(f"""country_event = {{
	id = rus_bills.{E+1}
	title = rus_bills.{E+1}.t
	desc = rus_bills.fail.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {{
		name = rus_bills.compromise_left
		trigger = {{ NOT = {{ has_country_flag = rus_bill_{k}_left }} }}
		custom_effect_tooltip = rus_bills.{E}.left_tt
		rus_bill_{k}_compromise_left = yes
		ai_chance = {{ base = 10 }}
	}}
	option = {{
		name = rus_bills.compromise_right
		trigger = {{ NOT = {{ has_country_flag = rus_bill_{k}_right }} }}
		custom_effect_tooltip = rus_bills.{E}.right_tt
		rus_bill_{k}_compromise_right = yes
		ai_chance = {{ base = 10 }}
	}}
	option = {{
		name = rus_bills.withdraw
		clr_country_flag = rus_bill_{k}_pending
		clr_country_flag = rus_bill_{k}_left
		clr_country_flag = rus_bill_{k}_right
		add_political_power = 25
		add_stability = -0.01
		ai_chance = {{ base = 1 }}
	}}
}}
""")
    # принят
    ev.append(f"""country_event = {{
	id = rus_bills.{E+2}
	title = rus_bills.{E+2}.t
	desc = rus_bills.pass.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {{
		name = rus_bills.accept
		{base}
		if = {{
			limit = {{ has_country_flag = rus_bill_{k}_left }}
			custom_effect_tooltip = rus_bills.{E}.left_tt
			{le.replace(chr(10), chr(10) + chr(9))}
		}}
		if = {{
			limit = {{ has_country_flag = rus_bill_{k}_right }}
			custom_effect_tooltip = rus_bills.{E}.right_tt
			{re_.replace(chr(10), chr(10) + chr(9))}
		}}
		clr_country_flag = rus_bill_{k}_pending
		clr_country_flag = rus_bill_{k}_left
		clr_country_flag = rus_bill_{k}_right{f'''
		set_country_flag = {flag_ok}''' if once else ''}
	}}
}}
""")
    L[f"rus_bills.{E+1}.t"] = f"Законопроект провален: {name}"
    L[f"rus_bills.{E+2}.t"] = f"Закон принят: {name}"
    L[f"rus_bills.{E}.left_tt"] = f"§YПоправки левых§! (эсеры и аграрии): {ld}"
    L[f"rus_bills.{E}.right_tt"] = f"§YПоправки правых§! (Кадеты и ВПС): {rd}"

dec.append("}\n")
w("common/decisions/RUS_bills.txt", "\n".join(dec))
w("common/scripted_effects/RUS_bills_effects.txt", "\n".join(eff))
w("events/RUS_bills.txt", "\n".join(ev))

# эффект для фокуса: внести закон о призыве сразу
L.update({
 "RUS_bill_vote_tt": "Законопроект ставится на §Yголосование§!: нужно больше §Y225§! голосов в Думе и больше §Y75§! в Госсовете (у коалиции сейчас §H[?rus_gov_duma|0]§! и §H[?rus_gov_gos|0]§!). При провале можно искать §Yкомпромисс§! с левыми или правыми (поправки меняют бонусы закона) или отозвать законопроект.",
 "RUS_bill_federal_left_tt": "Лояльность всех автономий §G+1§!",
 "rus_bills.fail.d": "Голосование провалилось: за законопроект подали голоса §R[?rus_vote_duma|0]§! депутатов Думы из 450 и §R[?rus_vote_gos|0]§! членов Госсовета из 150 (нужно больше 225 и 75).\\n\\nМожно договориться с оппозицией и внести поправки — голоса партий, которых нет в коалиции, перейдут на нашу сторону, но закон изменится. Либо отозвать законопроект и вернуться к нему позже.",
 "rus_bills.pass.d": "Закон принят: за проголосовали §G[?rus_vote_duma|0]§! депутатов Думы из 450 и §G[?rus_vote_gos|0]§! членов Госсовета из 150. Если в законопроект вносились поправки, они тоже вступают в силу.",
 "rus_bills.compromise_left": "Компромисс с левыми (эсеры и аграрии)",
 "rus_bills.compromise_right": "Компромисс с правыми (Кадеты и ВПС)",
 "rus_bills.withdraw": "Отозвать законопроект",
 "rus_bills.accept": "Закон вступает в силу.",
 "RUS_conscription_locked_tt": "Призыв в Российской Республике меняется только §Yзаконом о воинской повинности§!, принятым парламентом",
})
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_bills_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)

# ---------- призыв меняется только законом ----------
V = sys.argv[2]
mp = open(f"{V}/common/ideas/_manpower.txt", encoding="utf-8-sig").read()
lock = """
				custom_trigger_tooltip = {
					tooltip = RUS_conscription_locked_tt
					NOT = { AND = { original_tag = SOV rus_parliament_active = yes } }
				}"""
n0 = mp.count("\n\t\t\tavailable = {")
mp = mp.replace("\n\t\t\tavailable = {", "\n\t\t\tavailable = {" + lock)
assert n0 == 7, n0
w("common/ideas/_manpower.txt", mp)
print("bills", len(B))
