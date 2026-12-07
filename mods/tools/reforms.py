# Проблемы Республики, «экономический гигант» 1941, ветки фокусов правящих партий (1937/1941/1945).
import sys, os, re, json
M = sys.argv[1]; ICONS_JSON = sys.argv[2]
G = "GFX_goal_"
NOCW = "OR = { NOT = { has_global_flag = rus_civil_war_happened } has_country_flag = rus_elections_restored }\n\t\t\tNOT = { has_country_flag = rus_second_civil_war }"

def civ(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}
			}}"""
def mil(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ free_building_slots = {{ building = arms_factory size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = arms_factory level = {n} instant_build = yes }}
			}}"""
def infra(n):
    return "\n\t\t\t".join([f"""random_owned_controlled_state = {{
				limit = {{ is_core_of = ROOT }}
				add_building_construction = {{ type = infrastructure level = 1 instant_build = yes }}
			}}"""]*n)
def solve(idea): return f"remove_ideas = {idea}"

L = {}
IDEAS = {}   # id: (name, desc, modifiers, icon)

# ---------------- Проблемы ----------------
PROBLEMS = {
 "rus_unfinished_land_reform": ("Незавершённая земельная реформа",
   "Помещичьи земли поделены лишь частично. Крестьяне ждут обещанного Учредительным собранием «чёрного передела», а суды завалены земельными тяжбами.",
   "stability_factor = -0.08\n\t\t\t\tcommunism_drift = 0.02\n\t\t\t\tindustrial_capacity_factory = -0.05\n\t\t\t\tconsumer_goods_factor = 0.06\n\t\t\t\tmonthly_population = -0.10",
   (((120,95,50),(55,40,20)), "⚒", (230,60,40))),
 "rus_ministerial_leapfrog": ("Министерская чехарда",
   "Коалиционные кабинеты рушатся каждые несколько месяцев. Министры меняются быстрее, чем успевают вникнуть в дела.",
   "political_power_gain = -0.15\n\t\t\t\tstability_factor = -0.03",
   (((90,90,110),(35,35,50)), "⚖", (230,60,40))),
 "rus_corruption": ("Бюрократия и коррупция",
   "Старое чиновничество пережило революцию. Взятки, волокита и казнокрадство тормозят любые начинания.",
   "production_speed_buildings_factor = -0.10\n\t\t\t\tconsumer_goods_factor = 0.07",
   (((110,90,40),(50,40,15)), "$", (230,60,40))),
 "rus_restless_borderlands": ("Неспокойные окраины",
   "Украинские, кавказские и туркестанские национальные движения требуют автономии и не доверяют Москве.",
   "stability_factor = -0.05\n\t\t\t\tconscription_factor = -0.05\n\t\t\t\tresistance_growth = 0.10",
   (((80,100,80),(30,40,30)), "⚠", (230,60,40))),
}
for k,(n,d,m,ic) in PROBLEMS.items(): IDEAS[k] = (n,d,m,ic)
# все проблемы для подсчёта: идеи + динамический модификатор армии
PNAMES = {k: v[0] for k,v in PROBLEMS.items()}
PNAMES["rus_army_disarray"] = "Военная дезорганизация"
def ptrig(k): return f"has_dynamic_modifier = {{ modifier = {k} }}" if k == "rus_army_disarray" else f"has_idea = {k}"
IDEAS["rus_economic_giant"] = ("Экономический гигант",
   "Реформы удались: Россия стала второй экономикой мира. Заводы Урала, нефть Баку и хлеб Кубани работают на процветание Республики.",
   "industrial_capacity_factory = 0.15\n\t\t\t\tindustrial_capacity_dockyard = 0.10\n\t\t\t\tproduction_speed_buildings_factor = 0.15\n\t\t\t\tresearch_speed_factor = 0.10\n\t\t\t\tconsumer_goods_factor = -0.05\n\t\t\t\tstability_factor = 0.05",
   ("tri", "⚙", (255,215,0)))
