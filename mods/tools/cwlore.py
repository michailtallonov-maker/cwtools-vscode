"""Лор второй гражданской войны: события во время войны, взятие крупных городов, послевоенные цепочки
красных и Российского государства (Таборицкий, Земский собор, коронация) и механика «Левое подполье».
Запуск: python3 -I tools/cwlore.py democratic_russia   (сразу после civilwar.py)"""
import sys, os, re
M = sys.argv[1]
L = {}
NS = "rus_cwlore"

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

EV = []
def ev(n, title, desc, pic, opts, trigger=None, descs=None, immediate=None, hidden=False):
    """opts: [(текст, эффект, ai, trigger)]; descs: [(текст, trigger)] — варианты описания"""
    k = f"{NS}.{n}"
    s = f"country_event = {{\n\tid = {k}\n"
    if hidden:
        s += "\thidden = yes\n"
    else:
        s += f"\ttitle = {k}.t\n"
        L[f"{k}.t"] = title
        if descs:
            for i, (d, tr) in enumerate(descs):
                s += f"\tdesc = {{\n\t\ttext = {k}.d{i}\n\t\ttrigger = {{ {tr} }}\n\t}}\n"
                L[f"{k}.d{i}"] = d
        else:
            s += f"\tdesc = {k}.d\n"
            L[f"{k}.d"] = desc
        s += f"\tpicture = GFX_report_event_{pic}\n"
    s += "\tis_triggered_only = yes\n"
    if trigger:
        s += f"\ttrigger = {{\n\t\t{trigger}\n\t}}\n"
    if immediate:
        s += f"\timmediate = {{\n\t\t{immediate}\n\t}}\n"
    for i, o in enumerate(opts):
        txt, eff, ai = o[0], o[1], o[2]
        tr = o[3] if len(o) > 3 else None
        key = f"{k}.{'abcdef'[i]}"
        L[key] = txt
        s += f"\toption = {{\n\t\tname = {key}\n"
        if tr:
            s += f"\t\ttrigger = {{ {tr} }}\n"
        if ai is not None:
            s += f"\t\tai_chance = {{ base = {ai} }}\n"
        if eff:
            s += "\t\t" + eff.replace("\n", "\n\t\t") + "\n"
        s += "\t}\n"
    EV.append(s + "}\n")

RED = "has_country_flag = rus_red_rebels"
BLK = "has_country_flag = rus_black_rebels"
REP = "tag = SOV"
WAR = "has_war = yes"

# =====================================================================
# Во время войны — Временное правительство
# =====================================================================
ev(1, "Беженцы в Москве",
   "С Урала и с юга в Москву идут эшелоны беженцев: семьи рабочих, бежавшие от чёрных, и купцы, бежавшие от красных. Вокзалы забиты, в городе тиф.\n\nВременное правительство должно решить, что с ними делать.",
   "generic_train",
   [("Открыть приюты и столовые", "add_political_power = -50\nadd_stability = 0.03", 60),
    ("Всех годных — в рабочие батальоны", "add_manpower = 20000\nadd_stability = -0.03", 40)], trigger=WAR)
ev(2, "Студенческие батальоны",
   "Студенты Московского и Петроградского университетов записываются добровольцами. Ректоры умоляют правительство оставить хотя бы старшекурсников: без них стране некого будет учить.",
   "spain_civil_war_volunteers_02",
   [("Все — на фронт", "add_manpower = 15000\nadd_war_support = 0.03", 50),
    ("Студенты нужны в аудиториях", "add_political_power = 25\nadd_stability = 0.02", 50)], trigger=WAR)
ev(3, "Хлебный кризис",
   "Поволжье у красных, Кубань у чёрных. Москве и Петрограду не хватает хлеба, в очередях дерутся.",
   "gathering_protest",
   [("Закупить зерно за границей", "add_political_power = -75\nadd_stability = 0.05", 50),
    ("Продовольственные отряды в деревню", "add_political_power = 25\nadd_stability = -0.05\nadd_popularity = { ideology = communism popularity = 0.02 }", 50)], trigger=WAR)
ev(4, "Кредиторы требуют гарантий",
   "Парижские и лондонские банки готовы дать новый заём на оружие, но требуют, чтобы Временное правительство признало все долги империи и отдало в концессию уральские рудники.",
   "merchant_ship_01",
   [("Признать долги — нам нужно оружие", "add_political_power = -50\nadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 2500 producer = ROOT }", 60),
    ("Россия не продаётся", "add_political_power = 50\nadd_war_support = 0.03", 40)], trigger=WAR)
