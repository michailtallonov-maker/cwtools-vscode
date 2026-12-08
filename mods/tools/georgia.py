#!/usr/bin/env python3
"""Грузия во второй гражданской войне: дерево фокусов, события, персонажи.

Грузия восстаёт всегда и возглавляет Кавказскую коалицию. Игрок может перейти за неё в событии о восстании окраин.
Два пути: Закавказская федерация (мирное объединение с Арменией и Азербайджаном) или переворот Иосифа Джугашвили.

Запуск после cw2.py:  python3 -I tools/georgia.py democratic_russia
"""
import sys, os, re
from PIL import Image, ImageDraw

M = sys.argv[1]
L = {}
NS = "rus_geo"
G = "GFX_goal_"

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)
def rd(path): return open(f"{M}/{path}", encoding="utf-8-sig").read()

def civ(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}\n\t\t\t}}"
def mil(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = arms_factory size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = arms_factory level = {n} instant_build = yes }}\n\t\t\t}}"
def tech(cat, name, bonus=0.5, uses=1): return f"add_tech_bonus = {{ name = {name} bonus = {bonus} uses = {uses} category = {cat} }}"
def eq(t, n): return f"add_equipment_to_stockpile = {{ type = {t} amount = {n} producer = ROOT }}"
ARMY, IND, POL = "FOCUS_FILTER_ARMY_XP", "FOCUS_FILTER_INDUSTRY", "FOCUS_FILTER_POLITICAL"

FOC = []
def F(fid, name, desc, icon, x, y, eff, pre=(), mx=(), avail=None, cost=7, filt=POL, ai=None, bypass=None):
    s = f"\tfocus = {{\n\t\tid = {fid}\n\t\ticon = {G}{icon}\n\t\tx = {x}\n\t\ty = {y}\n\t\tcost = {cost}\n"
    for p in pre:
        s += "\t\tprerequisite = { " + " ".join(f"focus = {q}" for q in (p if isinstance(p, tuple) else (p,))) + " }\n"
    if mx: s += "\t\tmutually_exclusive = { " + " ".join(f"focus = {q}" for q in mx) + " }\n"
    if avail: s += f"\t\tavailable = {{\n\t\t\t{avail}\n\t\t}}\n"
    if bypass: s += f"\t\tbypass = {{\n\t\t\t{bypass}\n\t\t}}\n"
    s += f"\t\tsearch_filters = {{ {filt} }}\n"
    if ai: s += f"\t\tai_will_do = {{ {ai} }}\n"
    s += f"\t\tcompletion_reward = {{\n\t\t\t{eff}\n\t\t}}\n\t}}\n"
    L[fid] = name; L[fid + "_desc"] = desc
    FOC.append(s)

GEO_STATES = "OR = { state = 231 state = 826 }"
FORTS = """every_owned_state = {
				limit = { is_core_of = ROOT }
				add_building_construction = { type = bunker level = 2 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }
			}"""

# --- корень ---
F("GEO_independence", "Демократическая Республика Грузия", "Россия снова распалась, и Тифлис снова свободен. Как в 1918 году, Учредительное собрание провозглашает независимость Грузии — теперь её надо отстоять.",
  "generic_national_unity", 9, 0, "add_political_power = 100\n\t\t\tadd_war_support = 0.10\n\t\t\tadd_stability = 0.05", cost=5)

# --- армия ---
F("GEO_peoples_guard", "Народная гвардия", "Рабочие дружины Валико Джугели — опора республики. Гвардейцы первыми идут на перевалы.",
  "generic_allies_build_infantry", 1, 1, "add_ideas = geo_peoples_guard_idea\n\t\t\tadd_manpower = 15000", ["GEO_independence"], filt=ARMY)
F("GEO_mountain_riflemen", "Горные стрелки", "Горцы Сванетии и Тушетии знают каждую тропу на перевалах.",
  "generic_army_doctrines", 0, 2, "army_experience = 25\n\t\t\t" + tech("land_doctrine", "GEO_mountain_riflemen", 0.5, 1), ["GEO_peoples_guard"], filt=ARMY)