IDEAS["rus_catching_up"] = ("Догоняющая модернизация",
   "Часть реформ удалась, и экономика растёт, но до великих держав России ещё далеко.",
   "industrial_capacity_factory = 0.05\n\t\t\t\tproduction_speed_buildings_factor = 0.05",
   (((150,120,50),(70,50,15)), "⚙", (255,255,240)))

# ---------------- Партийные ветки ----------------
# (party, term, title, focuses) ; focus = (suffix, name, desc, icon, effect)
P = {}
P[("kadets",1937)] = [
 ("cabinet","Кабинет Кадетов","Кадеты впервые формируют правительство без эсеров. Пора доказать, что либералы умеют управлять.","generic_political_pressure","add_political_power = 100\n\t\t\tadd_stability = 0.03"),
 ("rule_of_law","Верховенство права","Независимые суды и прокуратура возьмутся за взяточников.","generic_political_pressure",solve("rus_corruption")+"\n\t\t\tadd_stability = 0.03"),
 ("property","Гарантии собственности","Твёрдые гарантии собственности позволят договориться с кредиторами и привлечь капитал.","generic_trade","rus_settle_war_debts = yes"+"\n\t\t\t"+civ(2)),
 ("civil_service","Профессиональная госслужба","Министерства будут возглавлять профессионалы, а не партийные назначенцы.","generic_political_pressure",solve("rus_ministerial_leapfrog")+"\n\t\t\tadd_political_power = 50"),
 ("liberal_russia","Либеральная Россия","Свободный рынок и правовое государство.","support_democracy","add_ideas = rus_kadet_liberal_economy"),
]
P[("kadets",1941)] = [
 ("cabinet","Второе правительство Кадетов","Кадеты снова у власти.","generic_political_pressure","add_political_power = 100"),
 ("stock_exchange","Петроградская биржа","Биржа снова становится центром деловой жизни.","generic_trade",civ(3)),
 ("universities","Университетская реформа","Автономия университетов и щедрое финансирование науки.","generic_scientific_exchange","add_research_slot = 1"),
 ("allied_credits","Союзнические кредиты","Кредиты Лондона и Парижа на перевооружение.","generic_construct_mil_factory",mil(2)),
 ("modern_state","Современное государство","Россия — современное европейское государство.","support_democracy","add_ideas = rus_kadet_modern_state"),
]
P[("kadets",1945)] = [
 ("cabinet","Третий кабинет Кадетов","Кадеты ведут страну в послевоенный мир.","generic_political_pressure","add_political_power = 100"),
 ("reconstruction","Восстановление","Отстроим разрушенное.",'generic_construct_civ_factory',civ(3)+"\n\t\t\t"+infra(2)),
 ("european_russia","Европейская Россия","Россия — неотъемлемая часть Европы.","support_democracy","add_ideas = rus_kadet_european_russia"),
]
P[("esers",1937)] = [
 ("cabinet","Кабинет эсеров","Правые эсеры сохранили власть. «В борьбе обретёшь ты право своё!»","generic_political_pressure","add_political_power = 100\n\t\t\tadd_stability = 0.03"),
 ("black_repartition","Чёрный передел","Завершим раздел помещичьих земель между крестьянами.","generic_construct_infrastructure",solve("rus_unfinished_land_reform")+"\n\t\t\tadd_manpower = 50000\n\t\t\tadd_popularity = { ideology = communism popularity = -0.03 }"),
 ("zemstvo","Земское самоуправление","Широкие права земствам и национальным областям.","generic_national_unity",solve("rus_restless_borderlands")+"\n\t\t\tadd_stability = 0.03"),
 ("cooperatives","Кооперативное движение","Крестьянская кооперация — основа новой экономики.","generic_construct_civ_factory",civ(2)+"\n\t\t\t"+infra(2)),
 ("peoples_republic","Народная республика","Республика трудящихся города и деревни.","support_democracy","add_ideas = rus_eser_peoples_republic"),
]
P[("esers",1941)] = [
 ("cabinet","Второе правительство эсеров","Эсеры снова у власти.","generic_political_pressure","add_political_power = 100"),
 ("labor_code","Рабочий кодекс","Восьмичасовой рабочий день и социальное страхование.","generic_national_unity","add_stability = 0.05\n\t\t\tadd_popularity = { ideology = communism popularity = -0.03 }"),
 ("electrification","Электрификация деревни","Лампочка в каждой избе.","generic_construct_infrastructure",civ(2)+"\n\t\t\t"+infra(2)),
 ("peoples_militia","Народная милиция","Обученный резерв на случай войны.","generic_allies_build_infantry","add_manpower = 100000\n\t\t\tarmy_experience = 20"),
 ("social_republic","Социальная республика","Справедливость и солидарность.","support_democracy","add_ideas = rus_eser_social_republic"),
]
P[("esers",1945)] = [
 ("cabinet","Третий кабинет эсеров","Эсеры ведут страну в послевоенный мир.","generic_political_pressure","add_political_power = 100"),
 ("rebuild_villages","Возрождение деревни","Отстроим сёла после войны.","generic_construct_civ_factory",civ(2)+"\n\t\t\tadd_manpower = 50000"),
 ("federation","Федерация свободных народов","Союз равноправных народов России.","generic_national_unity","add_ideas = rus_eser_federation"),
]
P[("agrarians",1937)] = [
 ("cabinet","Аграрный кабинет","Аграрная партия впервые у власти. Деревня ждёт перемен.","generic_political_pressure","add_political_power = 100\n\t\t\tadd_stability = 0.03"),
 ("peasant_bank","Крестьянский банк","Дешёвый кредит позволит крестьянам выкупить землю.","generic_trade",solve("rus_unfinished_land_reform")+"\n\t\t\t"+civ(1)),
 ("grain_exports","Хлебный экспорт","Выручка от хлебного экспорта пойдёт на выплату долгов.","generic_trade","rus_settle_war_debts = yes"+"\n\t\t\tadd_political_power = 50"),
 ("mechanization","Механизация села","Тракторы и комбайны на поля.","generic_production",civ(2)),
 ("prosperous_village","Зажиточная деревня","Крепкий хозяин — опора республики.","generic_national_unity","add_ideas = rus_agrarian_prosperity"),
]
P[("agrarians",1941)] = [
 ("cabinet","Второй аграрный кабинет","Аграрии снова у власти.","generic_political_pressure","add_political_power = 100"),
 ("food_reserves","Продовольственные резервы","Хлебные запасы на случай войны.","generic_national_unity","add_stability = 0.05\n\t\t\tadd_war_support = 0.05"),
 ("tractor_plants","Тракторные заводы","Заводы, которые в войну смогут выпускать танки.","generic_construct_mil_factory",mil(2)),
 ("rural_conscription","Сельский призыв","Деревня даст армии миллионы солдат.","generic_allies_build_infantry","add_manpower = 120000"),
 ("breadbasket","Житница Европы","Русский хлеб кормит полмира.","generic_production","add_ideas = rus_agrarian_breadbasket"),
]
P[("agrarians",1945)] = [
 ("cabinet","Третий аграрный кабинет","Аграрии ведут страну в послевоенный мир.","generic_political_pressure","add_political_power = 100"),
 ("land_restoration","Восстановление полей","Вернём к жизни опустошённые земли.","generic_construct_civ_factory",civ(2)+"\n\t\t\t"+infra(1)),
 ("green_russia","Зелёная Россия","Процветающая крестьянская страна.","generic_national_unity","add_ideas = rus_agrarian_green_russia"),
]
P[("patriots",1937)] = [
 ("cabinet","Патриотический кабинет","Всероссийский Патриотический Союз пришёл к власти. Порядок прежде всего.","generic_political_pressure","add_political_power = 100\n\t\t\tadd_war_support = 0.03"),
 ("strong_executive","Сильная исполнительная власть","Правительство не должно зависеть от каждой фракции Думы.","generic_political_pressure",solve("rus_ministerial_leapfrog")+"\n\t\t\tadd_political_power = 75"),
 ("officers_honor","Честь офицера","Вернём армии уважение и жалованье.","generic_army_doctrines","rus_ad_officers_honor = yes"+"\n\t\t\tarmy_experience = 25"),
 ("indivisible","Единая и неделимая","Окраины — неотъемлемая часть России.","generic_national_unity",solve("rus_restless_borderlands")+"\n\t\t\tadd_stability = 0.03"),
 ("great_russia","Великая Россия","Сильная держава, уважаемая соседями.","generic_national_unity","add_ideas = rus_patriot_great_russia"),
]
P[("patriots",1941)] = [
 ("cabinet","Второй патриотический кабинет","ВПС снова у власти.","generic_political_pressure","add_political_power = 100"),
 ("defense_industry","Оборонная промышленность","Заводы для армии.","generic_construct_mil_factory",mil(3)),
 ("border_guard","Охрана рубежей","Укрепим армию на границах.","generic_army_doctrines","army_experience = 50"),
 ("orthodox_revival","Православное возрождение","Вера объединяет народ.","generic_national_unity","add_stability = 0.08"),
 ("national_power","Национальное могущество","Россия готова к любой войне.","generic_army_doctrines","add_ideas = rus_patriot_national_power"),
]
P[("patriots",1945)] = [
 ("cabinet","Третий патриотический кабинет","ВПС ведёт страну в послевоенный мир.","generic_political_pressure","add_political_power = 100"),
 ("postwar_order","Послевоенный порядок","Стабильность и порядок.","generic_political_pressure","add_stability = 0.10"),
 ("russian_world","Русский мир","Россия — центр притяжения для соседей.","generic_national_unity","add_ideas = rus_patriot_russian_world"),
]
PIDEAS = {
 "rus_kadet_liberal_economy": ("Либеральная экономика","Свободный рынок и защищённая собственность.","industrial_capacity_factory = 0.05\n\t\t\t\tconsumer_goods_factor = -0.03\n\t\t\t\tresearch_speed_factor = 0.03",(((50,80,160),(20,30,80)),"⚖",(255,215,0))),
 "rus_kadet_modern_state": ("Современное государство","Эффективное и честное управление.","production_speed_buildings_factor = 0.10\n\t\t\t\tstability_factor = 0.05",(((50,80,160),(20,30,80)),"✪",(255,215,0))),
 "rus_kadet_european_russia": ("Европейская Россия","Россия — часть Европы.","stability_factor = 0.10\n\t\t\t\tresearch_speed_factor = 0.05",(((50,80,160),(20,30,80)),"★",(255,215,0))),
 "rus_eser_peoples_republic": ("Народная республика","Власть трудящихся города и деревни.","stability_factor = 0.08\n\t\t\t\tmonthly_population = 0.10\n\t\t\t\tcommunism_drift = -0.02",(((60,130,70),(20,60,30)),"☘",(255,255,255))),
 "rus_eser_social_republic": ("Социальная республика","Справедливость и солидарность.","stability_factor = 0.10\n\t\t\t\twar_support_factor = 0.05",(((60,130,70),(20,60,30)),"✪",(255,255,255))),
 "rus_eser_federation": ("Федерация свободных народов","Равноправный союз народов России.","stability_factor = 0.10\n\t\t\t\tpolitical_power_gain = 0.15",(((60,130,70),(20,60,30)),"★",(255,255,255))),
 "rus_agrarian_prosperity": ("Зажиточная деревня","Крепкий хозяин — опора республики.","consumer_goods_factor = -0.04\n\t\t\t\tstability_factor = 0.05\n\t\t\t\tmonthly_population = 0.05",(((170,140,50),(80,60,15)),"☘",(255,255,240))),
 "rus_agrarian_breadbasket": ("Житница Европы","Русский хлеб кормит полмира.","industrial_capacity_factory = 0.05\n\t\t\t\tstability_factor = 0.05",(((170,140,50),(80,60,15)),"⚙",(255,255,240))),
 "rus_agrarian_green_russia": ("Зелёная Россия","Процветающая крестьянская страна.","stability_factor = 0.10\n\t\t\t\tmonthly_population = 0.10",(((170,140,50),(80,60,15)),"★",(255,255,240))),
 "rus_patriot_great_russia": ("Великая Россия","Сильная держава.","war_support_factor = 0.10\n\t\t\t\tarmy_org_factor = 0.03\n\t\t\t\tindustrial_capacity_factory = 0.03",(((100,100,100),(30,30,30)),"⚑",(255,255,255))),
 "rus_patriot_national_power": ("Национальное могущество","Россия готова к войне.","industrial_capacity_factory = 0.05\n\t\t\t\tarmy_attack_factor = 0.05",(((100,100,100),(30,30,30)),"⚔",(255,255,255))),
 "rus_patriot_russian_world": ("Русский мир","Центр притяжения для соседей.","stability_factor = 0.10\n\t\t\t\tpolitical_power_gain = 0.15",(((100,100,100),(30,30,30)),"★",(255,255,255))),
}
IDEAS.update(PIDEAS)