# =====================================================================
# Во время войны — Советская Россия
# =====================================================================
ev(11, "Чрезвычайная комиссия",
   "В Свердловске создана Всероссийская чрезвычайная комиссия. Её председатель требует права расстреливать «врагов революции» без суда.",
   "soviet_purge_officers_02",
   [("Красный террор — ответ на белый", "add_stability = 0.05\nadd_war_support = 0.05\nadd_political_power = -25", 50),
    ("Революционная законность", "add_political_power = 50\nadd_stability = -0.02", 50)], trigger=WAR)
ev(12, "Троцкий и Зиновьев",
   "На заседании Реввоенсовета Троцкий и Зиновьев снова сцепились: Троцкий требует бросить всё на фронт, Зиновьев — укреплять партию в тылу.",
   "stalin_meeting",
   [("Прав Троцкий: всё для фронта", "army_experience = 25\nadd_war_support = 0.05", 50),
    ("Прав Зиновьев: партия решает всё", "add_political_power = 75\nadd_stability = 0.02", 50)], trigger=WAR)
ev(13, "Поезд Предреввоенсовета",
   "Бронированный поезд Троцкого колесит по фронтам: типография, телеграф, трибунал и оркестр. Где появляется поезд, там дезертиров расстреливают, а отступающие полки снова идут в атаку.",
   "generic_train",
   [("Наркомвоен на фронте", "army_experience = 20\nadd_war_support = 0.05", None)], trigger=WAR)
# =====================================================================
# Во время войны — Российское государство
# =====================================================================
ev(21, "Чёрные сотни",
   "Отряды чернорубашечников врываются в еврейские местечки и рабочие слободки. Погромы идут с молчаливого согласия местных комендантов. Офицеры старой армии в ужасе, а Родзаевский медлит с ответом.",
   "generic_riot",
   [("Остановить погромщиков — армии нужна дисциплина", "add_stability = 0.03\nadd_political_power = -50", 50),
    ("Сделать вид, что ничего не происходит", "add_war_support = 0.05\nadd_stability = -0.05", 50)], trigger=WAR)
ev(22, "Деньги промышленников",
   "Ростовские и донецкие заводчики готовы финансировать Национальный Союз — в обмен на обещание, что после победы заводы останутся в их руках, а профсоюзы будут запрещены.",
   "tank_factory",
   [("Принять деньги", "add_political_power = 75", 60),
    ("Реквизировать заводы для фронта", "add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 2000 producer = ROOT }\nadd_stability = -0.03", 40)], trigger=WAR)
ev(23, "Иностранные корреспонденты",
   "Американские и британские газеты пишут о казнях и погромах на землях Российского государства. Корреспонденты просят разрешения поехать на фронт.",
   "gathering_protest",
   [("Выслать писак из страны", "add_war_support = 0.03\nadd_political_power = -25", 50),
    ("Показать им «порядок» в Ростове", "add_political_power = -25\nadd_stability = 0.02", 50)], trigger=WAR)
