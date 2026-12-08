#!/usr/bin/env python3
"""Дальневосточная Россия (тег FER) во второй гражданской войне: дерево фокусов, духи, Монголия и Тува.

Дальний Восток не признаёт хунту Деникина и получает временную независимость: ни с кем не воюет,
пока сам не выберет сторону. Дерево: армия, экономика, политика (кадеты или Дальревком),
дипломатия (США или Япония, затем — вместе с Республикой или Сибирская республика).

Запуск после georgia.py:  python3 -I tools/fer.py democratic_russia
"""
import sys, os

M = sys.argv[1]
L = {}
G = "GFX_goal_"

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)
def rd(path): return open(f"{M}/{path}", encoding="utf-8-sig").read()

def civ(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}\n\t\t\t}}"
def mil(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = arms_factory size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = arms_factory level = {n} instant_build = yes }}\n\t\t\t}}"
def tech(cat, name, bonus=0.5, uses=1): return f"add_tech_bonus = {{ name = {name} bonus = {bonus} uses = {uses} category = {cat} }}"
def eq(t, n): return f"add_equipment_to_stockpile = {{ type = {t} amount = {n} producer = ROOT }}"
def unit(tpl, n, exp=0.1, eqf=1.0):
    return (f'create_unit = {{ division = "division_template = \\"{tpl}\\" start_experience_factor = {exp} start_equipment_factor = {eqf}" '
            f"owner = ROOT count = {n} }}")
def in_state(st, body, alt=None):
    s = f"if = {{\n\t\t\t\tlimit = {{ owns_state = {st} }}\n\t\t\t\t{st} = {{ {body} }}\n\t\t\t}}"
    if alt: s += f"\n\t\t\telse = {{\n\t\t\t\t{alt}\n\t\t\t}}"
    return s
ARMY, IND, POL = "FOCUS_FILTER_ARMY_XP", "FOCUS_FILTER_INDUSTRY", "FOCUS_FILTER_POLITICAL"

FOC = []
def F(fid, name, desc, icon, x, y, eff, pre=(), mx=(), avail=None, cost=7, filt=POL, ai=None):
    s = f"\tfocus = {{\n\t\tid = {fid}\n\t\ticon = {G}{icon}\n\t\tx = {x}\n\t\ty = {y}\n\t\tcost = {cost}\n"
    for p in pre:
        s += "\t\tprerequisite = { " + " ".join(f"focus = {q}" for q in (p if isinstance(p, tuple) else (p,))) + " }\n"
    if mx: s += "\t\tmutually_exclusive = { " + " ".join(f"focus = {q}" for q in mx) + " }\n"
    if avail: s += f"\t\tavailable = {{\n\t\t\t{avail}\n\t\t}}\n"
    s += f"\t\tsearch_filters = {{ {filt} }}\n"
    if ai: s += f"\t\tai_will_do = {{ {ai} }}\n"
    s += f"\t\tcompletion_reward = {{\n\t\t\t{eff}\n\t\t}}\n\t}}\n"
    L[fid] = name; L[fid + "_desc"] = desc
    FOC.append(s)

RED = "event_target:rus_red_state"
NO_JUNTA = ("custom_trigger_tooltip = {\n\t\t\t\ttooltip = rus_no_junta_tt\n\t\t\t\tcountry_exists = SOV\n"
            "\t\t\t\tSOV = { NOT = { has_country_flag = rus_denikin_regime } NOT = { has_idea = rus_denikin_kornilov_diarchy } }\n\t\t\t}")
NOT_RED = "NOT = { has_country_flag = rus_fer_red }"

# --- корень ---
F("FER_free_russia", "Свободная Россия", "Владивосток не признал ни хунту Деникина, ни Троцкого, ни Родзаевского. Пока Россия воюет сама с собой, от Байкала до Тихого океана правит своё правительство — временно, до восстановления законной власти.",
  "generic_national_unity", 9, 0, "add_political_power = 75\n\t\t\tadd_stability = 0.05\n\t\t\tadd_war_support = 0.05", cost=5)