PARTY_X = {"kadets": 3, "esers": 9, "agrarians": 15, "patriots": 21}
TERM_Y = {1937: 19, 1941: 26, 1945: 33}
VOTE_Y = {1937: 17, 1941: 24, 1945: 31}
PARTY_GEN = {"kadets":"Кадетов","esers":"правых эсеров","agrarians":"Аграрной партии","patriots":"ВПС"}
shared = []
roots = []
for (party, term), fs in P.items():
    cx = PARTY_X[party]; y0 = TERM_Y[term]
    pre = f"P{term%100}" ; code = {"kadets":"K","esers":"E","agrarians":"A","patriots":"V"}[party]
    ids = [f"RUS_{code}{term%100}_{f[0]}" for f in fs]
    if len(fs) == 5:
        pos = [(cx,y0),(cx-1,y0+1),(cx+1,y0+1),(cx,y0+2),(cx,y0+3)]
        pre_ = [[],[ids[0]],[ids[0]],[ids[1],ids[2]],[ids[3]]]
    else:
        pos = [(cx,y0),(cx,y0+1),(cx,y0+2)]
        pre_ = [[],[ids[0]],[ids[1]]]
    for i,(suf,name,desc,icon,eff) in enumerate(fs):
        fid = ids[i]
        avail = f"has_country_flag = rus_won_{term}_{party}\n\t\t\tdate > {term}.1.1\n\t\t\t{NOCW}"
        s = f"shared_focus = {{\n\tid = {fid}\n\ticon = {G}{icon}\n\tx = {pos[i][0]}\n\ty = {pos[i][1]}\n\tcost = {1 if i==0 else (10 if suf in ('black_repartition','land') else 7)}\n"
        for p_ in pre_[i]: s += f"\tprerequisite = {{ focus = {p_} }}\n"
        if i == 0:
            s += "\tallow_branch = {\n\t\tOR = { NOT = { has_completed_focus = RUS_shadows_of_october } has_country_flag = rus_elections_restored }\n\t}\n"
        s += f"\tavailable = {{\n\t\t\t{avail}\n\t}}\n"
        s += "\tsearch_filters = { FOCUS_FILTER_POLITICAL }\n"
        s += f"\tcompletion_reward = {{\n\t\t\t{eff}\n\t}}\n}}\n"
        shared.append(s)
        L[fid] = name; L[fid+"_desc"] = desc
    roots.append(ids[0])