# =====================================================================
# Взятие крупных городов
# =====================================================================
CITIES = [
 (219, "Москва", "Взятие Москвы",
  "Над Кремлём поднято красное знамя! Красная гвардия прошла по Тверской, рабочие окраины встречают её цветами. Троцкий выступает с балкона Моссовета: «Революция вернулась домой».",
  "Чернорубашечники маршируют по Красной площади, звонят колокола Ивана Великого. Родзаевский въезжает в Кремль на белом коне — как обещал своим соратникам двадцать лет назад.",
  "Москва снова наша! Временное правительство возвращается в древнюю столицу, на улицах плачут и обнимаются.",
  "add_stability = 0.10\nadd_war_support = 0.05\nadd_political_power = 100", "soviet_tank_parade"),
 (195, "Петроград", "Взятие Петрограда",
  "Колыбель революции снова красная. Матросы Кронштадта перешли на сторону Советов, у Смольного выставлены пулемёты.",
  "Национальный Союз взял Петроград. Чёрные знамёна висят на Зимнем дворце, а по Невскому идут казачьи сотни.",
  "Петроград освобождён. Над Таврическим дворцом снова бело-сине-красный флаг.",
  "add_stability = 0.05\nadd_political_power = 75", "generic_military_parade"),
 (653, "Свердловск", "Взятие Свердловска",
  "Красная столица Урала снова под контролем Советов. Заводы Верх-Исетского работают в три смены.",
  "Красная столица пала! Чёрные войска входят в Свердловск, комиссары бегут за Каму.",
  "Красная столица пала! Уральские заводы снова работают на Республику.",
  "add_political_power = 50\nadd_war_support = 0.05", "soviet_soldiers_tank"),
 (218, "Ростов", "Взятие Ростова",
  "Ростов, столица чёрных, взят штурмом. Красные бронепоезда стоят на вокзале, над городской думой — красный флаг.",
  "Ростов снова наш. Столица Национального Союза отбита у врага, казачьи сотни проходят по Садовой.",
  "Ростов, столица Национального Союза, взят. Дон открыт для Республики.",
  "add_political_power = 50\nadd_war_support = 0.05", "generic_army"),
 (217, "Царицын", "Взятие Царицына",
  "Царицын — ключ к Волге — снова в руках красных. Хлеб Поволжья пойдёт в рабочие города.",
  "Царицын пал. Национальный Союз перерезал Волгу: красным больше не получить бакинской нефти.",
  "Царицын в руках Республики. Волга открыта для наших пароходов.",
  "add_political_power = 40\nadd_war_support = 0.03", "chinese_soldiers_fighting"),
 (249, "Казань", "Взятие Казани",
  "Казань наша. Золотой запас, хранившийся в банке, взят под охрану Реввоенсовета.",
  "Казань взята. В подвалах банка нашли часть золотого запаса — война будет оплачена.",
  "Казань освобождена. Татарские депутаты присягают Временному правительству.",
  "add_political_power = 40\nadd_stability = 0.03", "spain_civil_war_soldiers"),
 (408, "Владивосток", "Взятие Владивостока",
  "Красный флаг над Владивостоком. Тихоокеанский порт и склады с иностранным оружием — наши.",
  "Владивосток взят. Отсюда до Харбина — рукой подать: эмиграция и японские союзники ближе, чем когда-либо.",
  "Владивосток снова республиканский. В порту разгружают американские пароходы с оружием.",
  "add_political_power = 30\nadd_war_support = 0.03", "merchant_ship_01"),
]
for i, (st, city, title, dr, db, dp, eff, pic) in enumerate(CITIES):
    ev(40 + i, title, None, pic,
       [("Вся власть Советам!", eff, None, RED), ("Слава Вождю!", eff, None, BLK), ("Да здравствует Республика!", eff, None, REP)],
       descs=[(dr, RED), (db, BLK), (dp, REP)])
CITY_ON = "".join(f"""				if = {{
					limit = {{ FROM.FROM = {{ state = {st} }} ROOT = {{ NOT = {{ has_country_flag = rus_took_{st} }} }} }}
					ROOT = {{
						set_country_flag = rus_took_{st}
						country_event = {{ id = {NS}.{40 + i} days = 1 }}
					}}
				}}
""" for i, (st, *_r) in enumerate(CITIES))
w("common/on_actions/RUS_cw_lore_on_actions.txt", f"""# Взятие крупных городов во второй гражданской войне (генерируется tools/cwlore.py)
on_actions = {{
	on_state_control_changed = {{
		effect = {{
			if = {{
				limit = {{
					has_global_flag = rus_cw_lore_ready
					ROOT = {{ rus_is_russian_gov = yes }}
					FROM = {{ rus_is_russian_gov = yes }}
				}}
{CITY_ON}			}}
		}}
	}}
}}
""")

# =====================================================================
# После войны — Советская Россия
# =====================================================================
ev(50, "Парад Победы",
   "Красная площадь. Мимо трибуны у Кремлёвской стены идут полки Красной армии, бронепоезда дают салют на Москве-Сортировочной. Над Россией снова красное знамя.\n\nТроцкий говорит без бумажки больше часа: «Россия — только начало».",
   "soviet_tank_parade",
   [("Вся власть Советам!", "add_stability = 0.05\nadd_war_support = 0.05", None)])
ev(51, "Судьба Временного правительства",
   "Министры Временного правительства не успели бежать: Керенский и Милюков арестованы на вокзале. ЧК предлагает открытый процесс — «чтобы весь мир видел, кто предал революцию».",
   "soviet_purge_trial",
   [("Открытый процесс", "add_stability = 0.05\nadd_political_power = 50\nadd_popularity = { ideology = democratic popularity = -0.05 }", 60),
    ("Выслать за границу", "add_political_power = -25\nadd_stability = 0.02", 40)])