# --- армия ---
F("FER_amur_riflemen", "Амурские стрелки", "Полки, стоявшие на границе с Маньчжурией, присягнули Временной думе. Это лучшие солдаты Дальнего Востока.",
  "generic_allies_build_infantry", 1, 1, "add_manpower = 20000\n\t\t\trus_cw2_rifle_template = yes\n\t\t\t" + in_state(409, unit("Sibirskaya strelkovaya diviziya", 2, 0.2), "capital_scope = { " + unit("Sibirskaya strelkovaya diviziya", 2, 0.2) + " }"),
  ["FER_free_russia"], filt=ARMY)
F("FER_transbaikal_cossacks", "Забайкальское казачество", "Казаки Забайкалья и Амура не любят ни красных, ни генералов из Москвы, но за свою землю встанут все.",
  "generic_army_doctrines", 0, 2, "rus_cw2_cossack_template = yes\n\t\t\tcapital_scope = { " + unit("Kazachya diviziya", 2, 0.25) + " }\n\t\t\tarmy_experience = 15",
  ["FER_amur_riflemen"], filt=ARMY)
F("FER_vladivostok_fortress", "Владивостокская крепость", "Форты Владивостока строили против японцев ещё до 1904 года. Их снова приводят в порядок.",
  "generic_defence", 2, 2, in_state(408, "add_building_construction = { type = coastal_bunker level = 2 province = { all_provinces = yes limit_to_coastal = yes } instant_build = yes }\n\t\t\t\tadd_building_construction = { type = bunker level = 2 province = { all_provinces = yes } instant_build = yes }") + "\n\t\t\tadd_political_power = 25",
  ["FER_amur_riflemen"], filt=ARMY)
F("FER_army_of_free_russia", "Армия Свободной России", "Из стрелков, казаков и добровольцев складывается настоящая армия — со штабом, тылом и уставом.",
  "generic_army_doctrines", 1, 3, "add_ideas = fer_army_idea\n\t\t\tarmy_experience = 25", ["FER_transbaikal_cossacks", "FER_vladivostok_fortress"], filt=ARMY)
F("FER_pacific_fleet", "Тихоокеанская эскадра", "Корабли, оставшиеся во Владивостоке, — всё, что есть у Свободной России на море. Их надо сберечь.",
  "generic_navy_anchor", 3, 3, "navy_experience = 25\n\t\t\t" + in_state(408, "add_building_construction = { type = dockyard level = 1 instant_build = yes }") + "\n\t\t\t" + tech("naval_equipment", "FER_pacific_fleet", 0.5, 1),
  ["FER_vladivostok_fortress"], filt=ARMY)
F("FER_baikal_line", "Байкальский рубеж", "Между Байкалом и горами — единственная дорога на восток. Здесь красных и остановят.",
  "generic_defence", 0, 4, """every_owned_state = {
				limit = { any_neighbor_state = { NOT = { is_owned_by = ROOT } } }
				add_building_construction = { type = bunker level = 1 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }
			}
			add_ideas = fer_baikal_line_idea""", ["FER_army_of_free_russia"], filt=ARMY)
F("FER_officer_school", "Хабаровское училище", "Офицеры-фронтовики учат молодых: как воевать в тайге, зимой и без железной дороги.",
  "generic_army_doctrines", 2, 4, "army_experience = 30\n\t\t\t" + tech("land_doctrine", "FER_officer_school", 0.5, 1), ["FER_army_of_free_russia"], filt=ARMY)
F("FER_siberian_army", "Сибирская армия", "Добровольцы со всей Сибири идут во Владивосток: Свободная Россия — последняя надежда тех, кто не хочет ни хунты, ни комиссаров.",
  "generic_army_doctrines", 1, 5, "add_manpower = 30000\n\t\t\trus_militia_template = yes\n\t\t\tcapital_scope = { " + unit("Opolchenie", 4, 0.1) + " }\n\t\t\t" + eq("infantry_equipment_1", 3000),
  ["FER_baikal_line", "FER_officer_school"], filt=ARMY)