# ---------------- фокусы выборов и поддержки партии ----------------
ALLOWB = "\tallow_branch = {\n\t\tOR = { NOT = { has_completed_focus = RUS_shadows_of_october } has_country_flag = rus_elections_restored }\n\t}\n"
PNAME_ = {"kadets":"Кадетов","esers":"правых эсеров","agrarians":"Аграрную партию","patriots":"Патриотический союз"}
PICON = {"kadets":"GFX_goal_generic_scientific_exchange","esers":"GFX_goal_generic_political_pressure","agrarians":"GFX_goal_generic_trade","patriots":"GFX_goal_generic_national_unity"}
for term, vy in VOTE_Y.items():
    vid = f"RUS_vote_{term}"
    s_ = f"shared_focus = {{\n\tid = {vid}\n\ticon = GFX_goal_generic_propaganda\n\tx = 12\n\ty = {vy}\n\tcost = 1\n" + ALLOWB
    s_ += "\tavailable = {\n\t\tcustom_trigger_tooltip = {\n\t\t\ttooltip = RUS_vote_auto_tt\n\t\t\thas_country_flag = rus_campaign_started\n\t\t}\n\t}\n"
    s_ += "\tsearch_filters = { FOCUS_FILTER_POLITICAL }\n\tcompletion_reward = {\n\t\tcustom_effect_tooltip = RUS_vote_focus_tt\n\t}\n}\n"
    shared.append(s_)
    L[vid] = f"Предвыборная гонка {term}" if term != 1945 else "Предвыборная гонка 1945 и далее"
    L[vid+"_desc"] = ("Начинается предвыборная гонка. Фокус выполняется сам: в декабре перед плановыми выборами или после объявления послевоенных выборов. "
                      "Выберите партию, которую поддержит правительство, и проводите агитацию в регионах.")
    others = [f"RUS_support_{q}_{term}" for q in PARTY_X]
    for party, cx in PARTY_X.items():
        fid = f"RUS_support_{party}_{term}"
        s_ = f"shared_focus = {{\n\tid = {fid}\n\ticon = {PICON[party]}\n\tx = {cx}\n\ty = {vy+1}\n\tcost = 1\n\tprerequisite = {{ focus = {vid} }}\n"
        s_ += "\tmutually_exclusive = { " + " ".join(f"focus = {o}" for o in others if o != fid) + " }\n"
        s_ += "\tavailable = { rus_campaign_season = yes has_country_flag = rus_campaign_started }\n\tsearch_filters = { FOCUS_FILTER_POLITICAL }\n"
        s_ += f"\tcompletion_reward = {{\n\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_country_flag = rus_support_{party} }} }}\n\t\t\trus_support_party_{party} = yes\n\t\t}}\n\t}}\n}}\n"
        shared.append(s_)
        L[fid] = f"Поддержать {PNAME_[party]}"
        L[fid+"_desc"] = f"Правительство и его сторонники выступят на выборах за {PNAME_[party]}. Откроются агитационные кампании в регионах."
    roots.append(vid)