F("GEO_tsarist_officers", "Офицеры старой армии", "Генералы Мазниашвили и Чолокашвили, служившие ещё царю, присягают республике.",
  "generic_army_doctrines", 2, 2, """army_experience = 30
			if = {
				limit = { NOT = { has_character = GEO_RUS_giorgi_mazniashvili } }
				recruit_character = GEO_RUS_giorgi_mazniashvili
			}
			if = {
				limit = { NOT = { has_character = GEO_RUS_kakutsa_cholokashvili } }
				recruit_character = GEO_RUS_kakutsa_cholokashvili
			}""", ["GEO_peoples_guard"], filt=ARMY)
F("GEO_pass_fortifications", "Крепости на перевалах", "Военно-Грузинская дорога и Мамисонский перевал перекрыты дотами.",
  "generic_defence", 0, 3, FORTS + "\n\t\t\tadd_ideas = geo_mountain_fortress_idea", ["GEO_mountain_riflemen"], filt=ARMY)
F("GEO_batumi_artillery", "Батумская артиллерия", "Береговые батареи Батума снимают с позиций и везут на фронт.",
  "generic_army_artillery", 2, 3, eq("artillery_equipment_1", 250) + "\n\t\t\t" + eq("support_equipment_1", 150), ["GEO_tsarist_officers"], filt=ARMY)
F("GEO_defend_motherland", "Защитим Родину", "Ни шагу назад: за нами Тифлис, Мцхета и Гелати.",
  "generic_defence", 1, 4, "add_ideas = geo_defend_motherland_idea\n\t\t\t" + eq("infantry_equipment_1", 2000), ["GEO_pass_fortifications", "GEO_batumi_artillery"], filt=ARMY)
F("GEO_georgian_army", "Грузинская армия", "Из гвардии, ополчения и офицеров — регулярная армия маленькой, но гордой страны.",
  "generic_army_doctrines", 1, 5, "army_experience = 50\n\t\t\t" + tech("infantry_weapons", "GEO_georgian_army", 0.5, 1) + "\n\t\t\tadd_manpower = 20000", ["GEO_defend_motherland"], filt=ARMY)

# --- экономика ---
F("GEO_land_reform", "Земельная реформа", "Меньшевики раздают крестьянам помещичьи земли — без выкупа, но и без колхозов.",
  "generic_trade", 5, 1, "add_stability = 0.05\n\t\t\tadd_political_power = 50\n\t\t\tadd_popularity = { ideology = democratic popularity = 0.05 }", ["GEO_independence"], filt=IND)
F("GEO_chiatura", "Чиатурский марганец", "Половина марганца мира добывается в Чиатуре. Сталь Европы нуждается в Грузии.",
  "generic_production", 4, 2, "231 = { add_resource = { type = steel amount = 12 } }\n\t\t\tadd_political_power = 25", ["GEO_land_reform"], filt=IND)
F("GEO_batumi_port", "Порт Батуми", "Батум — ворота Кавказа к Чёрному морю.",
  "generic_construct_infrastructure", 6, 2, "231 = {\n\t\t\t\tadd_building_construction = { type = infrastructure level = 1 instant_build = yes }\n\t\t\t}\n\t\t\t" + civ(1), ["GEO_land_reform"], filt=IND)
F("GEO_tiflis_workshops", "Тифлисские мастерские", "Железнодорожные мастерские Тифлиса переходят на выпуск оружия.",
  "generic_construct_mil_factory", 4, 3, mil(1) + "\n\t\t\t" + eq("infantry_equipment_1", 1500), ["GEO_chiatura"], filt=IND)
F("GEO_baku_transit", "Транзит бакинской нефти", "Нефтепровод Баку — Батум снова работает, и Грузия берёт плату за каждый баррель.",
  "generic_oil_refinery", 6, 3, civ(1) + "\n\t\t\tadd_political_power = 50", ["GEO_batumi_port"], filt=IND)