# --- экономика ---
F("FER_trans_siberian", "Транссиб — наша артерия", "Без железной дороги Дальний Восток умрёт. Мосты через Амур и тоннели у Байкала берут под охрану.",
  "generic_construct_infrastructure", 6, 1, """every_owned_state = {
				limit = { OR = { state = 408 state = 409 state = 563 state = 566 } }
				add_building_construction = { type = infrastructure level = 1 instant_build = yes }
			}""", ["FER_free_russia"], filt=IND)
F("FER_amur_gold", "Золото Амура", "Прииски Зеи, Бодайбо и Алдана дают золото — а золото покупает винтовки и хлеб.",
  "generic_production", 5, 2, "add_ideas = fer_gold_idea\n\t\t\tadd_political_power = 50", ["FER_trans_siberian"], filt=IND)
F("FER_vladivostok_port", "Порт Владивосток", "Через порт идут американское зерно, японские товары и всё, что Россия ещё может продать.",
  "generic_construct_civ_factory", 7, 2, in_state(408, "add_building_construction = { type = infrastructure level = 1 instant_build = yes }") + "\n\t\t\t" + civ(1), ["FER_trans_siberian"], filt=IND)
F("FER_kolyma", "Прииски Колымы", "На Колыме нашли золото и олово. Вольные артели старателей едут на север.",
  "generic_production2", 5, 3, in_state(874, "add_resource = { type = steel amount = 8 }") + "\n\t\t\t" + civ(1), ["FER_amur_gold"], filt=IND)
F("FER_khabarovsk_works", "Хабаровские заводы", "Арсенал и мастерские Хабаровска переходят на выпуск винтовок и патронов.",
  "generic_construct_mil_factory", 7, 3, mil(1) + "\n\t\t\t" + eq("infantry_equipment_1", 2000), ["FER_vladivostok_port"], filt=IND)
F("FER_sakhalin_oil", "Нефть Сахалина", "Северный Сахалин даёт нефть — немного, но для флота и грузовиков хватит.",
  "generic_oil_refinery", 8, 4, in_state(655, "add_resource = { type = oil amount = 6 }", "add_political_power = 50"), ["FER_vladivostok_port"], filt=IND)
F("FER_far_eastern_industry", "Дальневосточная промышленность", "Своя сталь, свои заводы — Дальний Восток больше не будет только сырьевой окраиной.",
  "generic_production2", 6, 4, civ(1) + "\n\t\t\t" + mil(1), ["FER_kolyma", "FER_khabarovsk_works"], filt=IND)
F("FER_pacific_trade", "Тихоокеанская торговля", "Пароходы из Сан-Франциско, Шанхая и Иокогамы — Владивосток становится свободным портом Тихого океана.",
  "generic_trade", 6, 5, "add_ideas = fer_pacific_trade_idea", ["FER_far_eastern_industry"], filt=IND)

# --- политика ---
F("FER_provisional_duma", "Временная дума", "Депутаты от Сибири и Дальнего Востока правят до выборов. Им верят, пока они не начнут цепляться за власть.",
  "generic_political_pressure", 11, 1, "add_political_power = 75\n\t\t\tadd_stability = 0.03", ["FER_free_russia"])
F("FER_prepare_elections", "Подготовка к выборам", "Списки избирателей, участки в каждом уезде, газеты всех партий. Выборы можно провести раньше срока.",
  "generic_political_rally", 11, 2, "set_country_flag = rus_fer_elections_ready\n\t\t\tadd_stability = 0.05", ["FER_provisional_duma"])
F("FER_boldyrev_government", "Правительство Болдырева", "Восточные кадеты победили. Генерал Болдырев обещает закон, порядок и возвращение в свободную Россию — но не в Россию генералов.",
  "generic_democracy", 10, 3, "add_political_power = 100\n\t\t\tadd_popularity = { ideology = democratic popularity = 0.10 }", ["FER_prepare_elections"], ["FER_dalrevkom"],
  avail="has_country_flag = rus_fer_democracy")