L["RUS_vote_auto_tt"] = "Выполняется §Yавтоматически§! событием «Начало предвыборной гонки» (1 декабря перед выборами или при назначении послевоенных выборов)"
L["RUS_vote_focus_tt"] = "Начинается предвыборная гонка: выберите партию, которую будете поддерживать, и проводите §Yагитацию§! в регионах"
open(f"{M}/common/national_focus/rus_party_focus.txt","w",encoding="utf-8").write(
 "# Ветки фокусов правящих партий. Доступны только партии-победителю выборов соответствующего года и без гражданской войны.\n\n" + "\n".join(shared))
json.dump(roots, open(os.path.join(os.path.dirname(ICONS_JSON), "party_roots.json"),"w"))

# ---------------- Идеи ----------------
IF = f"{M}/common/ideas/RUS_ideas.txt"
s = open(IF, encoding="utf-8").read()
s = re.sub(r"\n\t\t### Проблемы и партийные духи \(генерируется\) ###.*?### Конец ###\n", "\n", s, flags=re.S)
blk = ["\n\t\t### Проблемы и партийные духи (генерируется) ###"]
for k,(n,d,m,ic) in IDEAS.items():
    blk.append(f"\t\t{k} = {{\n\t\t\tpicture = {k}\n\t\t\tallowed = {{ original_tag = SOV }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n\t\t\t\t{m}\n\t\t\t}}\n\t\t}}\n")
    L[k] = n; L[k+"_desc"] = d
