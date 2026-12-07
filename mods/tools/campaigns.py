# Предвыборные кампании: общероссийские и в автономиях. Действуют только до ближайших выборов.
import sys, re
M = sys.argv[1]
SE = f"{M}/common/scripted_effects/RUS_scripted_effects.txt"
ST = f"{M}/common/scripted_triggers/RUS_scripted_triggers.txt"
PARTIES = ["kadets","esers","agrarians","patriots"]
PN = {"kadets":"Кадеты","esers":"Правые эсеры","agrarians":"Аграрная партия","patriots":"ВПС"}
PGEN = {"kadets":"Кадетов","esers":"правых эсеров","agrarians":"Аграрной партии","patriots":"ВПС"}
IDEO = {"kadets":"democratic","esers":"democratic","agrarians":"neutrality","patriots":"neutrality"}
MAXC = 3
L = {}

# --- триггер сезона кампании: 1 декабря — 1 июня перед плановыми выборами ---
st = open(ST, encoding="utf-8").read()
st = re.sub(r"\n# Сезон предвыборной кампании.*?\n# Конец сезона\n", "\n", st, flags=re.S)
ors = "\n".join(f"\t\t\t\t\tAND = {{ date > {y-1}.11.30 date < {y}.6.2 }}" for y in range(1937, 1966, 4))
st = st.rstrip("\n") + f"""

# Сезон предвыборной кампании (генерируется tools/campaigns.py)
rus_campaign_season = {{
	custom_trigger_tooltip = {{
		tooltip = rus_campaign_season_tt
		OR = {{
			has_country_flag = rus_postwar_election_scheduled
			AND = {{
				NOT = {{ has_country_flag = rus_elections_postponed }}
				OR = {{
{ors}
				}}
			}}
		}}
	}}
}}
# Конец сезона
"""
open(ST, "w", encoding="utf-8").write(st)

# --- эффекты ---
se = open(SE, encoding="utf-8").read()
# временный учёт кампаний при подсчёте Думы
if "rus_camp_dem" not in se:
    se = se.replace("""	set_temp_variable = { rus_dem_seats = rus_dem }""", """	# предвыборные кампании: ±2% голосов между демократами и нейтралами за каждую кампанию
	set_temp_variable = { rus_camp_dem = rus_camp_kadets }
	add_to_temp_variable = { rus_camp_dem = rus_camp_esers }
	subtract_from_temp_variable = { rus_camp_dem = rus_camp_agrarians }
	subtract_from_temp_variable = { rus_camp_dem = rus_camp_patriots }
	multiply_temp_variable = { rus_camp_dem = 0.02 }
	multiply_temp_variable = { rus_camp_dem = rus_tot }
	add_to_temp_variable = { rus_dem = rus_camp_dem }
	clamp_temp_variable = { var = rus_dem min = 0 max = rus_tot }
	# и ±4% доли внутри идеологии
	set_temp_variable = { rus_ks = rus_camp_kadets }
	subtract_from_temp_variable = { rus_ks = rus_camp_esers }
	multiply_temp_variable = { rus_ks = 0.04 }
	add_to_temp_variable = { rus_ks = rus_kadet_share }
	clamp_temp_variable = { var = rus_ks min = 0.1 max = 0.9 }
	set_temp_variable = { rus_as = rus_camp_agrarians }
	subtract_from_temp_variable = { rus_as = rus_camp_patriots }
	multiply_temp_variable = { rus_as = 0.04 }
	add_to_temp_variable = { rus_as = rus_agrarian_share }
	clamp_temp_variable = { var = rus_as min = 0.1 max = 0.9 }

	set_temp_variable = { rus_dem_seats = rus_dem }""")
    se = se.replace("multiply_variable = { rus_duma_kadets = rus_kadet_share }", "multiply_variable = { rus_duma_kadets = rus_ks }")
    se = se.replace("multiply_variable = { rus_duma_agrarians = rus_agrarian_share }", "multiply_variable = { rus_duma_agrarians = rus_as }")
