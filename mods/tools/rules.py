# Игровые правила, события предвыборной кампании, ИИ, перенос выборов во время мировой войны.
import sys, re
M = sys.argv[1]
L = {}
def W(path, text):
    open(f"{M}/{path}", "w", encoding="utf-8").write(text)
def R(path):
    return open(f"{M}/{path}", encoding="utf-8").read()

# ================= Игровые правила =================
RULES = [
 ("RUS_ai_civil_war", "RULE_GROUP_AI_BEHAVIOR", "Россия (ИИ): вторая гражданская война",
  "Будет ли ИИ-Россия вести страну к второй гражданской войне.",
  [("NO_CIVIL_WAR","Гражданской войны не будет","ИИ всегда выбирает путь демократии."),
   ("CHANCE","Есть шанс","В начале игры ИИ с вероятностью 35% выбирает путь кризиса."),
   ("GUARANTEED","Гарантирована","ИИ обязательно идёт по пути кризиса и начинает гражданскую войну.")]),
 ("RUS_ai_civil_war_side", "RULE_GROUP_AI_BEHAVIOR", "Россия (ИИ): кто поднимет восстание",
  "Если ИИ-Россия пойдёт к гражданской войне, кто её начнёт.",
  [("RANDOM","Случайно","Коммунисты или Национальный Союз с равной вероятностью."),
   ("COMMUNISTS","Коммунисты России","«Второй Октябрь»."),
   ("NATIONAL_UNION","Национальный Союз","«Национальный путч».")]),
 ("RUS_ai_alliance", "RULE_GROUP_AI_BEHAVIOR", "Россия (ИИ): внешняя политика",
  "Что ИИ-Россия сделает со своим союзом.",
  [("RANDOM","Случайно","ИИ выбирает сам."),
   ("CSTO","ОДКБ","ИИ реформирует свой союз в ОДКБ."),
   ("ALLIES","Союзники","ИИ вступает в Союзники.")]),
 ("RUS_elections", "RULE_GROUP_GAMEPLAY", "Россия: итоги выборов",
  "Кто побеждает на общероссийских выборах (для игрока и для ИИ).",
  [("DYNAMIC","Как сложится","Итоги зависят от популярности, кампаний и выборов в автономиях."),
   ("KADETS","Всегда Кадеты","Кадеты всегда формируют правительство."),
   ("ESERS","Всегда правые эсеры","Правые эсеры всегда формируют правительство."),
   ("AGRARIANS","Всегда Аграрная партия","Аграрная партия всегда формирует правительство."),
   ("PATRIOTS","Всегда ВПС","Всероссийский Патриотический Союз всегда формирует правительство.")]),
 ("RUS_reforms", "RULE_GROUP_GAMEPLAY", "Россия: успех реформ",
  "Станет ли Россия экономическим гигантом к 1941 году.",
  [("DYNAMIC","По условиям","Нужно завершить земельную реформу и решить 5 проблем из 6 без гражданской войны."),
   ("SUCCESS","Гарантированный успех","Если не было гражданской войны, Россия станет экономическим гигантом."),
   ("FAILURE","Провал","Экономического чуда не будет.")]),
 ("RUS_civil_war_interventions", "RULE_GROUP_GAMEPLAY", "Россия: иностранная интервенция",
  "Могут ли радикальные соседи вмешаться во вторую гражданскую войну в России.",
  [("ON","Возможна","Фашистские и коммунистические соседи могут поддержать единомышленников или занять приграничные земли."),
   ("OFF","Невозможна","Соседи не вмешиваются.")]),
 ("RUS_autonomies", "RULE_GROUP_GAMEPLAY", "Россия: настроения в автономиях",
  "Насколько сильны сепаратисты на выборах в национальных автономиях.",
  [("DYNAMIC","Как сложится","Обычные шансы."),
   ("LOYAL","Лояльные автономии","Сепаратисты никогда не побеждают."),
   ("SEPARATIST","Сильные сепаратисты","Шансы сепаратистов увеличены в 2,5 раза.")]),
 ("RUS_wartime_elections", "RULE_GROUP_GAMEPLAY", "Россия: выборы во время мировой войны",
  "Что происходит с выборами, если Россия воюет против великой державы.",
  [("POSTPONE","Переносятся","Выборы откладываются и проходят через полгода после окончания войны."),
   ("HOLD","Проводятся","Выборы проходят по графику.")]),
]
out = ["# Игровые правила мода «Демократическая Россия»\n"]
for rid, grp, name, desc, opts in RULES:
    s = f"{rid} = {{\n\tname = \"{rid}_NAME\"\n\tdesc = \"{rid}_DESC\"\n\tgroup = \"{grp}\"\n"
    for i,(on, ot, od) in enumerate(opts):
        kw = "default" if i == 0 else "option"
        s += f"\t{kw} = {{\n\t\tname = {on}\n\t\ttext = \"{rid}_{on}\"\n\t\tdesc = \"{rid}_{on}_DESC\"\n\t\tallow_achievements = yes\n\t}}\n"
        L[f"{rid}_{on}"] = ot; L[f"{rid}_{on}_DESC"] = od
    s += "}\n"
    out.append(s)
    L[f"{rid}_NAME"] = name; L[f"{rid}_DESC"] = desc