F("FER_dalrevkom", "Власть Дальревкома", "Дальревком взял власть. Порт, железная дорога и прииски объявлены народным достоянием.",
  "support_communism", 12, 3, "add_political_power = 100\n\t\t\tadd_popularity = { ideology = communism popularity = 0.10 }", ["FER_prepare_elections"], ["FER_boldyrev_government"],
  avail="has_country_flag = rus_fer_red")
F("FER_zemstvo", "Дальневосточное земство", "Уездные земства сами решают, где строить школы, дороги и больницы. Москва далеко — и это к лучшему.",
  "generic_political_pressure", 10, 4, "add_ideas = fer_zemstvo_idea", ["FER_boldyrev_government"])
F("FER_rule_of_law", "Закон и порядок", "Суд присяжных, свободная печать и никаких расстрелов без суда. Свободная Россия должна быть свободной.",
  "generic_democracy", 10, 5, "add_stability = 0.10\n\t\t\tadd_political_power = 50\n\t\t\tadd_popularity = { ideology = democratic popularity = 0.05 }", ["FER_zemstvo"])
F("FER_hope_of_russia", "Надежда России", "Во Владивосток бегут те, кто не хочет жить ни при хунте, ни при Троцком. Свободная Россия — пример для всей страны.",
  "generic_national_unity", 10, 6, "add_war_support = 0.10\n\t\t\tadd_manpower = 20000\n\t\t\tarmy_experience = 20", ["FER_rule_of_law"])
F("FER_red_partisans", "Красные партизаны", "Партизаны Приамурья выходят из тайги и вливаются в Народно-революционную армию.",
  "generic_allies_build_infantry", 12, 4, "add_ideas = fer_red_partisans_idea\n\t\t\tadd_manpower = 25000\n\t\t\trus_militia_template = yes\n\t\t\tcapital_scope = { " + unit("Opolchenie", 4, 0.1) + " }", ["FER_dalrevkom"], filt=ARMY)
F("FER_nationalize_ports", "Национализация портов и приисков", "Владивостокский порт, Амурские прииски и сахалинские промыслы переходят к государству.",
  "generic_construct_mil_factory", 12, 5, mil(2), ["FER_red_partisans"], filt=IND)
F("FER_peoples_army", "Народно-революционная армия", "Как в 1920 году: НРА Дальнего Востока — с комиссарами, бронепоездами и партизанами.",
  "generic_army_doctrines", 12, 6, "army_experience = 40\n\t\t\t" + tech("land_doctrine", "FER_peoples_army", 0.5, 1) + "\n\t\t\tadd_war_support = 0.10", ["FER_nationalize_ports"], filt=ARMY)

# --- дипломатия ---
F("FER_pacific_window", "Окно в Тихий океан", "Свободной России нужны друзья. По ту сторону океана — Америка, по эту — Япония.",
  "generic_scientific_exchange", 16, 1, "add_political_power = 50", ["FER_free_russia"])
F("FER_american_loans", "Американские займы", "Вашингтон не хочет видеть японцев во Владивостоке. Американские банки дают кредит, а пароходы привозят оружие.",
  "generic_dangerous_deal", 15, 2, eq("infantry_equipment_1", 3000) + "\n\t\t\t" + eq("support_equipment_1", 150) + """
			set_country_flag = rus_fer_us_friend
			if = {
				limit = { country_exists = USA }
				USA = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
				add_opinion_modifier = { target = USA modifier = rus_ideological_friend }
			}""", ["FER_pacific_window"], ["FER_japanese_concessions"], avail=NOT_RED)
F("FER_japanese_concessions", "Японские концессии", "Токио получает рыбные промыслы и лес, а взамен обещает не вмешиваться. Многие во Владивостоке называют это предательством.",
  "generic_dangerous_deal", 17, 2, """add_ideas = fer_japanese_concessions_idea
			set_country_flag = rus_fer_japan_friend
			if = {
				limit = { country_exists = JAP }
				diplomatic_relation = { country = JAP relation = non_aggression_pact active = yes }
				JAP = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
			}""", ["FER_pacific_window"], ["FER_american_loans"])