se = re.sub(r"\n# Кампании \(генерируется[^)]*\).*?# Конец кампаний\n", "\n", se, flags=re.S)
RESET_OLD = reset = "rus_campaign_reset = {\n\trus_campaign_events_reset = yes\n" + "".join(f"\tset_variable = {{ rus_camp_{p} = 0 }}\n" for p in PARTIES) + "}\n"
se = se.rstrip("\n") + "\n\n# Кампании (генерируется tools/campaigns.py)\n" + reset + "# Конец кампаний\n"
if "rus_campaign_reset = yes" not in se:
    se = se.replace("\trus_regions_init = yes\n", "\trus_regions_init = yes\n\trus_campaign_reset = yes\n", 1)
open(SE, "w", encoding="utf-8").write(se)

# сброс после общероссийских выборов
ep = f"{M}/events/RUS_elections.txt"
e = open(ep, encoding="utf-8").read()
if "rus_campaign_reset = yes" not in e:
    e = e.replace("\t\trus_leaders_post_election = yes\n", "\t\trus_leaders_post_election = yes\n\t\trus_campaign_reset = yes\n", 1)
open(ep, "w", encoding="utf-8").write(e)

# --- убрать старые «Поддержать кампанию» из парламентских решений ---
dp = f"{M}/common/decisions/RUS_decisions.txt"
d = open(dp, encoding="utf-8").read()
d = re.sub(r"\n\trus_campaign_\w+ = \{\n.*?\n\t\}\n", "\n", d, flags=re.S)
open(dp, "w", encoding="utf-8").write(d)

# --- агитация по регионам (отдельная категория решений) ---
# вес кампании для партии в регионе: аграрии сильны в деревне и слабы в городах, кадеты — наоборот, ВПС — у казаков и на окраинах
AREAS = {
 "center":    ("Центральная Россия", "Москва, Тула, Владимир, Рязань",            dict(kadets=0.5, esers=0.4, agrarians=0.1, patriots=0.25)),
 "northwest": ("Петроград и Северо-Запад", "Петроград, Новгород, Псков, Вологда",  dict(kadets=0.5, esers=0.4, agrarians=0.1, patriots=0.25)),
 "volga":     ("Поволжье", "Казань, Самара, Саратов, Нижний Новгород",             dict(kadets=0.25, esers=0.5, agrarians=0.5, patriots=0.25)),
 "chernozem": ("Черноземье", "Воронеж, Тамбов, Курск, Орёл",                       dict(kadets=0.1, esers=0.4, agrarians=0.5, patriots=0.25)),
 "south":     ("Дон, Кубань и Ставрополье", "казачьи области и Северный Кавказ",   dict(kadets=0.25, esers=0.25, agrarians=0.4, patriots=0.5)),
 "ural":      ("Урал", "Екатеринбург, Пермь, Уфа, Оренбург",                       dict(kadets=0.25, esers=0.5, agrarians=0.25, patriots=0.4)),
 "siberia":   ("Сибирь", "Омск, Новосибирск, Томск, Иркутск",                      dict(kadets=0.25, esers=0.5, agrarians=0.5, patriots=0.25)),
 "fareast":   ("Дальний Восток", "Владивосток, Хабаровск, Чита, Благовещенск",     dict(kadets=0.25, esers=0.25, agrarians=0.25, patriots=0.5)),
 "steppe":    ("Средняя Азия: русские уезды", "Семиречье, Ташкент, Верный",        dict(kadets=0.1, esers=0.25, agrarians=0.4, patriots=0.4)),
}
cat = """rus_campaign_category = {
	icon = generic_political_actions
	allowed = { original_tag = SOV }
	visible = {
		rus_parliament_active = yes
		rus_campaign_season = yes
		has_country_flag = rus_campaign_started
	}
	priority = 99
}
"""
open(f"{M}/common/decisions/categories/RUS_campaign_category.txt", "w", encoding="utf-8").write(cat)
L["rus_campaign_category"] = "Предвыборная агитация"
L["rus_campaign_category_desc"] = ("Идёт предвыборная гонка. Поддерживаемая правительством партия: §Y[RUS_SupportedParty]§!.\\n"
    "Агитационные поездки проводятся в каждом регионе по одному разу за кампанию; сила кампании зависит от того, насколько партия популярна в регионе. "
    "Ниже — отдельные кампании в автономиях за местные партии.")