import os; os.makedirs(f"{M}/common/game_rules", exist_ok=True)
W("common/game_rules/RUS_game_rules.txt", "\n".join(out))
def rule(r, o): return f"has_game_rule = {{ rule = {r} option = {o} }}"

# ================= ИИ: выбор пути на старте =================
ai_ev = f"""add_namespace = rus_ai

# Скрытое: ИИ определяется с путём согласно игровым правилам
country_event = {{
	id = rus_ai.1
	hidden = yes
	is_triggered_only = yes

	immediate = {{
		if = {{
			limit = {{ is_ai = yes }}
			if = {{
				limit = {{ {rule("RUS_ai_civil_war","GUARANTEED")} }}
				set_country_flag = rus_ai_civil_war
			}}
			else_if = {{
				limit = {{ {rule("RUS_ai_civil_war","CHANCE")} }}
				random_list = {{
					35 = {{ set_country_flag = rus_ai_civil_war }}
					65 = {{ }}
				}}
			}}
			if = {{
				limit = {{ {rule("RUS_ai_civil_war_side","COMMUNISTS")} }}
				set_country_flag = rus_ai_red
			}}
			else_if = {{
				limit = {{ {rule("RUS_ai_civil_war_side","NATIONAL_UNION")} }}
				set_country_flag = rus_ai_black
			}}
			else = {{
				random_list = {{
					50 = {{ set_country_flag = rus_ai_red }}
					50 = {{ set_country_flag = rus_ai_black }}
				}}
			}}
		}}
	}}
}}
"""
W("events/RUS_ai.txt", ai_ev)

# ================= Выборы во время войны =================
WAR = "any_enemy_country = { is_major = yes }"
war_ev = f"""add_namespace = rus_wartime

# Выборы отложены
country_event = {{
	id = rus_wartime.1
	title = rus_wartime.1.t
	desc = rus_wartime.1.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {{
		name = rus_wartime.1.a
		add_stability = 0.02
	}}
}}

# Скрытое: война окончена — назначить выборы через полгода
country_event = {{
	id = rus_wartime.2
	hidden = yes
	trigger = {{
		tag = SOV
		has_country_flag = rus_elections_postponed
		NOT = {{ has_country_flag = rus_postwar_election_scheduled }}
		NOT = {{ {WAR} }}
	}}
	mean_time_to_happen = {{ days = 1 }}
	immediate = {{
		clr_country_flag = rus_elections_postponed
		set_country_flag = rus_postwar_election_scheduled
		country_event = {{ id = rus_wartime.3 days = 182 }}
		rus_campaign_reset = yes
		country_event = {{ id = rus_campaign_start.1 days = 1 }}
		country_event = rus_wartime.4
	}}
}}

# Скрытое: послевоенные выборы
country_event = {{
	id = rus_wartime.3
	hidden = yes
	is_triggered_only = yes
	immediate = {{
		clr_country_flag = rus_postwar_election_scheduled
		if = {{
			limit = {{ {WAR} }}
			set_country_flag = rus_elections_postponed
		}}
		else_if = {{
			limit = {{ rus_parliament_active = yes }}
			country_event = rus_elections.0
		}}
	}}
}}

# Выборы назначены
country_event = {{
	id = rus_wartime.4
	title = rus_wartime.4.t
	desc = rus_wartime.4.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {{ name = rus_wartime.4.a }}
}}
"""
W("events/RUS_wartime.txt", war_ev)
L["rus_wartime.1.t"] = "Выборы отложены"
L["rus_wartime.1.d"] = "Россия ведёт войну с великой державой. Дума большинством голосов продлила свои полномочия: выборы пройдут через полгода после заключения мира."
L["rus_wartime.1.a"] = "Сначала победа."
L["rus_wartime.4.t"] = "Послевоенные выборы назначены"
L["rus_wartime.4.d"] = "Война окончена. Выборы в Государственную Думу и парламенты автономий пройдут через шесть месяцев. Предвыборная кампания начинается."
L["rus_wartime.4.a"] = "Пусть решает народ."