ev(52, "Революция без границ",
   "Съезд пошёл за Троцким. «Перманентная революция» — теперь не лозунг, а программа: в Берлин, Варшаву и Пекин отправляются агенты Красного Интернационала.",
   "stalin_propaganda",
   [("Пролетарии всех стран, соединяйтесь!", "add_war_support = 0.05\nadd_political_power = 50", None)])
ev(53, "Политбюро",
   "Зиновьев, Каменев и их сторонники формируют коллективное руководство. Никаких вождей, никаких культов — только решения Политбюро. Многие в партии вздыхают с облегчением.",
   "stalin_meeting",
   [("Партия — превыше всего", "add_stability = 0.05\nadd_political_power = 50", None)])
ev(54, "«Обогащайтесь!»",
   "Бухарин выступает перед крестьянскими делегатами: «Всем крестьянам надо сказать: обогащайтесь, развивайте своё хозяйство!» Левые в ярости, а на рынках снова появляется хлеб.",
   "worker_protests",
   [("Смычка города и деревни", "add_stability = 0.05\nadd_political_power = 25\nadd_manpower = 20000", None)])

# =====================================================================
# После войны — Российское государство
# =====================================================================
ev(60, "Парад Победы в Москве",
   "По Красной площади идут колонны в чёрных рубашках, казачьи сотни и юнкера из эмигрантских училищ. На трибуне — Родзаевский, генералы и иерархи Церкви. Над Кремлём поднято чёрно-жёлто-белое знамя.\n\nНо в рабочих кварталах тихо и мрачно: красные ушли в подполье.",
   "generic_military_parade",
   [("Россия — для русских!", "add_war_support = 0.05\nadd_political_power = 50", None)])
# путь Таборицкого
ev(61, "Таборицкий у власти",
   "Сергей Таборицкий принёс присягу в Грановитой палате. Соратник Родзаевского, в молодости он стрелял в Милюкова в Берлине — и попал в Набокова. Теперь он Вождь Российского государства.\n\nПервое же его выступление пугает даже соратников: «Россию погубили инородцы и масоны. Мы очистим страну».",
   "generic_military_parade",
   [("Новый Вождь", "add_political_power = 50", None)])
ev(62, "Чистка Национального Союза",
   "Таборицкий не доверяет никому из старой гвардии Родзаевского. Младороссы Казем-Бека слишком любят монархию, сменовеховцы Устрялова — слишком мягки к красным. Списки уже составлены.",
   "soviet_purge_politicians",
   [("Чистка: убрать младороссов и сменовеховцев", """add_political_power = 100
add_stability = -0.03
if = {
	limit = { has_character = RUS_alexander_kazembek }
	retire_character = RUS_alexander_kazembek
}
if = {
	limit = { has_character = RUS_nikolay_ustryalov }
	retire_character = RUS_nikolay_ustryalov
}""", 70),
    ("Пощадить старых соратников", "add_political_power = -50\nadd_stability = 0.02", 30)])
ev(63, "Расовые законы",
   "Таборицкий подписал законы «О защите русской нации». Евреи изгоняются с государственной службы, из университетов и армии; их имущество описывается, семьи выселяются за черту городов. Учёные, врачи и инженеры бегут за границу, иностранные посольства выражают протест.\n\nГенералы молчат. Церковь молчит. Россия молчит.",
   "generic_riot",
   [("Законы вступают в силу", "add_ideas = rus_rs_racial_laws", 80),
    ("Генералы требуют отложить законы", "add_political_power = -100\nadd_stability = -0.05", 20)])
# путь монархии
ev(70, "Земский собор",
   "Впервые с 1613 года в Москве собран Земский собор: дворяне, духовенство, казаки, купцы и крестьяне. После трёх дней споров собор единогласно призывает на престол Николая Александровича Романова, пережившего революцию в датском изгнании.",
   "rus_state_council",
   [("Боже, царя храни!", "add_stability = 0.05\nadd_political_power = 50", None)])
ev(71, "Царь возвращается",
   "Царский поезд прибыл на Николаевский вокзал. Николай II, постаревший и седой, выходит на перрон — и толпа опускается на колени. Многие плачут: для них это конец двадцатилетней Смуты.",
   "generic_train",
   [("Конец Смуты", "add_stability = 0.05\nadd_war_support = 0.05", None)])