F("GEO_georgian_industry", "Грузинская промышленность", "Гидростанции на Куре, заводы в Рустави и Кутаиси.",
  "generic_production2", 5, 4, civ(1) + "\n\t\t\t" + mil(1), ["GEO_tiflis_workshops", "GEO_baku_transit"], filt=IND)
F("GEO_wine_and_tea", "Вино и чай", "Кахетинское вино и чай Гурии идут на экспорт в Европу.",
  "generic_trade", 5, 5, "add_ideas = geo_export_idea", ["GEO_georgian_industry"], filt=IND)

# --- дипломатия ---
F("GEO_coalition_leader", "Во главе коалиции", "Тифлис — столица свободного Кавказа. Армения и Азербайджан должны держаться вместе с Грузией.",
  "generic_alliance", 16, 1, """add_war_support = 0.05
			if = {
				limit = { is_in_faction = no }
				set_rule = { can_create_factions = yes }
				create_faction_from_template = faction_template_rus_caucasus
			}
			if = {
				limit = { is_faction_leader = yes }
				every_country = {
					limit = { OR = { tag = ARM tag = AZR } exists = yes is_in_faction = no NOT = { has_war_with = ROOT } }
					set_rule = { can_join_factions = yes }
					ROOT = { add_to_faction = PREV }
					if = {
						limit = { has_country_flag = rus_cw_faction_locked }
						set_rule = { can_join_factions = no }
					}
				}
			}
			if = {
				limit = { has_country_flag = rus_cw_faction_locked }
				set_rule = { can_create_factions = no }
			}""", ["GEO_independence"])
F("GEO_entente_help", "Помощь Антанты", "Лондон и Париж не хотят, чтобы бакинская нефть досталась русским: пароходы с оружием идут в Батум.",
  "generic_dangerous_deal", 15, 2, eq("infantry_equipment_1", 2500) + "\n\t\t\t" + eq("support_equipment_1", 100) + """
			every_country = {
				limit = { OR = { tag = ENG tag = FRA } exists = yes }
				add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend }
			}""", ["GEO_coalition_leader"])
F("GEO_turkish_treaty", "Договор с Турцией", "Анкара обещает не трогать Батум, если Грузия не будет мешать ей в Карсе.",
  "generic_scientific_exchange", 17, 2, """if = {
				limit = { country_exists = TUR }
				diplomatic_relation = { country = TUR relation = non_aggression_pact active = yes }
				TUR = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
			}
			add_political_power = 50""", ["GEO_coalition_leader"])
F("GEO_emigre_volunteers", "Добровольцы из эмиграции", "Грузины Парижа, Стамбула и Берлина возвращаются защищать родину.",
  "generic_allies_build_infantry", 15, 3, "add_manpower = 20000\n\t\t\tarmy_experience = 20", ["GEO_entente_help"], filt=ARMY)
F("GEO_peace_with_republic", "Мир с Республикой", "Временному правительству в Москве хватает своих врагов. Тифлис предлагает мир: Грузия не пойдёт на север, если Россия не пойдёт на юг.",
  "generic_scientific_exchange", 17, 3, """if = {
				limit = { has_war_with = SOV }
				white_peace = SOV
			}
			add_stability = 0.05""", ["GEO_turkish_treaty"],
  avail="OR = {\n\t\t\t\tNOT = { country_exists = SOV }\n\t\t\t\tSOV = { has_war_with = RSG }\n\t\t\t\tNOT = { has_war_with = SOV }\n\t\t\t}")

# --- политика: судьба Кавказа ---
F("GEO_constituent_assembly", "Учредительное собрание", "Меньшевики Жордании получили большинство, но в рабочих кварталах Тифлиса и в порту Батума сильны большевики.",
  "generic_political_pressure", 9, 1, "add_political_power = 75\n\t\t\tadd_stability = 0.03", ["GEO_independence"])
F("GEO_future_of_caucasus", "Будущее Кавказа", "Маленьким республикам не выжить поодиночке. Объединиться с соседями — или отдать власть тем, кто обещает железную руку?",
  "generic_political_pressure", 9, 2, "add_political_power = 50", ["GEO_constituent_assembly"])