# on_actions: перехват выборов
oa = R("common/on_actions/RUS_on_actions.txt")
oa = oa.replace("""				country_event = rus_elections.0
			}""", f"""				if = {{
					limit = {{
						{WAR}
						{rule("RUS_wartime_elections","POSTPONE")}
					}}
					if = {{
						limit = {{ NOT = {{ has_country_flag = rus_elections_postponed }} NOT = {{ has_country_flag = rus_postwar_election_scheduled }} }}
						set_country_flag = rus_elections_postponed
						country_event = rus_wartime.1
					}}
				}}
				else_if = {{
					limit = {{ NOT = {{ has_country_flag = rus_postwar_election_scheduled }} }}
					country_event = rus_elections.0
				}}
			}}""", 1) if "rus_wartime.1" not in oa else oa
if "rus_ai.1" not in oa:
    oa = oa.replace("\t\t\t\tcountry_event = { id = rus_flavor.1 days = 1 }\n", "\t\t\t\tcountry_event = { id = rus_flavor.1 days = 1 }\n\t\t\t\tcountry_event = { id = rus_ai.1 days = 2 }\n", 1)
W("common/on_actions/RUS_on_actions.txt", oa)

# ================= Правило «итоги выборов» =================
se = R("common/scripted_effects/RUS_scripted_effects.txt")
if "RUS_elections option = KADETS" not in se:
    se = se.replace("rus_form_government = {\n\tif = {", f"""rus_form_government = {{
	if = {{
		limit = {{ {rule("RUS_elections","KADETS")} }}
		rus_kadets_take_power = yes
	}}
	else_if = {{
		limit = {{ {rule("RUS_elections","ESERS")} }}
		rus_esers_take_power = yes
	}}
	else_if = {{
		limit = {{ {rule("RUS_elections","AGRARIANS")} }}
		rus_agrarians_take_power = yes
	}}
	else_if = {{
		limit = {{ {rule("RUS_elections","PATRIOTS")} }}
		rus_patriots_take_power = yes
	}}
	else_if = {{""", 1)
W("common/scripted_effects/RUS_scripted_effects.txt", se)
el = R("events/RUS_elections.txt")
if "rus_rule_election_boost" not in el:
    el = el.replace("\t\thidden_effect = {\n\t\t\trus_leaders_pre_election = yes\n", "\t\thidden_effect = {\n\t\t\trus_leaders_pre_election = yes\n\t\t\trus_rule_election_boost = yes\n", 1)
W("events/RUS_elections.txt", el)
boost = "rus_rule_election_boost = {\n" + "".join(
    f"\tif = {{ limit = {{ {rule('RUS_elections',o)} }} add_to_variable = {{ rus_camp_{p} = 6 }} }}\n"
    for o,p in [("KADETS","kadets"),("ESERS","esers"),("AGRARIANS","agrarians"),("PATRIOTS","patriots")]) + "}\n"

# ================= Правило «успех реформ» =================
rf = R("events/RUS_reforms.txt")
if "RUS_reforms option" not in rf:
    rf = rf.replace("""		if = {
			limit = {
				NOT = { has_global_flag = rus_civil_war_happened }
				NOT = { has_country_flag = rus_denikin_regime }
				NOT = { has_idea = rus_unfinished_land_reform }""", f"""		if = {{
			limit = {{ {rule("RUS_reforms","FAILURE")} }}
			country_event = rus_reforms.4
		}}
		else_if = {{
			limit = {{
				{rule("RUS_reforms","SUCCESS")}
				NOT = {{ has_global_flag = rus_civil_war_happened }}
			}}
			country_event = rus_reforms.2
		}}
		else_if = {{
			limit = {{
				NOT = {{ has_global_flag = rus_civil_war_happened }}
				NOT = {{ has_country_flag = rus_denikin_regime }}
				NOT = {{ has_idea = rus_unfinished_land_reform }}""", 1)
W("events/RUS_reforms.txt", rf)