SUPPORTED = " ".join(f"has_country_flag = rus_support_{p}" for p in PARTIES)
dec = ["rus_campaign_category = {"]
for a, (n, where, wt) in AREAS.items():
    eff = "".join(f"\t\t\tif = {{\n\t\t\t\tlimit = {{ has_country_flag = rus_support_{p} }}\n\t\t\t\tadd_to_variable = {{ rus_camp_{p} = {wt[p]} }}\n\t\t\t\tcustom_effect_tooltip = rus_agit_{a}_{p}_tt\n\t\t\t}}\n" for p in PARTIES)
    dec.append(f"""	rus_agit_{a} = {{
		icon = generic_political_rally
		cost = 20
		visible = {{
			rus_campaign_season = yes
			NOT = {{ has_country_flag = rus_agit_{a} }}
		}}
		available = {{
			rus_campaign_season = yes
			custom_trigger_tooltip = {{
				tooltip = rus_agit_need_support_tt
				OR = {{ {SUPPORTED} }}
			}}
		}}
		days_remove = 14
		remove_effect = {{
			set_country_flag = rus_agit_{a}
{eff}		}}
		ai_will_do = {{
			factor = 1
		}}
	}}""")
    L[f"rus_agit_{a}"] = f"Агитация: {n}"
    L[f"rus_agit_{a}_desc"] = f"Агитационная поездка, митинги и газеты: {where}."
    for p in PARTIES:
        st = "сильно" if wt[p] >= 0.5 else "заметно" if wt[p] >= 0.4 else "умеренно" if wt[p] >= 0.25 else "слабо"
        L[f"rus_agit_{a}_{p}_tt"] = f"Кампания {PGEN[p]} {st} усилится (§G+{wt[p]}§! к силе кампании; 1 = §G+2%§! голосов лагерю и §G+4%§! внутри лагеря)"
dec.append("}\n")
open(f"{M}/common/decisions/RUS_campaign_decisions.txt", "w", encoding="utf-8").write("\n".join(dec))
L["rus_agit_need_support_tt"] = "Правительство выбрало партию для поддержки (фокус выборов или решение)"

# --- эффекты поддержки, автозапуск фокуса выборов, сброс ---
VOTE_TERMS = [(1937, "date < 1940.11.1"), (1941, "date > 1940.11.1 date < 1944.11.1"), (1945, "date > 1944.11.1")]
sup = ""
for p in PARTIES:
    sup += f"rus_support_party_{p} = {{\n" + "".join(f"\tclr_country_flag = rus_support_{q}\n" for q in PARTIES if q != p)
    sup += f"\tset_country_flag = rus_support_{p}\n\tadd_to_variable = {{ rus_camp_{p} = 1 }}\n\tcustom_effect_tooltip = rus_support_{p}_tt\n}}\n"
    L[f"rus_support_{p}_tt"] = f"Правительство поддерживает §Y{PN[p]}§!: сила их кампании §G+1§!, открыта агитация в регионах"
START_COND = """tag = SOV
		rus_parliament_active = yes
		rus_campaign_season = yes
		NOT = { has_country_flag = rus_campaign_started }
		NOT = { has_country_flag = rus_denikin_regime }
		NOT = { has_country_flag = rus_second_civil_war }
		OR = { NOT = { has_completed_focus = RUS_shadows_of_october } has_country_flag = rus_elections_restored }"""