ev(72, "Коронация",
   "Успенский собор. Патриарх возлагает на Николая II корону Российской империи, звонят все колокола Кремля. После коронации император должен объявить, как он будет править.",
   "royal_parade",
   [("Манифест о незыблемости самодержавия", "add_political_power = 100\nadd_popularity = { ideology = neutrality popularity = 0.05 }", 60),
    ("Манифест о созыве Государственной думы", "add_stability = 0.05\nadd_popularity = { ideology = democratic popularity = 0.05 }", 40)])

# =====================================================================
# Кризис: убийство Керенского и Государственный совет
# =====================================================================
ev(90, "Убийство Керенского",
   "Таврический дворец, заседание Государственного совета. Когда президент Керенский поднялся на трибуну, молодой офицер в штатском выстрелил в него трижды из браунинга. Керенский скончался по дороге в Мариинскую больницу. Убийцу растерзала толпа — кто стоял за ним, чернорубашечники или красные, так и не узнали.\n\n"
   "По Конституции 1918 года власть переходит к §YГосударственному совету§!: председателям обеих палат, министрам и Верховному главнокомандующему. Объявлено чрезвычайное положение, выборы отложены до его отмены.",
   "rus_state_council",
   [("Республика осиротела", """if = {
	limit = { has_character = RUS_alexander_kerensky }
	retire_character = RUS_alexander_kerensky
}
if = {
	limit = { check_variable = { rus_esers_leader = 0 } }
	set_variable = { rus_esers_leader = 1 }
}
set_country_flag = rus_state_council
if = {
	limit = { NOT = { has_character = RUS_state_council } }
	recruit_character = RUS_state_council
}
set_politics = { ruling_party = democratic elections_allowed = yes }
promote_character = RUS_state_council
add_stability = -0.05
add_war_support = 0.05""", None)])

# =====================================================================
# Механика «Левое подполье» (после победы Российского государства)
# =====================================================================
ev(80, None, None, None, [("ОК", None, None)], hidden=True, immediate="""if = {
			limit = { has_country_flag = rus_left_resistance_active }
			if = {
				limit = { has_country_flag = rus_lr_informers }
				add_to_variable = { rus_left_resistance = 2 }
			}
			else = {
				add_to_variable = { rus_left_resistance = 5 }
			}
			if = {
				limit = { check_variable = { rus_left_resistance > 99 } }
				country_event = { id = rus_cwlore.81 }
			}
			country_event = { id = rus_cwlore.80 days = 30 }
		}""")
ev(81, "Восстание в Иваново-Вознесенске",
   "Подполье вышло на улицы. Ткачи Иваново-Вознесенска разоружили полицию и подняли красные флаги; забастовка перекинулась на Шую и Кинешму. Карательные отряды едут на восток, но порядка в стране больше нет.",
   "worker_protests",
   [("Подавить восстание", "add_stability = -0.10\nadd_war_support = -0.05\nset_variable = { rus_left_resistance = 70 }", None)])
ev(82, "Подполье разгромлено",
   "Последние явки раскрыты, типографии разбиты, руководители подполья арестованы или бежали за границу. В рабочих кварталах ещё ненавидят новую власть, но открыто бороться больше некому.",
   "soviet_purge_trial",
   [("Порядок восстановлен", "clr_country_flag = rus_left_resistance_active\nremove_ideas = rus_left_underground\nadd_stability = 0.10", None)])