blk.append("\t\t### Конец ###\n")
i = s.rindex("\t}\n}")
s = s[:i] + "\n".join(blk) + s[i:]
open(IF,"w",encoding="utf-8").write(s)
json.dump({k: v[3] for k,v in IDEAS.items()}, open(ICONS_JSON,"w"))

# ---------------- Решения: реформы ----------------
PROB_TRIG = "\n".join(f"\t\t\tNOT = {{ {ptrig(k)} }}" for k in PNAMES)
cat = """rus_reforms_category = {
	icon = generic_political_actions
	allowed = { original_tag = SOV }
	visible = {
		tag = SOV
		NOT = { has_global_flag = rus_civil_war_happened }
		NOT = { has_country_flag = rus_economic_check_done }
	}
	priority = 95
}
"""
open(f"{M}/common/decisions/categories/RUS_reforms_category.txt","w",encoding="utf-8").write(cat)
dec = """rus_reforms_category = {
	rus_anticorruption_campaign = {
		icon = generic_police_action
		cost = 100
		visible = { has_idea = rus_corruption }
		available = {
			rus_parliament_active = yes
			rus_has_majority = yes
		}
		complete_effect = {
			remove_ideas = rus_corruption
			add_stability = -0.02
		}
		ai_will_do = { factor = 1 }
	}
	rus_debt_restructuring = {
		icon = generic_civil_support
		cost = 100
		visible = { NOT = { has_country_flag = rus_war_debts_settled } }
		available = {
			rus_parliament_active = yes
			rus_has_majority = yes
			has_stability > 0.45
		}
		complete_effect = {
			rus_settle_war_debts = yes
		}
		ai_will_do = { factor = 1 }
	}
	rus_grand_coalition = {
		icon = generic_political_discourse
		cost = 75
		visible = { has_idea = rus_ministerial_leapfrog }
		available = {
			rus_parliament_active = yes
			custom_trigger_tooltip = {
				tooltip = rus_grand_coalition_tt
				check_variable = { rus_gov_duma > 299 }
				check_variable = { rus_gov_gos > 99 }
			}
		}
		complete_effect = {
			remove_ideas = rus_ministerial_leapfrog
			add_political_power = 25
		}
		ai_will_do = { factor = 1 }
	}
}
"""
open(f"{M}/common/decisions/RUS_reform_decisions.txt","w",encoding="utf-8").write(dec)
L["rus_reforms_category"] = "Реформы Республики"
L["rus_reforms_category_desc"] = ("Республика несовершенна. Если к §Y1 января 1941 года§! не будет гражданской войны, §Yземельная реформа§! будет завершена и будет решено §Yне менее 4 из 5§! проблем, Россия станет §Gэкономическим гигантом§!.\\n\\n"
  + "\\n".join(f" {PNAMES[k]}: [RUS_Problem_{k}]" for k in PNAMES))