# запасной запуск из ежемесячного пульса, если запланированное событие не сработало
vote = f"rus_vote_focus_update = {{\n\tif = {{\n\t\tlimit = {{\n\t\t{START_COND}\n\t\t}}\n\t\tcountry_event = rus_campaign_start.1\n\t}}\n}}\n"
# событие «Начало предвыборной гонки»
ev = f"""add_namespace = rus_campaign_start

# Начало предвыборной гонки: 1 декабря перед плановыми выборами или при назначении послевоенных выборов
country_event = {{
	id = rus_campaign_start.1
	title = rus_campaign_start.1.t
	desc = rus_campaign_start.1.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	trigger = {{
		{START_COND}
	}}
	immediate = {{
		set_country_flag = rus_campaign_started
"""
for t, cond in VOTE_TERMS:
    ev += f"\t\tif = {{ limit = {{ {cond} NOT = {{ has_completed_focus = RUS_vote_{t} }} }} complete_national_focus = RUS_vote_{t} }}\n"
ev += "\t}\n"
for i, p in enumerate(PARTIES):
    ev += f"\toption = {{\n\t\tname = rus_campaign_start.1.{'abcd'[i]}\n\t\tai_chance = {{\n\t\t\tbase = 1\n\t\t\tmodifier = {{ factor = 10 has_country_flag = rus_ruling_{p} }}\n\t\t}}\n"
    for t, cond in VOTE_TERMS:
        anysup = " ".join(f"has_completed_focus = RUS_support_{q}_{t}" for q in PARTIES)
        ev += f"\t\tif = {{\n\t\t\tlimit = {{ {cond} NOT = {{ OR = {{ {anysup} }} }} }}\n\t\t\tcomplete_national_focus = RUS_support_{p}_{t}\n\t\t}}\n"
    ev += f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_country_flag = rus_support_{p} }} }}\n\t\t\trus_support_party_{p} = yes\n\t\t}}\n"
    ev += "\t\tcustom_effect_tooltip = rus_campaign_start_open_tt\n\t}\n"
    L[f"rus_campaign_start.1.{'abcd'[i]}"] = f"Правительство поддержит: {PN[p]}"
ev += "}\n"
open(f"{M}/events/RUS_campaign_start.txt", "w", encoding="utf-8").write(ev)
L["rus_campaign_start.1.t"] = "Начало предвыборной гонки"
L["rus_campaign_start.1.d"] = ("По всей стране расклеены афиши, в Таврическом дворце пустеют кресла: депутаты разъехались по округам. "
    "До выборов полгода. Правительство должно решить, за какую партию оно выступит: от этого зависят и агитационные поездки, "
    "и то, кому достанется поддержка государственных газет.")
L["rus_campaign_start_open_tt"] = "Открывается категория решений §YПредвыборная агитация§!: поездки по регионам и кампании в автономиях. Во время гонки будут происходить §Yсобытия кампании§!."

# расписание: 1 декабря 1936, затем через 1279 дней после каждых выборов (1 июня -> 1 декабря через 3,5 года), послевоенные — сразу
oa = f"{M}/common/on_actions/RUS_on_actions.txt"
o = open(oa, encoding="utf-8").read()
if "rus_campaign_start.1" not in o:
    o = o.replace("\t\t\t\tcountry_event = { id = rus_flavor.1 days = 1 }\n", "\t\t\t\tcountry_event = { id = rus_flavor.1 days = 1 }\n\t\t\t\tcountry_event = { id = rus_campaign_start.1 days = 335 } # 1 декабря 1936\n", 1)
    o = o.replace("\t\t\t\t\t\tset_country_flag = rus_elections_postponed\n", "\t\t\t\t\t\tset_country_flag = rus_elections_postponed\n\t\t\t\t\t\trus_campaign_reset = yes\n", 1)
    assert o.count("rus_campaign_start.1") == 1 and "rus_campaign_reset = yes" in o