PATH = ["GEO_tiflis_conference", "GEO_bolshevik_underground"]
# федерация
F(PATH[0], "Тифлисская конференция", "Жордания, Качазнуни и Расулзаде садятся за один стол: пора вернуться к идее Закавказской федерации 1918 года.",
  "generic_alliance", 8, 3, "add_political_power = 50\n\t\t\tadd_popularity = { ideology = democratic popularity = 0.05 }", ["GEO_future_of_caucasus"], [PATH[1]], ai="factor = 3")
F("GEO_federal_treaty", "Федеративный договор", "Общая армия, общая таможня и общий Сейм; каждый народ сохраняет язык, школу и правительство. Армения и Азербайджан должны дать согласие.",
  "generic_scientific_exchange", 8, 4, """every_country = {
				limit = { OR = { tag = ARM tag = AZR } exists = yes NOT = { has_war_with = ROOT } }
				country_event = { id = rus_geo.1 days = 1 }
			}""", [PATH[0]],
  avail="any_country = {\n\t\t\t\tOR = { tag = ARM tag = AZR }\n\t\t\t\texists = yes\n\t\t\t\tNOT = { has_war_with = ROOT }\n\t\t\t}")
F("GEO_transcaucasian_federation", "Закавказская федерация", "В Тифлисе поднят флаг Закавказской Демократической Федеративной Республики: от Батума до Баку — одна страна.",
  "generic_national_unity", 8, 5, "rus_geo_federation = yes", ["GEO_federal_treaty"],
  avail="custom_trigger_tooltip = {\n\t\t\t\ttooltip = GEO_federation_tt\n\t\t\t\tNOT = { country_exists = ARM }\n\t\t\t\tNOT = { country_exists = AZR }\n\t\t\t}")
L["GEO_federation_tt"] = "Армения и Азербайджан вошли в федерацию (или больше не существуют)"
F("GEO_common_seim", "Закавказский Сейм", "Депутаты трёх народов заседают в одном зале — и пока ещё не стреляют друг в друга.",
  "generic_political_pressure", 7, 6, "add_stability = 0.10\n\t\t\tadd_political_power = 100", ["GEO_transcaucasian_federation"])
F("GEO_federal_army", "Федеральная армия", "Грузинские, армянские и азербайджанские полки под общим командованием.",
  "generic_army_doctrines", 9, 6, "army_experience = 50\n\t\t\tadd_manpower = 40000\n\t\t\t" + tech("land_doctrine", "GEO_federal_army", 0.5, 1), ["GEO_transcaucasian_federation"], filt=ARMY)
F("GEO_baku_oil", "Нефть Баку — Федерации", "Бакинские промыслы работают на всю федерацию: нефть, деньги и заводы.",
  "generic_oil_refinery", 7, 7, civ(2) + "\n\t\t\t" + mil(1), ["GEO_common_seim"], filt=IND)
F("GEO_caucasian_shield", "Кавказский щит", "Ни одна русская армия больше не перейдёт Кавказский хребет.",
  "generic_defence", 9, 7, FORTS + "\n\t\t\tadd_ideas = geo_caucasian_shield_idea", ["GEO_federal_army"], filt=ARMY)
F("GEO_north_caucasus", "Горская республика", "Чеченцы, ингуши, осетины и кабардинцы зовут федерацию на помощь против Москвы.",
  "generic_more_territorial_claims", 8, 8, """if = {
				limit = { country_exists = RSG }
				create_wargoal = { type = take_state_focus target = RSG generator = { 821 827 828 232 } }
			}
			add_war_support = 0.10""", ["GEO_baku_oil", "GEO_caucasian_shield"])
# Коба
F(PATH[1], "Большевистское подполье", "В Тифлисе и Батуме снова печатают листовки. Старые товарищи вспоминают Кобу — экспроприатора 1907 года.",
  "generic_propaganda", 12, 3, "add_popularity = { ideology = communism popularity = 0.15 }\n\t\t\tadd_stability = -0.05", ["GEO_future_of_caucasus"], [PATH[0]], ai="factor = 1")