EFF = f"""# Лор второй гражданской войны (генерируется tools/cwlore.py)
# Вызывается в конце раскола (скоуп — Временное правительство)
rus_cw_lore_schedule = {{
	# события взятия городов включаются через 2 дня: передача юга RSG и раскол — не «взятие»
	country_event = {{ id = {NS}.99 days = 2 }}
	country_event = {{ id = {NS}.1 days = 20 }}
	country_event = {{ id = {NS}.2 days = 60 }}
	country_event = {{ id = {NS}.3 days = 120 }}
	country_event = {{ id = {NS}.4 days = 180 }}
	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
		event_target:rus_red_state = {{
			country_event = {{ id = {NS}.11 days = 20 }}
			country_event = {{ id = {NS}.12 days = 75 }}
			country_event = {{ id = {NS}.13 days = 140 }}
		}}
	}}
	if = {{
		limit = {{ event_target:rus_black_state = {{ exists = yes }} }}
		event_target:rus_black_state = {{
			country_event = {{ id = {NS}.21 days = 20 }}
			country_event = {{ id = {NS}.22 days = 75 }}
			country_event = {{ id = {NS}.23 days = 140 }}
		}}
	}}
}}

# «Последний конец»: Деникин распускает Государственный совет и берёт власть
rus_denikin_seizes_power = {{
	clr_country_flag = rus_state_council
	set_country_flag = rus_denikin_regime
	add_ideas = rus_denikin_regime
	if = {{
		limit = {{ NOT = {{ has_character = RUS_anton_denikin }} }}
		recruit_character = RUS_anton_denikin
	}}
	set_party_name = {{ ideology = neutrality long_name = RUS_party_military_long name = RUS_party_military }}
	set_politics = {{ ruling_party = neutrality elections_allowed = no }}
	promote_character = RUS_anton_denikin
	if = {{
		limit = {{ has_character = RUS_state_council }}
		retire_character = RUS_state_council
	}}
}}

# Победа Российского государства: красные уходят в подполье
rus_left_resistance_start = {{
	set_country_flag = rus_left_resistance_active
	set_variable = {{ rus_left_resistance = 60 }}
	add_ideas = rus_left_underground
	country_event = {{ id = {NS}.80 days = 30 }}
}}
# Подполье разгромлено?
rus_lr_check = {{
	if = {{
		limit = {{ check_variable = {{ rus_left_resistance < 1 }} }}
		set_variable = {{ rus_left_resistance = 0 }}
		country_event = {{ id = {NS}.82 }}
	}}
}}
"""
w("common/scripted_effects/RUS_cw_lore_effects.txt", EFF)