F("FER_armed_neutrality", "Вооружённый нейтралитет", "Свободная Россия ни на чьей стороне. Кто придёт к нам с оружием — встретит оружие.",
  "generic_defence", 16, 3, "add_ideas = fer_armed_neutrality_idea", [("FER_american_loans", "FER_japanese_concessions")])
F("FER_russian_question", "Русский вопрос", "Война в России не вечна. С кем будет Владивосток, когда она кончится?",
  "generic_political_pressure", 16, 4, "add_political_power = 50", ["FER_armed_neutrality"], avail=NOT_RED)
F("FER_with_republic", "Плечом к плечу с Республикой", "Хунта пала, в Москве снова выборы. Теперь Свободной России есть за что воевать вместе с Республикой — против красных и чернорубашечников.",
  "generic_alliance", 15, 5, f"""remove_ideas = fer_armed_neutrality_idea
			remove_ideas = rus_fer_temporary_independence
			if = {{
				limit = {{ SOV = {{ is_faction_leader = yes }} is_in_faction = no }}
				SOV = {{ add_to_faction = ROOT }}
			}}
			else = {{
				give_military_access = SOV
				SOV = {{ give_military_access = ROOT }}
			}}
			if = {{
				limit = {{ {RED} = {{ exists = yes }} NOT = {{ has_war_with = {RED} }} SOV = {{ has_war_with = {RED} }} }}
				declare_war_on = {{ target = {RED} type = annex_everything }}
			}}
			if = {{
				limit = {{ country_exists = RSG NOT = {{ has_war_with = RSG }} SOV = {{ has_war_with = RSG }} }}
				declare_war_on = {{ target = RSG type = annex_everything }}
			}}""", ["FER_russian_question"], ["FER_siberian_republic"],
  avail=NO_JUNTA + "\n\t\t\tNOT = { has_war_with = SOV }")
F("FER_return_to_russia", "Возвращение в Россию", "Дальневосточное правительство выполнило свою задачу. Москва предлагает Владивостоку место в Думе.",
  "generic_national_unity", 15, 6, "country_event = { id = rus_cw2.60 days = 1 }", ["FER_with_republic"],
  avail=NO_JUNTA + "\n\t\t\tNOT = { has_war_with = SOV }")
F("FER_siberian_republic", "Сибирская республика", "Сибирские областники давно мечтали о своей республике. Зачем возвращаться в Россию, которая двадцать лет воюет сама с собой?",
  "generic_national_unity", 17, 5, """add_ideas = fer_regionalism_idea
			add_stability = 0.05
			every_state = {
				limit = { OR = { state = 574 state = 575 state = 571 state = 570 state = 578 state = 403 } NOT = { is_owned_by = ROOT } }
				add_claim_by = ROOT
			}""", ["FER_russian_question"], ["FER_with_republic"])
F("FER_liberate_siberia", "Освободить Сибирь", "Омск, Томск и Новониколаевск под властью Троцкого. Армия Свободной России идёт на запад.",
  "generic_more_territorial_claims", 17, 6, f"""add_war_support = 0.10
			army_experience = 20
			if = {{
				limit = {{ {RED} = {{ exists = yes }} NOT = {{ has_war_with = {RED} }} }}
				declare_war_on = {{ target = {RED} type = annex_everything }}
			}}""", ["FER_siberian_republic"])

TREE = ("focus_tree = {\n\tid = rus_fer_focus\n\n\tcountry = {\n\t\tfactor = 0\n\t}\n\n\tdefault = no\n"
        "\tcontinuous_focus_position = { x = 50 y = 1100 }\n\n" + "".join(FOC) + "}\n")
w("common/national_focus/rus_fer.txt", TREE)
L["rus_fer_focus"] = "Дальневосточная Россия"
L["rus_no_junta_tt"] = "В Москве нет военной хунты: Деникин отдал власть, выборы восстановлены"