F("GEO_return_of_koba", "Возвращение Кобы", "Иосиф Джугашвили, рассорившийся с Троцким и сосланный из партии, тайно приезжает в Тифлис. Он обещает рабочим хлеб, а меньшевикам — пулю.",
  "generic_political_pressure", 12, 4, """if = {
				limit = { NOT = { has_character = GEO_RUS_joseph_dzhugashvili } }
				recruit_character = GEO_RUS_joseph_dzhugashvili
			}
			add_popularity = { ideology = communism popularity = 0.15 }""", [PATH[1]])
F("GEO_koba_coup", "Переворот Кобы", "Ночью рабочие дружины занимают Тифлис. Жордания бежит в Батум, а над дворцом наместника поднято красное знамя.",
  "support_communism", 12, 5, "country_event = { id = rus_geo.10 days = 1 }", ["GEO_return_of_koba"])
F("GEO_end_mensheviks", "Конец меньшевиков", "Меньшевиков арестовывают в Тифлисе и в Кутаиси. Народная гвардия переподчинена ЧК.",
  "oppression", 11, 6, """add_stability = 0.10
			add_political_power = 100
			if = {
				limit = { has_character = GEO_RUS_noe_zhordania }
				retire_character = GEO_RUS_noe_zhordania
			}
			remove_ideas = geo_peoples_guard_idea""", ["GEO_koba_coup"])
F("GEO_red_industrialization", "Индустриализация Кавказа", "Пятилетка по-грузински: Рустави, Зестафони и Ткибули станут городами металла и угля.",
  "generic_production", 13, 6, mil(2) + "\n\t\t\t" + civ(1), ["GEO_koba_coup"], filt=IND)
F("GEO_peace_with_trotsky", "Перемирие с Троцким", "Коба ненавидит Троцкого, но сейчас Советской России и Красной Грузии воевать незачем.",
  "generic_scientific_exchange", 15, 6, """if = {
				limit = { event_target:rus_red_state = { exists = yes } has_war_with = event_target:rus_red_state }
				white_peace = event_target:rus_red_state
			}
			add_political_power = 50""", ["GEO_koba_coup"])
F("GEO_red_caucasus", "Красный Кавказ", "Армения и Азербайджан будут советскими — добровольно или силой.",
  "generic_occupy_states_ongoing_war", 12, 7, """every_country = {
				limit = { OR = { tag = ARM tag = AZR } exists = yes NOT = { has_government = communism } }
				ROOT = { create_wargoal = { type = annex_everything target = PREV } }
			}
			add_war_support = 0.10
			army_experience = 25""", ["GEO_end_mensheviks", "GEO_red_industrialization"])
F("GEO_man_of_steel", "Человек из стали", "Джугашвили всё чаще подписывается «Сталин». Портреты вождя висят в каждой конторе от Батума до Баку.",
  "support_communism", 12, 8, "add_ideas = geo_man_of_steel_idea", ["GEO_red_caucasus"])
F("GEO_road_to_moscow", "Дорога на Москву", "Кавказ — только начало. Коба смотрит на север: Ростов, Царицын — и Кремль.",
  "generic_more_territorial_claims", 12, 9, """if = {
				limit = { country_exists = RSG }
				create_wargoal = { type = take_state_focus target = RSG generator = { 821 827 828 232 235 234 } }
			}
			add_war_support = 0.10""", ["GEO_man_of_steel"])

TREE = ("focus_tree = {\n\tid = rus_georgia_focus\n\n\tcountry = {\n\t\tfactor = 0\n\t}\n\n\tdefault = no\n"
        "\tcontinuous_focus_position = { x = 50 y = 1300 }\n\n" + "".join(FOC) + "}\n")
w("common/national_focus/rus_georgia.txt", TREE)
L["rus_georgia_focus"] = "Грузия"