IDEAS = {
 "rus_left_underground": ("Левое подполье", "rus_red_agitation",
    "Красные проиграли войну, но не сдались: в рабочих кварталах действуют подпольные ячейки, взрываются склады, бастуют заводы.",
    [("stability_factor", -0.10), ("industrial_capacity_factory", -0.10), ("political_power_gain", -0.10)]),
 "rus_rs_racial_laws": ("Законы «О защите русской нации»", "rus_black_legion_idea",
    "Евреи изгнаны со службы, из университетов и армии. Режим получил врага, на которого можно списать все беды, — а страна потеряла учёных, врачей и инженеров.",
    [("stability_factor", 0.03), ("political_power_gain", 0.05), ("research_speed_factor", -0.10), ("production_factory_efficiency_gain_factor", -0.05)]),
}
ib = "ideas = {\n\tcountry = {\n"
for k, (n, pic, d, mods) in IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tallowed = {{ original_tag = SOV }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
w("common/ideas/RUS_cw_lore_ideas.txt", ib + "\t}\n}\n")

w("common/decisions/categories/RUS_left_resistance_category.txt", """rus_left_resistance_category = {
	icon = generic_political_actions
	allowed = { original_tag = SOV }
	visible = { has_country_flag = rus_left_resistance_active }
	priority = 101
}
""")
L["rus_left_resistance_category"] = "Левое подполье"
L["rus_left_resistance_category_desc"] = ("Сила подполья: §R[?rus_left_resistance|0]§! из 100. Каждый месяц она растёт на 5 (с сетью осведомителей — на 2). "
    "При 100 вспыхивает восстание. Когда сила упадёт до нуля, подполье будет разгромлено и дух «Левое подполье» исчезнет.")
DEC = [
 ("rus_lr_raids", "Облавы в рабочих кварталах", "Полиция и чернорубашечники прочёсывают слободки.", "generic_police_action", 50, 30, 15, "add_stability = -0.02", None),
 ("rus_lr_punitive", "Карательные экспедиции", "Отряды Чёрного легиона идут в Поволжье и на Урал.", "oppression", 75, 60, 25, "add_stability = -0.05\n\t\t\tadd_war_support = 0.03", None),
 ("rus_lr_amnesty", "Амнистия раскаявшимся", "Кто сдаст оружие и выдаст товарищей — будет прощён.", "eng_propaganda_campaigns", 75, 90, 10, "add_stability = 0.03", None),
 ("rus_lr_informers", "Сеть осведомителей", "Агенты в каждом цеху: подполье будет расти медленнее.", "generic_police_action", 100, 0, 10, "set_country_flag = rus_lr_informers",
  "NOT = { has_country_flag = rus_lr_informers }"),
]
dec = "rus_left_resistance_category = {\n"
for did, n, d, icon, cost, reen, minus, eff, vis in DEC:
    L[did] = n; L[did + "_desc"] = d; L[did + "_tt"] = f"Сила подполья: §G−{minus}§!"
    dec += f"\t{did} = {{\n\t\ticon = {icon}\n\t\tcost = {cost}\n"
    if reen: dec += f"\t\tdays_re_enable = {reen}\n"
    if vis: dec += f"\t\tvisible = {{ {vis} }}\n"
    dec += f"""		available = {{ has_country_flag = rus_left_resistance_active }}
		complete_effect = {{
			custom_effect_tooltip = {did}_tt
			hidden_effect = {{
				subtract_from_variable = {{ rus_left_resistance = {minus} }}
				rus_lr_check = yes
			}}
			{eff}
		}}
		ai_will_do = {{ factor = 5 }}
	}}
"""
w("common/decisions/RUS_left_resistance_decisions.txt", dec + "}\n")

EV.append(f"""# Скрытое: включить события взятия городов
country_event = {{
	id = {NS}.99
	hidden = yes
	is_triggered_only = yes
	immediate = {{
		set_global_flag = rus_cw_lore_ready
	}}
}}
""")
w(f"events/RUS_cw_lore.txt", f"add_namespace = {NS}\n\n" + "\n".join(EV))

# =====================================================================
# Привязка к фокусам и к расколу
# =====================================================================
def hook(path, fid, text):
    p = f"{M}/{path}"; s = open(p, encoding="utf-8").read()
    i = s.index(f"\t\tid = {fid}\n")
    j = s.index("completion_reward = {\n", i) + len("completion_reward = {\n")
    end = s.index("\n\t\t}\n", j)
    if text.split("\n")[0] in s[j:end]:
        return
    s = s[:j] + "".join(f"\t\t\t{l}\n" for l in text.split("\n")) + s[j:]
    open(p, "w", encoding="utf-8").write(s)
RF, BF = "common/national_focus/rus_communist.txt", "common/national_focus/rus_fascist.txt"
hook(RF, "RUS_RR_soviet_russia", f"country_event = {{ id = {NS}.50 days = 1 }}\ncountry_event = {{ id = {NS}.51 days = 20 }}")
hook(RF, "RUS_RR_permanent_revolution", f"country_event = {{ id = {NS}.52 days = 1 }}")
hook(RF, "RUS_RR_party_center", f"country_event = {{ id = {NS}.53 days = 1 }}")
hook(RF, "RUS_RR_party_right", f"country_event = {{ id = {NS}.54 days = 1 }}")
hook(BF, "RUS_RS_one_russia", f"country_event = {{ id = {NS}.60 days = 1 }}\nrus_left_resistance_start = yes")
hook(BF, "RUS_RS_fascist_state", f"country_event = {{ id = {NS}.61 days = 1 }}\ncountry_event = {{ id = {NS}.62 days = 30 }}\ncountry_event = {{ id = {NS}.63 days = 60 }}")
hook(BF, "RUS_RS_restore_monarchy", f"country_event = {{ id = {NS}.70 days = 1 }}")
hook(BF, "RUS_RS_return_of_the_tsar", f"country_event = {{ id = {NS}.71 days = 1 }}")
hook(BF, "RUS_RS_coronation", f"country_event = {{ id = {NS}.72 days = 1 }}")

CE = f"{M}/common/scripted_effects/RUS_civil_war_effects.txt"
ce = open(CE, encoding="utf-8").read()
a = ce.index("rus_start_black_uprising = {")
old = "\tcountry_event = { id = rus_civilwar.10 days = 3 }\n"
k = ce.index(old, a)
if "rus_cw_lore_schedule = yes" not in ce:
    ce = ce[:k] + "\trus_cw_lore_schedule = yes\n" + ce[k:]
    open(CE, "w", encoding="utf-8").write(ce)

from PIL import Image, ImageDraw, ImageFilter
import random
def sepia(im):
    g = im.convert("L")
    return Image.merge("RGB", [g.point(lambda v: min(255, int(v * 1.07 + 18))), g.point(lambda v: int(v * 0.92 + 8)), g.point(lambda v: int(v * 0.72))])
def council_picture(W=210, H=176, seed=1613):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), (70, 52, 36)); d = ImageDraw.Draw(im)
    for y in range(H):  # свет из окон сверху
        c = int(95 - 50 * y / H); d.line([(0, y), (W, y)], fill=(c + 30, c + 15, c))
    # своды и колонны палаты
    for k, x in enumerate((0, 52, 105, 158)):
        d.pieslice([x - 10, -40, x + 62, 60], 0, 180, fill=(110, 85, 60), outline=(40, 28, 18), width=2)
    for x in (0, 52, 105, 158, 210):
        d.rectangle([x - 5, 20, x + 5, H], fill=(55, 40, 28))
    # окна со светом
    for x in (26, 79, 132, 185):
        d.ellipse([x - 9, 18, x + 9, 48], fill=(215, 190, 140))
    # помост, стол под красным сукном, царское место
    d.rectangle([60, 78, 150, 92], fill=(150, 40, 35))
    d.rectangle([97, 52, 113, 78], fill=(120, 90, 40)); d.ellipse([99, 46, 111, 58], fill=(185, 150, 70))
    d.ellipse([101, 62, 109, 70], fill=(225, 200, 170))
    # ряды делегатов (дальние — мельче)
    for row in range(5):
        y = 92 + row * 17; r = 4 + row * 1.6
        n = int(W / (2.6 * r)) + 2
        for i in range(n):
            x = i * W / (n - 1) + rnd.uniform(-2, 2)
            robe = rnd.choice([(60, 40, 30), (35, 30, 28), (95, 30, 28), (80, 70, 50), (45, 45, 60)])
            d.pieslice([x - r * 1.5, y + r * 0.6, x + r * 1.5, y + r * 4], 180, 360, fill=robe)
            d.ellipse([x - r * 0.7, y - r * 0.4, x + r * 0.7, y + r], fill=(205, 170, 140))
            if rnd.random() < 0.5:
                d.pieslice([x - r * 0.7, y + r * 0.2, x + r * 0.7, y + r * 1.8], 0, 180, fill=(110, 95, 80))  # бороды
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    px = im.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            v = max(0.35, 1 - 0.45 * (dx * dx + dy * dy)); n_ = rnd.randint(-10, 10)
            r_, g_, b_ = px[x, y]; px[x, y] = (int(r_ * v) + n_, int(g_ * v) + n_, int(b_ * v) + n_)
    return sepia(im)