L["rus_anticorruption_campaign"] = "Антикоррупционная кампания"; L["rus_anticorruption_campaign_desc"] = "Чистка министерств от взяточников."
L["rus_debt_restructuring"] = "Реструктуризация долгов"; L["rus_debt_restructuring_desc"] = "Переговоры с кредиторами об отсрочке выплат."
L["rus_grand_coalition"] = "Большая коалиция"; L["rus_grand_coalition_desc"] = "Широкое коалиционное соглашение положит конец министерской чехарде."
L["rus_grand_coalition_tt"] = "Коалиция имеет не менее §Y300§! мест в Думе и §Y100§! в Госсовете"
L["RUS_problem_solved"] = "§Gрешена§!"; L["RUS_problem_open"] = "§Rне решена§!"
sl = []
for k in PNAMES:
    sl.append(f"defined_text = {{\n\tname = RUS_Problem_{k}\n\ttext = {{\n\t\ttrigger = {{ {ptrig(k)} }}\n\t\tlocalization_key = RUS_problem_open\n\t}}\n\ttext = {{\n\t\tlocalization_key = RUS_problem_solved\n\t}}\n}}\n")
open(f"{M}/common/scripted_localisation/RUS_reforms_scripted_localisation.txt","w",encoding="utf-8").write("\n".join(sl))