# ================= События предвыборной кампании =================
COND = "tag = SOV\n\t\trus_campaign_season = yes\n\t\thas_country_flag = rus_campaign_started\n\t\trus_parliament_active = yes"
EV = []
def ev(n, title, desc, opts, extra_trigger="", mtth=200):
    s = f"""country_event = {{
	id = rus_campaign_ev.{n}
	title = rus_campaign_ev.{n}.t
	desc = rus_campaign_ev.{n}.d
	picture = GFX_report_event_generic_read_write
	trigger = {{
		{COND}
		NOT = {{ has_country_flag = rus_cev_{n} }}{extra_trigger}
	}}
	mean_time_to_happen = {{ days = {mtth} }}
	immediate = {{ hidden_effect = {{ set_country_flag = rus_cev_{n} }} }}
"""
    for i,(otext, eff, ai) in enumerate(opts):
        letter = "abcdefg"[i]
        s += f"\toption = {{\n\t\tname = rus_campaign_ev.{n}.{letter}\n\t\tai_chance = {{ {ai} }}\n\t\t{eff}\n\t}}\n"
        L[f"rus_campaign_ev.{n}.{letter}"] = otext
    s += "}\n"
    EV.append(s); L[f"rus_campaign_ev.{n}.t"] = title; L[f"rus_campaign_ev.{n}.d"] = desc
def camp(p, v=1): return f"add_to_variable = {{ rus_camp_{p} = {v} }}"
def aiw(p): return f"base = 1 modifier = {{ factor = 5 has_country_flag = rus_ruling_{p} }}"

ev(1, "Дебаты в Таврическом дворце",
   "Лидеры четырёх партий сошлись в открытых дебатах в Таврическом дворце. Газеты всей страны спорят, кто вышел победителем.",
   [("Блестящее выступление кадета!", camp("kadets"), aiw("kadets")),
    ("Эсер покорил зал!", camp("esers"), aiw("esers")),
    ("Аграрий говорил языком народа!", camp("agrarians"), aiw("agrarians")),
    ("Патриот оказался убедительнее всех!", camp("patriots"), aiw("patriots"))])
ev(2, "Скандал в правительстве",
   "«Русские ведомости» опубликовали документы о взятках в министерстве путей сообщения. Оппозиция требует отставки министра от правящей партии.",
   [("Провести открытое расследование.", "add_stability = 0.02\n\t\t"+ "".join(f"if = {{ limit = {{ has_country_flag = rus_ruling_{p} }} {camp(p,-1)} }}\n\t\t" for p in ["kadets","esers","agrarians","patriots"]), "base = 2"),
    ("Замять дело.", "add_political_power = -50\n\t\tadd_stability = -0.02", "base = 1")])
ev(3, "Агитпоезд эсеров",
   "Агитационный поезд правых эсеров прошёл по Волге от Нижнего Новгорода до Астрахани. На митингах — тысячи крестьян.",
   [("«В борьбе обретёшь ты право своё!»", camp("esers"), "base = 1")])
ev(4, "Всероссийский крестьянский съезд",
   "Съезд крестьянских депутатов в Москве поддержал программу Аграрной партии.",
   [("Деревня сказала своё слово.", camp("agrarians"), "base = 1")])
ev(5, "Деньги промышленников",
   "Московские промышленники во главе с Рябушинскими предложили щедро профинансировать кампанию Кадетов.",
   [("Принять пожертвования.", camp("kadets")+"\n\t\tadd_popularity = { ideology = communism popularity = 0.01 }", "base = 2"),
    ("Потребовать прозрачности партийной кассы.", "add_stability = 0.01", "base = 1")])
ev(6, "Благословение Церкви",
   "Патриарх Тихон в проповеди призвал верующих голосовать «за порядок и веру». Все понимают, что речь о Патриотическом Союзе.",
   [("Церковь с нами.", camp("patriots"), "base = 1")])
ev(7, "Чернорубашечники громят митинги",
   "Боевики Национального Союза сорвали предвыборные митинги в Харбине и Ростове. Есть раненые.",
   [("Запретить шествия Национального Союза.", "add_popularity = { ideology = fascism popularity = -0.02 }\n\t\tadd_stability = -0.02", "base = 2"),
    ("Не вмешиваться.", "add_popularity = { ideology = fascism popularity = 0.02 }", "base = 1")])
ev(8, "Коммунисты призывают к бойкоту",
   "Подпольные Коммунисты России призвали рабочих бойкотировать «буржуазные выборы». На заводах Петрограда появились листовки.",
   [("Арестовать агитаторов.", "add_popularity = { ideology = communism popularity = -0.02 }\n\t\tadd_stability = -0.01", "base = 2"),
    ("Пусть говорят: у нас свобода слова.", "add_popularity = { ideology = communism popularity = 0.02 }\n\t\tadd_stability = 0.01", "base = 1")])