# =====================================================================
# Эффекты, события, идеи, персонажи
# =====================================================================
w("common/scripted_effects/RUS_georgia_effects.txt", """# Грузия во второй гражданской войне (генерируется tools/georgia.py)
# Закавказская федерация
rus_geo_federation = {
	set_country_flag = rus_geo_federation
	set_cosmetic_tag = RUS_TRANSCAUCASIA
	add_ideas = geo_federation_idea
	add_stability = 0.05
	every_owned_state = {
		limit = { OR = { is_core_of = ARM is_core_of = AZR } }
		add_core_of = GEO
	}
}
# Переворот Кобы
rus_geo_koba_takes_power = {
	set_country_flag = rus_geo_koba
	set_cosmetic_tag = RUS_RED_GEORGIA
	set_politics = { ruling_party = communism elections_allowed = no }
	set_popularities = {
		communism = 60
		democratic = 25
		neutrality = 10
		fascism = 5
	}
	set_party_name = { ideology = communism long_name = GEO_bolsheviks_long name = GEO_bolsheviks }
	if = {
		limit = { NOT = { has_character = GEO_RUS_joseph_dzhugashvili } }
		recruit_character = GEO_RUS_joseph_dzhugashvili
	}
	promote_character = GEO_RUS_joseph_dzhugashvili
	# демократическая коалиция распадается
	if = {
		limit = { is_faction_leader = yes }
		dismantle_faction = yes
	}
	else_if = {
		limit = { is_in_faction = yes }
		leave_faction = yes
	}
	add_stability = -0.10
	add_war_support = 0.10
}
""")

EV = []
def ev(n, title, desc, pic, opts):
    k = f"{NS}.{n}"
    s = f"country_event = {{\n\tid = {k}\n\ttitle = {k}.t\n\tdesc = {k}.d\n\tpicture = GFX_report_event_{pic}\n\tis_triggered_only = yes\n"
    L[f"{k}.t"] = title; L[f"{k}.d"] = desc
    for i, (txt, eff, ai) in enumerate(opts):
        key = f"{k}.{'abcd'[i]}"; L[key] = txt
        s += f"\toption = {{\n\t\tname = {key}\n"
        if ai is not None: s += f"\t\tai_chance = {{ {ai} }}\n"
        if eff: s += "\t\t" + eff.replace("\n", "\n\t\t") + "\n"
        s += "\t}\n"
    EV.append(s + "}\n")
ev(1, "Предложение Тифлиса",
   "Грузинское правительство предлагает создать Закавказскую федерацию: общая армия, общий Сейм и общая таможня, а языки, школы и местные правительства — свои. Вместе три народа выстоят против России; поодиночке их раздавят.",
   "generic_read_write",
   [("Войти в федерацию", "FROM = { country_event = { id = rus_geo.2 days = 1 } }\nFROM = { annex_country = { target = ROOT transfer_troops = yes } }",
     "base = 70\n\t\t\tmodifier = { factor = 2 is_in_faction_with = FROM }\n\t\t\tmodifier = { factor = 0 has_government = communism }"),
    ("Сохранить независимость", "FROM = { country_event = { id = rus_geo.3 days = 1 } }", "base = 30")])
ev(2, "Соседи согласились",
   "[FROM.GetNameDefCap] входит в Закавказскую федерацию. Её армия и земли теперь наши.",
   "generic_read_write", [("Добро пожаловать!", "add_stability = 0.03", None)])
ev(3, "Соседи отказались",
   "[FROM.GetNameDefCap] отказывается входить в федерацию. В Тифлисе говорят, что упрямцев придётся убеждать иначе.",
   "generic_read_write",
   [("Убедить силой", "create_wargoal = { type = annex_everything target = FROM }", "base = 50"),
    ("Оставить их в покое", "add_political_power = 25\nset_country_flag = rus_geo_fed_refused", "base = 50")])