# ---------------- Событие 1941 ----------------
ev = """add_namespace = rus_reforms

# Скрытое: итоги реформ к 1941 году
country_event = {
	id = rus_reforms.1
	hidden = yes
	is_triggered_only = yes

	immediate = {
		set_country_flag = rus_economic_check_done
		set_temp_variable = { rus_solved = 0 }
""" + "".join(f"\t\tif = {{ limit = {{ NOT = {{ {ptrig(k)} }} }} add_to_temp_variable = {{ rus_solved = 1 }} }}\n" for k in PNAMES) + """		if = {
			limit = {
				NOT = { has_global_flag = rus_civil_war_happened }
				NOT = { has_country_flag = rus_denikin_regime }
				NOT = { has_idea = rus_unfinished_land_reform }
				check_variable = { rus_solved > 3 }
			}
			country_event = rus_reforms.2
		}
		else_if = {
			limit = {
				NOT = { has_global_flag = rus_civil_war_happened }
				check_variable = { rus_solved > 1 }
			}
			country_event = rus_reforms.3
		}
		else = {
			country_event = rus_reforms.4
		}
	}
}

# Экономический гигант
country_event = {
	id = rus_reforms.2
	title = rus_reforms.2.t
	desc = rus_reforms.2.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_reforms.2.a
		remove_ideas = rus_civil_war_scars
		remove_ideas = rus_catching_up
		add_ideas = rus_economic_giant
		add_research_slot = 1
		""" + civ(3).replace("\n\t\t\t","\n\t\t") + """
		""" + civ(3).replace("\n\t\t\t","\n\t\t") + """
		""" + civ(2).replace("\n\t\t\t","\n\t\t") + """
		""" + mil(3).replace("\n\t\t\t","\n\t\t") + """
		""" + mil(3).replace("\n\t\t\t","\n\t\t") + """
		add_stability = 0.05
	}
}

# Догоняющая модернизация
country_event = {
	id = rus_reforms.3
	title = rus_reforms.3.t
	desc = rus_reforms.3.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_reforms.3.a
		add_ideas = rus_catching_up
		""" + civ(2).replace("\n\t\t\t","\n\t\t") + """
		""" + mil(2).replace("\n\t\t\t","\n\t\t") + """
	}
}

# Упущенные возможности
country_event = {
	id = rus_reforms.4
	title = rus_reforms.4.t
	desc = rus_reforms.4.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_reforms.4.a
		add_stability = -0.05
	}
}
"""
open(f"{M}/events/RUS_reforms.txt","w",encoding="utf-8").write(ev)
L["rus_reforms.2.t"] = "Русское экономическое чудо"
L["rus_reforms.2.d"] = ("Иностранные газеты пишут о «русском чуде». Земельная реформа завершена, коррупция побеждена, долги реструктурированы. По объёму промышленного производства Республика уступает только Соединённым Штатам. Россия стала экономическим гигантом.")
L["rus_reforms.2.a"] = "Великая Россия — свободная Россия!"
L["rus_reforms.3.t"] = "Догоняющая модернизация"
L["rus_reforms.3.d"] = "Часть реформ удалась, и экономика растёт. Но нерешённые проблемы не дают России стать по-настоящему великой экономической державой."
L["rus_reforms.3.a"] = "Мы на верном пути."
L["rus_reforms.4.t"] = "Упущенные возможности"
L["rus_reforms.4.d"] = "Реформы буксуют. Пока Республика не решит свои внутренние проблемы, об экономическом рывке нечего и думать."
L["rus_reforms.4.a"] = "Жаль."
L["RUS_party_focus_tt"] = ""
for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_reforms_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')
print("ideas", len(IDEAS), "party focuses", sum(len(v) for v in P.values()))