ev(9, "Покушение на кандидата",
   "На митинге в Киеве в лидера правящей партии [ROOT.GetLeader] стрелял анархист. Пуля прошла мимо. Волна сочувствия захлестнула страну.",
   [("Республика сильнее террора!", "".join(f"if = {{ limit = {{ has_country_flag = rus_ruling_{p} }} {camp(p,2)} }}\n\t\t" for p in ["kadets","esers","agrarians","patriots"]) + "add_war_support = 0.02", "base = 1")], mtth=400)
ev(10, "Всеукраинский съезд",
   "В Киеве открылся съезд украинских партий. Правительство может поддержать одну из них на выборах в автономии.",
   [("Поддержать УПСР Грушевского.", "set_country_flag = rus_reg_ukr_camp_2", "base = 1 modifier = { factor = 4 has_country_flag = rus_ruling_esers }"),
    ("Поддержать социалистов-федералистов.", "set_country_flag = rus_reg_ukr_camp_1", "base = 1 modifier = { factor = 4 has_country_flag = rus_ruling_kadets }"),
    ("Не вмешиваться.", "add_stability = 0.01", "base = 1")],
   extra_trigger="\n\t\tNOT = { has_country_flag = rus_reg_ukr_camp_1 }\n\t\tNOT = { has_country_flag = rus_reg_ukr_camp_2 }\n\t\tNOT = { has_country_flag = rus_reg_ukr_camp_3 }")
ev(11, "Курултай в Коканде",
   "Мусульманский курултай Туркестана спорит, кого поддержать на выборах: джадидов «Шура-и-Исламия» или улемов «Шура-и-Улема».",
   [("Поддержать джадидов.", "set_country_flag = rus_reg_turk_camp_1", "base = 1 modifier = { factor = 4 has_country_flag = rus_ruling_kadets }"),
    ("Поддержать улемов.", "set_country_flag = rus_reg_turk_camp_4", "base = 1 modifier = { factor = 4 has_country_flag = rus_ruling_patriots }"),
    ("Не вмешиваться.", "add_stability = 0.01", "base = 1")],
   extra_trigger="\n\t\tNOT = { has_country_flag = rus_reg_turk_camp_1 }\n\t\tNOT = { has_country_flag = rus_reg_turk_camp_2 }\n\t\tNOT = { has_country_flag = rus_reg_turk_camp_4 }")
ev(12, "Избирательная реклама в кинотеатрах",
   "Впервые в истории России партии показывают предвыборные кинохроники перед сеансами. Чья хроника понравилась публике больше?",
   [("Хроника Кадетов: «Россия будущего».", camp("kadets"), aiw("kadets")),
    ("Хроника эсеров: «Земля и воля».", camp("esers"), aiw("esers"))])
ev(13, "Засуха в Поволжье",
   "Засуха в Поволжье ударила по урожаю. Оппозиция обвиняет правительство в бездействии.",
   [("Срочно выделить помощь голодающим.", "add_political_power = -40\n\t\tadd_stability = 0.02", "base = 2"),
    ("Сослаться на волю природы.", "".join(f"if = {{ limit = {{ has_country_flag = rus_ruling_{p} }} {camp(p,-1)} }}\n\t\t" for p in ["kadets","esers","agrarians","patriots"]) + camp("agrarians"), "base = 1")], mtth=300)
W("events/RUS_campaign_events.txt", "add_namespace = rus_campaign_ev\n\n" + "\n".join(EV))

# сброс флагов событий вместе с кампаниями
se = R("common/scripted_effects/RUS_scripted_effects.txt")
se = re.sub(r"\n# Правила \(генерируется[^)]*\).*?# Конец правил\n", "\n", se, flags=re.S)
reset_flags = "rus_campaign_events_reset = {\n" + "".join(f"\tclr_country_flag = rus_cev_{n}\n" for n in range(1, 14)) + "}\n"
se = se.rstrip("\n") + "\n\n# Правила (генерируется tools/rules.py)\n" + boost + reset_flags + "# Конец правил\n"
if "rus_campaign_events_reset = yes" not in se:
    se = se.replace("rus_campaign_reset = {\n", "rus_campaign_reset = {\n\trus_campaign_events_reset = yes\n", 1)
W("common/scripted_effects/RUS_scripted_effects.txt", se)

for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_rules_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')
print("ok", len(RULES), "rules,", len(EV), "campaign events")