ev(10, "Красный Тифлис",
   "Рабочие дружины заняли вокзал, почтамт и дворец наместника. Учредительное собрание разогнано, Жордания бежал. На балконе — невысокий рябой человек в шинели: §YИосиф Джугашвили§!. «Грузия будет советской, а Кавказ — красным».\n\n"
   "Кавказская коалиция распалась: Армения и Азербайджан не пойдут за большевиками.",
   "generic_riot", [("Вся власть Советам!", "rus_geo_koba_takes_power = yes", None)])
w("events/RUS_georgia.txt", f"add_namespace = {NS}\n\n" + "\n".join(EV))

IDEAS = {
 "geo_peoples_guard_idea": ("rus_defenders_of_the_republic", "Народная гвардия", "Рабочие дружины, верные социал-демократам.",
    [("army_org_factor", 0.05), ("conscription_factor", 0.10)]),
 "geo_mountain_fortress_idea": ("rus_general_staff_idea", "Крепость Кавказ", "Перевалы перекрыты дотами.",
    [("army_defence_factor", 0.10), ("dig_in_speed_factor", 0.25)]),
 "geo_defend_motherland_idea": ("rus_army_of_the_republic", "Защитим Родину", "Каждый грузин — солдат.",
    [("army_defence_factor", 0.05), ("war_support_factor", 0.10), ("max_dig_in", 3)]),
 "geo_export_idea": ("rus_foreign_concessions", "Вино и чай на экспорт", "Кахетинское вино и гурийский чай приносят валюту.",
    [("consumer_goods_factor", -0.05), ("political_power_gain", 0.10)]),
 "geo_federation_idea": ("rus_federal_state", "Закавказская федерация", "Три народа — одна республика.",
    [("stability_factor", 0.05), ("production_speed_buildings_factor", 0.10), ("conscription_factor", 0.05)]),
 "geo_caucasian_shield_idea": ("rus_general_staff_idea", "Кавказский щит", "Ни одна армия не перейдёт хребет.",
    [("army_defence_factor", 0.10), ("army_org_factor", 0.05)]),
 "geo_man_of_steel_idea": ("rus_red_guard_idea", "Человек из стали", "Культ Кобы: страх и дисциплина.",
    [("political_power_gain", 0.15), ("stability_factor", 0.10), ("army_attack_factor", 0.05), ("research_speed_factor", -0.03)]),
}
ib = "ideas = {\n\tcountry = {\n"
for k, (pic, n, d, mods) in IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tallowed = {{ original_tag = GEO }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/ideas/RUS_georgia_ideas.txt", ib + "\t}\n}\n")

CH = [("GEO_RUS_joseph_dzhugashvili", "Иосиф Джугашвили", "civilian", "country_leader = {\n\t\t\tideology = stalinism\n\t\t\texpire = \"1965.1.1.1\"\n\t\t\tid = -1\n\t\t}"),
      ("GEO_RUS_giorgi_mazniashvili", "Георгий Мазниашвили", "army",
       "corps_commander = {\n\t\t\ttraits = { infantry_officer }\n\t\t\tskill = 3\n\t\t\tattack_skill = 3\n\t\t\tdefense_skill = 3\n\t\t\tplanning_skill = 2\n\t\t\tlogistics_skill = 2\n\t\t}"),
      ("GEO_RUS_kakutsa_cholokashvili", "Какуца Чолокашвили", "army",
       "corps_commander = {\n\t\t\ttraits = { cavalry_officer }\n\t\t\tskill = 2\n\t\t\tattack_skill = 3\n\t\t\tdefense_skill = 2\n\t\t\tplanning_skill = 1\n\t\t\tlogistics_skill = 2\n\t\t}")]
cs = "characters = {\n"
for cid, n, kind, role in CH:
    cs += (f"\t{cid} = {{\n\t\tname = {cid}\n\t\tportraits = {{\n\t\t\t{kind} = {{\n\t\t\t\tlarge = \"gfx/leaders/RUS/{cid}.dds\"\n"
           f"\t\t\t\tsmall = \"gfx/leaders/RUS/small/{cid}.dds\"\n\t\t\t}}\n\t\t}}\n\t\t{role}\n\t}}\n")
    L[cid] = n