open(oa, "w", encoding="utf-8").write(o)
e = open(ep, encoding="utf-8").read()
if "rus_campaign_start.1" not in e:
    e = e.replace("\t\trus_campaign_reset = yes\n", "\t\trus_campaign_reset = yes\n\t\tcountry_event = { id = rus_campaign_start.1 days = 1279 }\n", 1)
    assert "rus_campaign_start.1" in e
open(ep, "w", encoding="utf-8").write(e)
wp = f"{M}/events/RUS_wartime.txt"
wt_ = open(wp, encoding="utf-8").read()
if "rus_campaign_start.1" not in wt_:
    wt_ = wt_.replace("\t\tcountry_event = { id = rus_wartime.3 days = 182 }\n", "\t\tcountry_event = { id = rus_wartime.3 days = 182 }\n\t\trus_campaign_reset = yes\n\t\tcountry_event = { id = rus_campaign_start.1 days = 1 }\n", 1)
    assert "rus_campaign_start.1" in wt_
open(wp, "w", encoding="utf-8").write(wt_)
se = open(SE, encoding="utf-8").read()
se = re.sub(r"\n# Поддержка партии \(генерируется[^)]*\).*?# Конец поддержки\n", "\n", se, flags=re.S)
se = se.replace(RESET_OLD, RESET_OLD.replace("rus_campaign_reset = {\n", "rus_campaign_reset = {\n\tclr_country_flag = rus_campaign_started\n" + "".join(f"\tclr_country_flag = rus_support_{p}\n" for p in PARTIES) + "".join(f"\tclr_country_flag = rus_agit_{a}\n" for a in AREAS)), 1)
se = se.rstrip("\n") + "\n\n# Поддержка партии (генерируется tools/campaigns.py)\n" + sup + vote + "# Конец поддержки\n"
open(SE, "w", encoding="utf-8").write(se)
st = open(ST, encoding="utf-8").read()
st = re.sub(r"\n# Фокус поддержки использован.*?\n# Конец фокуса поддержки\n", "\n", st, flags=re.S)
used = "".join(f"\t\tAND = {{ {cond} OR = {{ " + " ".join(f"has_completed_focus = RUS_support_{p}_{t}" for p in PARTIES) + " } }\n" for t, cond in VOTE_TERMS)
st = st.rstrip("\n") + "\n\n# Фокус поддержки использован в текущем сроке (генерируется tools/campaigns.py)\nrus_support_focus_used = {\n\tOR = {\n" + used + "\t}\n}\n# Конец фокуса поддержки\n"
open(ST, "w", encoding="utf-8").write(st)
sl2 = "defined_text = {\n\tname = RUS_SupportedParty\n" + "".join(f"\ttext = {{\n\t\ttrigger = {{ has_country_flag = rus_support_{p} }}\n\t\tlocalization_key = RUS_supported_{p}\n\t}}\n" for p in PARTIES) + "\ttext = {\n\t\tlocalization_key = RUS_supported_none\n\t}\n}\n"
for p in PARTIES: L[f"RUS_supported_{p}"] = PN[p]
L["RUS_supported_none"] = "не выбрана"
L["rus_campaign_season_tt"] = "Идёт предвыборная кампания (с §Y1 декабря§! до выборов §Y1 июня§!)"
L["rus_campaign_limit_tt"] = f"Не более §Y{MAXC}§! кампаний одной партии перед выборами"
L["RUS_campaign_season_on"] = "§Gидёт§! — выборы 1 июня"
L["RUS_campaign_season_off"] = "§Yначнётся 1 декабря перед выборами§!"
sl = """defined_text = {
	name = RUS_CampaignSeason
	text = {
		trigger = { rus_campaign_season = yes }
		localization_key = RUS_campaign_season_on
	}
	text = {
		localization_key = RUS_campaign_season_off
	}
}
"""
open(f"{M}/common/scripted_localisation/RUS_campaign_scripted_localisation.txt", "w", encoding="utf-8").write(sl + sl2)
for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_campaign_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')
print("ok")