def council_portrait(W=156, H=210):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        c = int(40 + 50 * y / H); d.line([(0, y), (W, y)], fill=(c, c + 8, c + 22))
    # Таврический дворец: купол, фронтон, колоннада, крылья
    d.ellipse([58, 40, 98, 80], fill=(215, 210, 195)); d.rectangle([75, 28, 81, 42], fill=(200, 190, 160))
    d.rectangle([20, 100, 136, 150], fill=(225, 215, 190))
    d.polygon([(40, 92), (78, 66), (116, 92)], fill=(235, 225, 200), outline=(120, 110, 90))
    d.rectangle([40, 92, 116, 100], fill=(210, 200, 175))
    for x in range(44, 116, 12):
        d.rectangle([x, 100, x + 5, 150], fill=(250, 245, 230)); d.line([(x + 6, 100), (x + 6, 150)], fill=(150, 140, 120))
    d.rectangle([14, 150, 142, 158], fill=(170, 160, 140))
    for i, c in enumerate(((255, 255, 255), (0, 57, 166), (213, 43, 30))):
        d.rectangle([0, 172 + i * 12, W, 184 + i * 12], fill=c)
    return im
os.makedirs(f"{M}/gfx/event_pictures", exist_ok=True)
council_picture().convert("RGBA").save(f"{M}/gfx/event_pictures/rus_state_council.dds")
os.makedirs(f"{M}/gfx/leaders/RUS/small", exist_ok=True)
pt = council_portrait()
pt.convert("RGBA").save(f"{M}/gfx/leaders/RUS/RUS_state_council.dds")
pt.crop((14, 26, 142, 158)).resize((65, 67), Image.LANCZOS).convert("RGBA").save(f"{M}/gfx/leaders/RUS/small/RUS_state_council.dds")
w("interface/RUS_event_pictures.gfx", """spriteTypes = {
	spriteType = {
		name = "GFX_report_event_rus_state_council"
		texturefile = "gfx/event_pictures/rus_state_council.dds"
	}
}
""")
w("common/characters/RUS_state_council.txt", """characters = {
	# Коллективное руководство Республики после убийства Керенского
	RUS_state_council = {
		name = RUS_state_council
		portraits = {
			civilian = {
				large = "gfx/leaders/RUS/RUS_state_council.dds"
				small = "gfx/leaders/RUS/small/RUS_state_council.dds"
			}
		}
		country_leader = {
			ideology = liberalism
			expire = "1965.1.1.1"
			id = -1
		}
	}
}
""")
L["RUS_state_council"] = "Госсовет"

def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_cwlore_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{esc(v)}"\n' for k, v in L.items() if v is not None), bom=True)
print("cwlore: events", len(EV), "loc", len(L))