w("common/characters/RUS_georgia_characters.txt", cs + "}\n")
L.update({"GEO_bolsheviks": "Большевики", "GEO_bolsheviks_long": "Коммунистическая партия Грузии (большевиков)"})

# косметические теги
COS = {"RUS_TRANSCAUCASIA": ("Закавказская федерация", "Закавказская Демократическая Федеративная Республика", "закавказский", (150, 60, 60)),
       "RUS_RED_GEORGIA": ("Советская Грузия", "Грузинская Социалистическая Советская Республика", "грузинский", (170, 20, 40))}
CP = f"{M}/common/countries/cosmetic.txt"
c = open(CP, encoding="utf-8-sig").read()
c = re.sub(r"\n# --- РДФР: Грузия ---\n.*?# --- конец Грузии ---\n", "\n", c, flags=re.S)
c = c.rstrip() + "\n\n# --- РДФР: Грузия ---\n"
for k, (n, dn, adj, col) in COS.items():
    c += f"{k} = {{\n\tcolor = rgb {{ {col[0]} {col[1]} {col[2]} }}\n\tcolor_ui = rgb {{ {min(255, col[0] + 50)} {min(255, col[1] + 50)} {min(255, col[2] + 50)} }}\n}}\n"
    for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
        L[k + ide] = n; L[k + ide + "_DEF"] = dn; L[k + ide + "_ADJ"] = adj
c += "# --- конец Грузии ---\n"
open(CP, "w", encoding="utf-8").write(c)
def f_tcf(W, H):   # жёлто-чёрно-красный флаг ЗДФР 1918 года
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for i, col in enumerate(((255, 205, 0), (20, 20, 20), (200, 20, 30))):
        d.rectangle([0, H * i / 3, W, H * (i + 1) / 3], fill=col + (255,))
    return im
def f_red(W, H):
    im = Image.new("RGBA", (W, H), (190, 10, 30, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * 0.35, H * 0.4], fill=(140, 0, 20, 255))
    d.rectangle([0, H * 0.8, W, H * 0.86], fill=(40, 70, 200, 255))
    return im
for sub, (fw, fh) in {"": (82, 52), "medium": (41, 26), "small": (10, 7)}.items():
    dd = os.path.join(M, "gfx/flags", sub); os.makedirs(dd, exist_ok=True)
    for k, f in (("RUS_TRANSCAUCASIA", f_tcf), ("RUS_RED_GEORGIA", f_red)):
        im = f(82, 52)
        if sub: im = im.resize((fw, fh), Image.LANCZOS)
        for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
            im.save(os.path.join(dd, k + ide + ".tga"))

# =====================================================================
# Привязки: дерево при восстании, выбор «играть за Грузию»
# =====================================================================
CE = "common/scripted_effects/RUS_cw2_effects.txt"
e = rd(CE)
a = "rus_cw2_geo_republic = {\n"
if "rus_georgia_focus" not in e:
    e = e.replace(a, a + "\tload_focus_tree = { tree = rus_georgia_focus keep_completed = no }\n")
    open(f"{M}/{CE}", "w", encoding="utf-8").write(e)
EP = "events/RUS_civil_war.txt"
e = rd(EP)
i = e.index("\tid = rus_civilwar.11\n"); j = e.index("\n}\n", i)
if "rus_civilwar.11.b" not in e[i:j]:
    e = e[:j] + """
	option = {
		name = rus_civilwar.11.b
		trigger = { original_tag = RSG country_exists = GEO GEO = { has_country_flag = rus_sep_risen } }
		ai_chance = { base = 0 }
		GEO = { change_tag_from = ROOT }
	}""" + e[j:]
    open(f"{M}/{EP}", "w", encoding="utf-8").write(e)
L["rus_civilwar.11.b"] = "Уехать в Тифлис: играть за Грузию"

def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_georgia_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{esc(v)}"\n' for k, v in L.items()), bom=True)
print("georgia: focuses", len(FOC), "events", len(EV), "loc", len(L))