# =====================================================================
# Духи
# =====================================================================
IDEAS = {
 "rus_fer_temporary_independence": ("rus_federal_state", "Временная независимость", "Владивосток не признаёт хунту в Москве и ни с кем не воюет, пока законная власть не восстановлена.",
    [("stability_factor", 0.05), ("political_power_gain", 0.10), ("war_support_factor", -0.05)]),
 "fer_army_idea": ("rus_army_of_the_republic", "Армия Свободной России", "Стрелки, казаки и добровольцы под одним командованием.",
    [("army_org_factor", 0.05), ("conscription_factor", 0.05)]),
 "fer_baikal_line_idea": ("rus_general_staff_idea", "Байкальский рубеж", "Единственная дорога на восток перекрыта.",
    [("army_defence_factor", 0.10), ("dig_in_speed_factor", 0.25)]),
 "fer_gold_idea": ("rus_foreign_concessions", "Золото Амура", "Золото приисков покупает оружие и хлеб.",
    [("political_power_gain", 0.10), ("consumer_goods_factor", -0.03)]),
 "fer_pacific_trade_idea": ("rus_foreign_concessions", "Тихоокеанская торговля", "Владивосток — свободный порт Тихого океана.",
    [("consumer_goods_factor", -0.05), ("production_speed_buildings_factor", 0.10)]),
 "fer_zemstvo_idea": ("rus_federal_state", "Дальневосточное земство", "Уезды сами решают свои дела.",
    [("stability_factor", 0.10), ("production_speed_buildings_factor", 0.05)]),
 "fer_red_partisans_idea": ("rus_red_guard_idea", "Красные партизаны", "Партизаны Приамурья в рядах НРА.",
    [("army_attack_factor", 0.05), ("conscription_factor", 0.10)]),
 "fer_japanese_concessions_idea": ("rus_foreign_concessions", "Японские концессии", "Японцы ловят рыбу и рубят лес — и не вмешиваются.",
    [("production_speed_buildings_factor", 0.10), ("stability_factor", -0.03)]),
 "fer_armed_neutrality_idea": ("rus_defenders_of_the_republic", "Вооружённый нейтралитет", "Ни на чьей стороне — но готовы ко всему.",
    [("army_defence_factor", 0.05), ("stability_factor", 0.05), ("war_support_factor", 0.05)]),
 "fer_regionalism_idea": ("rus_federal_state", "Сибирское областничество", "Сибирь — не колония Москвы, а свободная страна.",
    [("political_power_gain", 0.10), ("stability_factor", 0.05), ("war_support_factor", 0.05)]),
}
ib = "ideas = {\n\tcountry = {\n"
for k, (pic, n, d, mods) in IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tallowed = {{ original_tag = FER }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/ideas/RUS_fer_ideas.txt", ib + "\t}\n}\n")

# =====================================================================
# Привязки к cw2: дерево и дух при создании, снятие независимости при перевороте и воссоединении
# =====================================================================
CE = "common/scripted_effects/RUS_cw2_effects.txt"
e = rd(CE)
a = "rus_cw2_fer_setup = {\n"
if "tree = rus_fer_focus" not in e:
    e = e.replace(a, a + "\tload_focus_tree = { tree = rus_fer_focus keep_completed = no }\n\tadd_ideas = rus_fer_temporary_independence\n")
a = "rus_cw2_fer_coup = {\n"
if "remove_ideas = rus_fer_temporary_independence\n\tremove_ideas = fer_armed" not in e:
    e = e.replace(a, a + "\tremove_ideas = rus_fer_temporary_independence\n\tremove_ideas = fer_armed_neutrality_idea\n")
open(f"{M}/{CE}", "w", encoding="utf-8").write(e)

def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_fer_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{esc(v)}"\n' for k, v in L.items() if k != "rus_no_junta_tt"), bom=True)
print("fer: focuses", len(FOC), "ideas", len(IDEAS), "loc", len(L))
