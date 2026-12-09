"""Вторая гражданская война: восстают сразу красные и чёрные.
- Красные — «Советская Россия» (тёмно-красный), Троцкий; после войны — съезд партии и выбор из трёх клик.
- Чёрные — «Российское государство» (тёмно-коричневый), Родзаевский; после войны — фашизм или самодержавие (Николай II).
- Тот, чей путь выбран в фокусах, восстаёт сильнее; в начале войны можно остаться за Республику или возглавить его.
- Если поднят Национальный союз, у красных «Расколотое движение».
Повстанцы — динамические страны HoI4 (start_civil_war); название, цвет и флаг им задают косметические теги.
Запуск: python3 -I tools/civilwar.py democratic_russia <ванильная папка HoI4>   (после focus.py и military.py, до portraits.py)"""
import sys, os, re, json
from PIL import Image, ImageDraw
M, V = sys.argv[1], sys.argv[2]
TOOLS = os.path.dirname(os.path.abspath(__file__))
L = {}

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)
def civ(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}\n\t\t\t}}"
def mil(n): return f"random_owned_controlled_state = {{\n\t\t\t\tlimit = {{ free_building_slots = {{ building = arms_factory size > {n-1} include_locked = yes }} }}\n\t\t\t\tadd_extra_state_shared_building_slots = {n}\n\t\t\t\tadd_building_construction = {{ type = arms_factory level = {n} instant_build = yes }}\n\t\t\t}}"
def tech(cat, name, bonus=0.5, uses=1): return f"add_tech_bonus = {{ name = {name} bonus = {bonus} uses = {uses} category = {cat} }}"
def eq(t, n): return f"add_equipment_to_stockpile = {{ type = {t} amount = {n} producer = ROOT }}"
G = "GFX_goal_"
ONLY = "custom_trigger_tooltip = {\n\t\t\t\ttooltip = RUS_only_russia_tt\n\t\t\t\tNOT = { any_other_country = { rus_is_russian_gov = yes } }\n\t\t\t}"
L["RUS_only_russia_tt"] = "Гражданская война окончена: в России не осталось других правительств"

def F(fid, name, desc, icon, x, y, eff, pre=(), mx=(), avail=None, cost=5, filt="FOCUS_FILTER_POLITICAL", ai=None):
    s = f"\tfocus = {{\n\t\tid = {fid}\n\t\ticon = {G}{icon}\n\t\tx = {x}\n\t\ty = {y}\n\t\tcost = {cost}\n"
    for p in pre:
        s += "\t\tprerequisite = { " + " ".join(f"focus = {q}" for q in (p if isinstance(p, tuple) else (p,))) + " }\n"
    if mx: s += "\t\tmutually_exclusive = { " + " ".join(f"focus = {q}" for q in mx) + " }\n"
    if avail: s += f"\t\tavailable = {{\n\t\t\t{avail}\n\t\t}}\n"
    s += f"\t\tsearch_filters = {{ {filt} }}\n"
    if ai: s += f"\t\tai_will_do = {{ {ai} }}\n"
    s += f"\t\tcompletion_reward = {{\n\t\t\t{eff}\n\t\t}}\n\t}}\n"
    L[fid] = name; L[fid + "_desc"] = desc
    return s
ARMY, IND, WAR = "FOCUS_FILTER_ARMY_XP", "FOCUS_FILTER_INDUSTRY", "FOCUS_FILTER_WAR_SUPPORT"

# =====================================================================
# Идеи
# =====================================================================
IDEAS = {
 "rus_red_split": ("Разделённые левые", "rus_army_disarray",
    "Троцкисты, зиновьевцы, бухаринцы, левые эсеры и анархисты воюют под одним красным знаменем, но не доверяют друг другу. Отряды не подчиняются центру, комиссары спорят с командирами, каждая губерния воюет сама по себе. Фокус «Объединение левых» смягчит раскол, победа в войне — покончит с ним.",
    [("army_org_factor", -0.15), ("army_attack_factor", -0.10), ("army_defence_factor", -0.10), ("command_power_gain_mult", -0.25), ("max_planning_factor", -0.15),
     ("political_power_gain", -0.20), ("stability_factor", -0.10), ("conscription_factor", -0.10)]),
 "rus_rr_revolutionary_elan": ("Революционный порыв", "rus_red_guard_idea",
    "Красноармейцы идут в атаку с «Интернационалом» на устах. Дух исчезнет после победы.",
    [("army_attack_factor", 0.10), ("army_org_factor", 0.05), ("war_support_factor", 0.05), ("conscription_factor", 0.10)]),
 "rus_red_split_truce": ("Разделённые левые: перемирие фракций", "rus_army_disarray",
    "Фракции договорились не воевать друг с другом, пока идёт война, но единого командования всё ещё нет.",
    [("army_org_factor", -0.07), ("army_attack_factor", -0.05), ("command_power_gain_mult", -0.10), ("max_planning_factor", -0.05), ("political_power_gain", -0.10)]),
 "rus_rr_world_revolution": ("Перманентная революция", "rus_red_guard_idea",
    "Революция не может остановиться на границах России. Партия Троцкого готовит восстания по всему миру.",
    [("justify_war_goal_time", -0.50), ("army_attack_factor", 0.05), ("war_support_factor", 0.10), ("consumer_goods_factor", 0.05)]),
 "rus_rr_collective_leadership": ("Коллективное руководство", "rus_red_agitation",
    "Центр партии во главе с Зиновьевым правит через Политбюро, удерживая равновесие между левыми и правыми.",
    [("stability_factor", 0.10), ("political_power_gain", 0.15), ("production_speed_buildings_factor", 0.05)]),
 "rus_rr_nep": ("Новая экономическая политика", "rus_economic_miracle_idea",
    "Бухаринцы возвращают рынок: крестьянам разрешено торговать, мелкие предприятия — в частных руках.",
    [("consumer_goods_factor", -0.05), ("production_speed_buildings_factor", 0.15), ("stability_factor", 0.10), ("research_speed_factor", 0.03)]),
 "rus_rs_vozhdism": ("Вождизм", "rus_black_legion_idea",
    "Вся власть — Вождю. Партия, армия и государство слились в единый Национальный Союз.",
    [("political_power_gain", 0.20), ("war_support_factor", 0.15), ("army_org_factor", 0.05), ("stability_factor", 0.05)]),
 "rus_rs_autocracy": ("Самодержавие", "rus_denikin_regime",
    "Монархия восстановлена. Царь — помазанник Божий, опора порядка и единства Империи.",
    [("stability_factor", 0.15), ("political_power_gain", 0.10), ("conscription_factor", 0.05), ("neutrality_drift", 0.03)]),
}
ib = "ideas = {\n\tcountry = {\n"
for k, (n, pic, d, mods) in IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tallowed = {{ original_tag = SOV }}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
SEP_IDEAS = {
 "rus_sep_mobilization": ("Всеобщая мобилизация", "rus_red_guard_idea",
    "Молодое государство ставит под ружьё всех, кто может держать винтовку.",
    [("conscription_factor", 0.25), ("training_time_army_factor", -0.15), ("consumer_goods_factor", 0.05)]),
 "rus_sep_homeland_defense": ("Защита родной земли", "rus_defenders_of_the_republic",
    "Мы сражаемся за свои дома — и не отступим.",
    [("army_core_defence_factor", 0.15), ("army_defence_factor", 0.10), ("war_support_factor", 0.10)]),
 "rus_sep_war_economy": ("Экономика независимости", "rus_cw_war_economy",
    "Всё, что производит страна, идёт на фронт.",
    [("production_speed_arms_factory_factor", 0.20), ("industrial_capacity_factory", 0.10), ("consumer_goods_factor", -0.05)]),
}
for k, (n, pic, d, mods) in SEP_IDEAS.items():
    ib += f"\t\t{k} = {{\n\t\t\tpicture = {pic}\n\t\t\tremoval_cost = -1\n\t\t\tmodifier = {{\n"
    ib += "".join(f"\t\t\t\t{m} = {v}\n" for m, v in mods) + "\t\t\t}\n\t\t}\n"
    L[k] = n; L[k + "_desc"] = d
ib += "\t}\n}\n"
w("common/ideas/RUS_civil_war_ideas.txt", ib)

# =====================================================================
# Персонажи повстанцев
# =====================================================================
SPECS = {}
MIL = [[95, 100, 85], [30, 32, 25]]; COM = [[140, 40, 35], [40, 12, 10]]; NEU = [[110, 105, 95], [35, 33, 30]]
def gen(cid, seed, **kw):
    SPECS[cid] = dict(seed=seed, **kw)
    return f'"gfx/leaders/RUS/{cid}.dds"', f'"gfx/leaders/RUS/small/{cid}.dds"'
CH = []  # (id, имя, большой, малый, роли-текст)
def unit(kind, traits, s, a, d, p, l):
    return f"\t\t{kind} = {{\n\t\t\ttraits = {{ {traits} }}\n\t\t\tskill = {s}\n\t\t\tattack_skill = {a}\n\t\t\tdefense_skill = {d}\n\t\t\tplanning_skill = {p}\n\t\t\tlogistics_skill = {l}\n\t\t}}\n"
def leader(ide, traits=""):
    return f"\t\tcountry_leader = {{\n\t\t\tideology = {ide}\n\t\t\texpire = \"1965.1.1.1\"\n\t\t\tid = -1\n\t\t\ttraits = {{ {traits} }}\n\t\t}}\n"
def adv(cid, slot, trait, cost=150, ledger=None):
    s = f"\t\tadvisor = {{\n\t\t\tslot = {slot}\n\t\t\tidea_token = {cid}_{slot}\n"
    if ledger: s += f"\t\t\tledger = {ledger}\n"
    return s + f"\t\t\tcost = {cost}\n\t\t\tallowed = {{ original_tag = SOV }}\n\t\t\ttraits = {{ {trait} }}\n\t\t\tai_will_do = {{ base = 1 }}\n\t\t}}\n"
def C(cid, name, lg, sm, roles, kinds=("civilian", "army")):
    CH.append((cid, name, lg, sm, roles, kinds)); L[cid] = name

# красные
C("RUS_grigory_zinoviev", "Григорий Зиновьев", "GFX_portrait_SOV_grigory_zinovyev", None, leader("leninism"))
C("RUS_nikolai_bukharin", "Николай Бухарин", "GFX_portrait_SOV_nikolay_bukharin", "GFX_idea_SOV_nikolay_bukharin", leader("marxism") + adv("RUS_nikolai_bukharin", "political_advisor", "marxist_philosopher"))
C("RUS_karl_radek", "Карл Радек", None, "GFX_idea_SOV_karl_radek", adv("RUS_karl_radek", "political_advisor", "international_revolutionary"))
C("RUS_yevgeny_preobrazhensky", "Евгений Преображенский", None, "GFX_idea_SOV_yevgeny_preobrazhensky", adv("RUS_yevgeny_preobrazhensky", "political_advisor", "soviet_economist"))
C("RUS_alexei_rykov", "Алексей Рыков", "GFX_portrait_SOV_aleksey_rykov", "GFX_idea_SOV_aleksey_rykov", adv("RUS_alexei_rykov", "political_advisor", "silent_workhorse"))
C("RUS_mikhail_tomsky", "Михаил Томский", None, "GFX_idea_SOV_mikhail_tomsky", adv("RUS_mikhail_tomsky", "political_advisor", "left_trade_unionist"))
C("RUS_kliment_voroshilov", "Климент Ворошилов", "GFX_portrait_SOV_kliment_voroshilov", "GFX_idea_kliment_voroshilov", unit("field_marshal", "old_guard politically_connected", 2, 2, 2, 2, 2) + adv("RUS_kliment_voroshilov", "army_chief", "army_chief_drill_2", 100))
C("RUS_vasily_blyukher", "Василий Блюхер", "GFX_portrait_SOV_blyukher", "GFX_portrait_SOV_blyukher_small", unit("field_marshal", "career_officer", 4, 4, 3, 3, 3))
C("RUS_vitaly_primakov", "Виталий Примаков", "GFX_portrait_SOV_vasily_primakov", "GFX_portrait_SOV_vasily_primakov_small", unit("corps_commander", "cavalry_officer cavalry_leader", 3, 4, 2, 2, 2))
lg, sm = gen("RUS_iona_yakir", 601, bg=MIL, body="uniform", body_col=[95, 100, 78], hair="short", hair_col=[30, 25, 22], medals=True, cap="peaked")
C("RUS_iona_yakir", "Иона Якир", lg, sm, unit("corps_commander", "infantry_officer", 3, 3, 3, 3, 2) + adv("RUS_iona_yakir", "high_command", "army_infantry_2", 150, "army"))
lg, sm = gen("RUS_ieronim_uborevich", 602, bg=MIL, body="uniform", body_col=[95, 100, 78], hair="receding", hair_col=[45, 38, 32], medals=True, glasses="round")
C("RUS_ieronim_uborevich", "Иероним Уборевич", lg, sm, unit("corps_commander", "armor_officer", 3, 3, 3, 3, 3) + adv("RUS_ieronim_uborevich", "theorist", "mobile_warfare_expert", 150, "army"))
RED_CH = ["RUS_grigory_zinoviev", "RUS_nikolai_bukharin", "RUS_karl_radek", "RUS_yevgeny_preobrazhensky", "RUS_alexei_rykov", "RUS_mikhail_tomsky",
          "RUS_kliment_voroshilov", "RUS_vasily_blyukher", "RUS_vitaly_primakov", "RUS_iona_yakir", "RUS_ieronim_uborevich"]
# чёрные
lg, sm = gen("RUS_nicholas_ii", 611, bg=NEU, body="uniform", body_col=[110, 30, 35], hair="receding", hair_col=[200, 195, 190],
             facial=["full_beard", "mustache"], facial_col=[205, 200, 195], medals=True, old=True)
C("RUS_nicholas_ii", "Николай II", lg, sm, leader("despotism", "rus_supreme_ruler"))
C("RUS_alexander_kazembek", "Александр Казем-Бек", None, "GFX_idea_SOV_aleksandr_kazembek", adv("RUS_alexander_kazembek", "political_advisor", "mladorossi_theorist"))
C("RUS_anastasy_vonsyatsky", "Анастасий Вонсяцкий", None, "GFX_idea_SOV_anastasy_vonsyatsky", adv("RUS_anastasy_vonsyatsky", "political_advisor", "fascist_demagogue"))
C("RUS_nikolay_ustryalov", "Николай Устрялов", None, "GFX_idea_SOV_nikolay_ustryalov", adv("RUS_nikolay_ustryalov", "political_advisor", "political_chameleon"))
lg, sm = gen("RUS_boris_shteifon", 612, bg=MIL, body="uniform", body_col=[70, 55, 40], hair="bald", hair_col=[150, 145, 140], facial=["small_mustache"], facial_col=[120, 110, 100], medals=True, old=True)
C("RUS_boris_shteifon", "Борис Штейфон", lg, sm, unit("field_marshal", "career_officer", 3, 3, 3, 3, 3) + leader("fascism_ideology"))
lg, sm = gen("RUS_mikhail_skorodumov", 613, bg=MIL, body="uniform", body_col=[70, 55, 40], hair="crew", hair_col=[60, 50, 40], facial=["mustache"], facial_col=[60, 50, 40], medals=True, cap="peaked")
C("RUS_mikhail_skorodumov", "Михаил Скородумов", lg, sm, unit("corps_commander", "harsh_leader", 3, 4, 2, 2, 2) + adv("RUS_mikhail_skorodumov", "army_chief", "army_chief_offensive_2", 100))
C("RUS_andrey_vlasov", "Андрей Власов", "GFX_portrait_SOV_andrey_vlasov", None, unit("corps_commander", "infantry_officer", 3, 3, 3, 3, 2))
C("RUS_bronislav_kaminski", "Бронислав Каминский", "GFX_portrait_SOV_bronislav_kaminski", "GFX_portrait_SOV_bronislav_kaminski_small", unit("corps_commander", "harsh_leader", 2, 3, 2, 1, 2))
C("RUS_konstantin_voskoboinik", "Константин Воскобойник", "GFX_portrait_SOV_konstantin_voskoboinik", "GFX_portrait_SOV_konstantin_voskoboinik_small", unit("corps_commander", "trickster", 2, 2, 3, 2, 2))
FAS = [[45, 35, 28], [14, 11, 9]]
lg, sm = gen("RUS_sergey_taboritsky", 614, bg=FAS, body="blackshirt", body_col=[25, 25, 25], hair="crew", hair_col=[70, 55, 45],
             facial=["small_mustache"], facial_col=[70, 55, 45], tone=[200, 180, 150])
C("RUS_sergey_taboritsky", "Сергей Таборицкий", lg, sm, leader("fascism_ideology"), kinds=("civilian",))
BLACK_CH = ["RUS_alexander_kazembek", "RUS_anastasy_vonsyatsky", "RUS_nikolay_ustryalov", "RUS_boris_shteifon", "RUS_mikhail_skorodumov",
            "RUS_andrey_vlasov", "RUS_bronislav_kaminski", "RUS_konstantin_voskoboinik"]
out = "characters = {\n"
for cid, name, lg, sm, roles, kinds in CH:
    out += f"\t{cid} = {{\n\t\tname = {cid}\n\t\tportraits = {{\n"
    for k in kinds:
        out += f"\t\t\t{k} = {{\n" + (f"\t\t\t\tlarge = {lg}\n" if lg else "") + (f"\t\t\t\tsmall = {sm}\n" if sm else "") + "\t\t\t}\n"
    out += "\t\t}\n" + roles + "\t}\n"
out += "}\n"
w("common/characters/RUS_rebel_characters.txt", out)
json.dump(SPECS, open(f"{TOOLS}/rebel_portraits.json", "w"), ensure_ascii=False, indent=1)
# ванильные портреты Троцкого и Родзаевского
CF = f"{M}/common/characters/RUS_characters.txt"
ch = open(CF, encoding="utf-8").read()
for cid, lg_, sm_ in (("RUS_leon_trotsky", "GFX_portrait_SOV_lev_trotsky", "GFX_idea_SOV_lev_trotsky"),
                      ("RUS_konstantin_rodzaevsky", "GFX_portrait_SOV_konstantin_rodzayevsky", "GFX_idea_konstantin_rodzaevsky")):
    ch = ch.replace(f'large = "gfx/leaders/RUS/{cid}.dds"', f"large = {lg_}").replace(f'small = "gfx/leaders/RUS/small/{cid}.dds"', f"small = {sm_}")
open(CF, "w", encoding="utf-8").write(ch)

# =====================================================================
# Деревья фокусов
# =====================================================================
RED, BLK = [], []
r = RED.append
r(F("RUS_RR_second_october", "Второй Октябрь", "Революция, преданная в 1917-м, начинается снова. Вся власть Советам!", "support_communism", 10, 0, "add_political_power = 100\n\t\t\tadd_war_support = 0.10"))
# армия
r(F("RUS_RR_red_guard", "Красная гвардия", "Вооружим рабочих заводов и железных дорог.", "generic_allies_build_infantry", 6, 1, "add_manpower = 100000\n\t\t\t" + eq("infantry_equipment_1", 4000), ["RUS_RR_second_october"], filt=ARMY))
r(F("RUS_RR_commissars", "Институт комиссаров", "Рядом с каждым командиром — комиссар партии.", "generic_army_doctrines", 9, 1, "army_experience = 30\n\t\t\tadd_war_support = 0.05", ["RUS_RR_second_october"], filt=ARMY))
r(F("RUS_RR_red_cavalry", "Красная конница", "Конные армии решат исход войны на просторах России.", "generic_army_motorized", 5, 2, tech("land_doctrine", "RUS_RR_red_cavalry") + "\n\t\t\t" + eq("infantry_equipment_1", 1000), ["RUS_RR_red_guard"], filt=ARMY))
r(F("RUS_RR_workers_militia", "Рабочая милиция", "Каждый завод выставляет свой отряд.", "generic_allies_build_infantry", 7, 2, "add_manpower = 60000\n\t\t\tadd_ideas = rus_red_guard_idea", ["RUS_RR_red_guard"], filt=ARMY))
r(F("RUS_RR_red_army", "Рабоче-крестьянская Красная армия", "Из отрядов — регулярная армия с дисциплиной и штабами.", "generic_army_doctrines", 9, 2, "army_experience = 50\n\t\t\t" + tech("land_doctrine", "RUS_RR_red_army", 0.5, 1), ["RUS_RR_commissars"], filt=ARMY))
r(F("RUS_RR_armored_trains", "Бронепоезда революции", "Железные дороги — наши фронты.", "generic_army_tanks", 6, 3, eq("artillery_equipment_1", 400) + "\n\t\t\t" + tech("armor", "RUS_RR_armored_trains", 0.5, 1), ["RUS_RR_red_cavalry", "RUS_RR_workers_militia"], filt=ARMY))
r(F("RUS_RR_frunze_doctrine", "Единая военная доктрина", "Наступление — душа революционной войны.", "generic_army_doctrines", 9, 3, "army_experience = 40\n\t\t\t" + tech("land_doctrine", "RUS_RR_frunze_doctrine", 0.5, 1), ["RUS_RR_red_army"], filt=ARMY))
r(F("RUS_RR_march_on_moscow", "На Москву!", "Освободим столицу от буржуазного правительства.", "generic_occupy_states_ongoing_war", 8, 4, "add_war_support = 0.15\n\t\t\tarmy_experience = 25", ["RUS_RR_armored_trains", "RUS_RR_frunze_doctrine"], filt=WAR))
# промышленность и единство
r(F("RUS_RR_war_communism", "Военный коммунизм", "Всё для фронта, всё для победы.", "generic_construct_mil_factory", 13, 1, mil(2), ["RUS_RR_second_october"], filt=IND))
r(F("RUS_RR_unite_left", "Объединение левых", "Троцкисты, зиновьевцы и бухаринцы забывают споры перед лицом общего врага: «Разделённые левые» сменяются перемирием фракций.", "generic_national_unity", 16, 1,
    "add_stability = 0.05\n\t\t\tadd_political_power = 50\n\t\t\tif = {\n\t\t\t\tlimit = { has_idea = rus_red_split }\n\t\t\t\tswap_ideas = { remove_idea = rus_red_split add_idea = rus_red_split_truce }\n\t\t\t}", ["RUS_RR_second_october"], cost=7))
r(F("RUS_RR_nationalization", "Национализация заводов", "Фабрики — рабочим!", "generic_production", 12, 2, civ(1) + "\n\t\t\t" + mil(1), ["RUS_RR_war_communism"], filt=IND))
r(F("RUS_RR_prodrazverstka", "Продразвёрстка", "Хлеб для армии и городов — любой ценой.", "generic_trade", 14, 2, "add_manpower = 30000\n\t\t\tadd_stability = -0.05\n\t\t\tadd_political_power = 75", ["RUS_RR_war_communism"]))
r(F("RUS_RR_international_brigades", "Интернациональные бригады", "Пролетарии всех стран идут нам на помощь.", "generic_alliance", 16, 2, "add_manpower = 50000\n\t\t\tarmy_experience = 25", ["RUS_RR_unite_left"], filt=ARMY))
r(F("RUS_RR_red_arsenals", "Красные арсеналы", "Тула и Сормово работают круглые сутки.", "generic_construct_mil_factory", 13, 3, mil(2) + "\n\t\t\t" + eq("infantry_equipment_1", 3000), ["RUS_RR_nationalization", "RUS_RR_prodrazverstka"], filt=IND))
# усиление красных: у них меньше всех дивизий и заводов (см. README, «Шансы сторон»)
r(F("RUS_RR_red_mobilization", "Красная мобилизация", "Партийные комитеты Урала и Сибири ставят под ружьё рабочих и шахтёров: в каждом крупном городе формируется стрелковая дивизия.", "generic_allies_build_infantry", 19, 1,
    "if = {\n\t\t\t\tlimit = { NOT = { has_country_flag = rus_tpl_red_rifles } }\n\t\t\t\tset_country_flag = rus_tpl_red_rifles\n\t\t\t\tdivision_template = {\n\t\t\t\t\tname = \"Krasnaya strelkovaya diviziya\"\n\t\t\t\t\tregiments = {\n\t\t\t\t\t\tinfantry = { x = 0 y = 0 }\n\t\t\t\t\t\tinfantry = { x = 0 y = 1 }\n\t\t\t\t\t\tinfantry = { x = 0 y = 2 }\n\t\t\t\t\t\tinfantry = { x = 1 y = 0 }\n\t\t\t\t\t\tinfantry = { x = 1 y = 1 }\n\t\t\t\t\t\tinfantry = { x = 1 y = 2 }\n\t\t\t\t\t}\n\t\t\t\t\tsupport = { artillery = { x = 0 y = 0 } }\n\t\t\t\t}\n\t\t\t}\n\t\t\tevery_owned_state = {\n\t\t\t\tlimit = { is_controlled_by = ROOT state_population > 900000 }\n\t\t\t\tcreate_unit = { division = \"division_template = \\\"Krasnaya strelkovaya diviziya\\\" start_experience_factor = 0.1 start_equipment_factor = 1.0\" owner = PREV count = 1 }\n\t\t\t}\n\t\t\tadd_manpower = 100000", ["RUS_RR_second_october"], filt=ARMY, cost=5))
r(F("RUS_RR_ural_front", "Уральские заводы — фронту", "Златоуст, Ижевск и Пермь работают в три смены: винтовки, пулемёты и бронепоезда.", "generic_construct_mil_factory", 18, 2,
    mil(3) + "\n\t\t\t" + eq("infantry_equipment_1", 6000) + "\n\t\t\t" + eq("artillery_equipment_1", 300), ["RUS_RR_red_mobilization"], filt=IND, cost=5))
r(F("RUS_RR_siberian_partisans", "Сибирские партизаны", "В тайге и на Алтае партизанские отряды бьют белых с тыла.", "generic_special_forces", 20, 2,
    "rus_militia_template = yes\n\t\t\tcapital_scope = { create_unit = { division = \"division_template = \\\"Opolchenie\\\" start_experience_factor = 0.1 start_equipment_factor = 0.8\" owner = PREV count = 6 } }\n\t\t\tadd_manpower = 40000", ["RUS_RR_red_mobilization"], filt=ARMY, cost=5))
r(F("RUS_RR_military_specialists", "Военспецы", "Бывшие царские офицеры под присмотром комиссаров: дисциплина и штабная работа вместо митингов.", "generic_army_doctrines", 18, 3,
    "army_experience = 50\n\t\t\t" + tech("land_doctrine", "RUS_RR_military_specialists", 0.5, 1) + "\n\t\t\tif = {\n\t\t\t\tlimit = { has_idea = rus_red_split }\n\t\t\t\tswap_ideas = { remove_idea = rus_red_split add_idea = rus_red_split_truce }\n\t\t\t}", ["RUS_RR_ural_front"], filt=ARMY, cost=5))
r(F("RUS_RR_labour_armies", "Трудовые армии", "Демобилизованные полки строят дороги и восстанавливают заводы.", "generic_construct_civ_factory", 20, 3,
    civ(2) + "\n\t\t\tadd_stability = 0.03", ["RUS_RR_siberian_partisans"], filt=IND, cost=5))
r(F("RUS_RR_revolutionary_elan", "Революционный порыв", "«Нет таких крепостей, которые не могли бы взять большевики!»", "generic_army_tanks", 19, 4,
    "add_ideas = rus_rr_revolutionary_elan\n\t\t\tadd_war_support = 0.10", ["RUS_RR_military_specialists", "RUS_RR_labour_armies"], filt=ARMY, cost=5))
# после войны
r(F("RUS_RR_soviet_russia", "Советская Россия", "Победа! Вся Россия — Советская Республика.", "support_communism", 10, 6,
    "add_stability = 0.15\n\t\t\tadd_political_power = 150\n\t\t\tremove_ideas = rus_red_guard_idea\n\t\t\tremove_ideas = rus_red_split\n\t\t\tremove_ideas = rus_red_split_truce\n\t\t\tremove_ideas = rus_rr_revolutionary_elan\n\t\t\tremove_ideas = rus_second_civil_war_idea", avail=ONLY))
r(F("RUS_RR_party_congress", "Съезд партии", "Делегаты съезжаются в Москву. Кто поведёт революцию дальше: Троцкий, Зиновьев или Бухарин?", "generic_political_pressure", 10, 7,
    "add_political_power = 100", ["RUS_RR_soviet_russia"]))
CL = ["RUS_RR_permanent_revolution", "RUS_RR_party_center", "RUS_RR_party_right"]
r(F(CL[0], "Перманентная революция", "Левые побеждают на съезде. Троцкий: революция не может победить в одной стране.", "support_communism", 6, 8,
    "rus_red_clique_left = yes", ["RUS_RR_party_congress"], [c for c in CL if c != CL[0]], ai="factor = 2"))
r(F(CL[1], "Центр партии", "Зиновьев и Каменев удерживают партию от раскола: коллективное руководство и осторожность.", "generic_political_pressure", 10, 8,
    "rus_red_clique_center = yes", ["RUS_RR_party_congress"], [c for c in CL if c != CL[1]], ai="factor = 1"))
r(F(CL[2], "Правые социалисты", "Бухарин и Рыков: союз с крестьянством, рынок и мирное строительство социализма.", "generic_trade", 14, 8,
    "rus_red_clique_right = yes", ["RUS_RR_party_congress"], [c for c in CL if c != CL[2]], ai="factor = 1"))
r(F("RUS_RR_world_revolution", "Мировая революция", "Агенты Коминтерна разъезжаются по Европе и Азии.", "generic_propaganda", 5, 9,
    "every_neighbor_country = {\n\t\t\t\tlimit = { NOT = { has_government = communism } }\n\t\t\t\tadd_popularity = { ideology = communism popularity = 0.10 }\n\t\t\t}\n\t\t\tadd_political_power = 50", [CL[0]]))
r(F("RUS_RR_comintern", "Красный Интернационал", "Союз всех рабочих государств мира.", "generic_alliance", 7, 9,
    "create_faction_from_template = faction_template_rus_comintern\n\t\t\tevery_country = {\n\t\t\t\tlimit = { has_government = communism is_in_faction = no NOT = { tag = ROOT } }\n\t\t\t\tROOT = { add_to_faction = PREV }\n\t\t\t}", [CL[0]]))
r(F("RUS_RR_export_revolution", "Экспорт революции", "Штыками принесём свободу угнетённым соседям.", "generic_occupy_states_ongoing_war", 6, 10,
    "every_neighbor_country = {\n\t\t\t\tlimit = { NOT = { has_government = communism } NOT = { is_in_faction_with = ROOT } }\n\t\t\t\tROOT = { create_wargoal = { type = puppet_wargoal_focus target = PREV } }\n\t\t\t}", ["RUS_RR_world_revolution", "RUS_RR_comintern"], filt=WAR))
r(F("RUS_RR_five_year_plan", "Первая пятилетка", "Плановое хозяйство под руководством центра.", "generic_production", 10, 9, civ(2) + "\n\t\t\t" + mil(2), [CL[1]], filt=IND))
r(F("RUS_RR_politburo", "Политбюро", "Решения принимаются коллегиально — без вождей и без чисток.", "generic_political_pressure", 10, 10, "add_stability = 0.10\n\t\t\tadd_political_power = 100", ["RUS_RR_five_year_plan"]))
r(F("RUS_RR_nep_returns", "Возвращение НЭПа", "Рынок и кооперация вместо реквизиций.", "generic_trade", 13, 9, civ(2) + "\n\t\t\tadd_stability = 0.05", [CL[2]], filt=IND))
r(F("RUS_RR_peaceful_coexistence", "Мирное сосуществование", "Торговля и признание вместо экспорта революции.", "generic_scientific_exchange", 15, 9,
    "every_neighbor_country = {\n\t\t\t\tadd_opinion_modifier = { target = ROOT modifier = rus_ideological_friend }\n\t\t\t}\n\t\t\tadd_stability = 0.05", [CL[2]]))
r(F("RUS_RR_enrich_yourselves", "«Обогащайтесь!»", "Бухарин призывает крестьян богатеть — деревня кормит страну.", "generic_production", 13, 10, civ(2) + "\n\t\t\tadd_manpower = 50000", ["RUS_RR_nep_returns"], filt=IND))

b = BLK.append
b(F("RUS_RS_national_revolution", "Национальная революция", "Национальный Союз поднимает Россию против слабой Республики.", "support_fascism", 10, 0, "add_political_power = 100\n\t\t\tadd_war_support = 0.10"))
b(F("RUS_RS_black_legion", "Чёрный легион", "Ударные отряды движения.", "generic_allies_build_infantry", 6, 1, "add_manpower = 80000\n\t\t\t" + eq("infantry_equipment_1", 4000), ["RUS_RS_national_revolution"], filt=ARMY))
b(F("RUS_RS_officers_support", "Опора на офицерство", "Недовольные офицеры переходят к нам.", "generic_army_doctrines", 9, 1, "army_experience = 40\n\t\t\tadd_stability = 0.05", ["RUS_RS_national_revolution"], filt=ARMY))
b(F("RUS_RS_cossack_hosts", "Казачьи сотни", "Станицы встают под знамя Национального Союза.", "generic_army_motorized", 5, 2, "add_manpower = 30000\n\t\t\t" + tech("land_doctrine", "RUS_RS_cossack_hosts"), ["RUS_RS_black_legion"], filt=ARMY))
b(F("RUS_RS_shock_battalions", "Ударные батальоны", "Добровольцы-штурмовики идут в первых цепях.", "generic_special_forces", 7, 2, "army_experience = 25\n\t\t\tadd_ideas = rus_black_legion_idea", ["RUS_RS_black_legion"], filt=ARMY))
b(F("RUS_RS_national_army", "Национальная армия", "Единое командование и дисциплина.", "generic_army_doctrines", 9, 2, "army_experience = 50\n\t\t\t" + tech("land_doctrine", "RUS_RS_national_army", 0.5, 1), ["RUS_RS_officers_support"], filt=ARMY))
b(F("RUS_RS_armored_columns", "Бронеколонны", "Броневики и танки прорвут фронт.", "generic_army_tanks", 6, 3, tech("armor", "RUS_RS_armored_columns", 0.5, 1) + "\n\t\t\t" + eq("artillery_equipment_1", 300), ["RUS_RS_cossack_hosts", "RUS_RS_shock_battalions"], filt=ARMY))
b(F("RUS_RS_staff_of_victory", "Штаб победы", "Генералы-эмигранты возвращаются в строй.", "generic_army_doctrines", 9, 3, "army_experience = 40\n\t\t\t" + tech("land_doctrine", "RUS_RS_staff_of_victory", 0.5, 1), ["RUS_RS_national_army"], filt=ARMY))
b(F("RUS_RS_march_on_moscow", "Поход на Москву", "Москва ждёт своих освободителей.", "generic_occupy_states_ongoing_war", 8, 4, "add_war_support = 0.15\n\t\t\tarmy_experience = 25", ["RUS_RS_armored_columns", "RUS_RS_staff_of_victory"], filt=WAR))
b(F("RUS_RS_war_economy", "Военная экономика", "Промышленность служит фронту.", "generic_construct_mil_factory", 13, 1, mil(2), ["RUS_RS_national_revolution"], filt=IND))
b(F("RUS_RS_foreign_friends", "Друзья за границей", "Берлин, Рим и Токио помогают оружием.", "generic_dangerous_deal", 16, 1, eq("artillery_equipment_1", 300) + "\n\t\t\t" + eq("support_equipment_1", 300), ["RUS_RS_national_revolution"]))
b(F("RUS_RS_seize_factories", "Взять заводы под контроль", "Хозяева заводов — государство и нация.", "generic_production", 12, 2, civ(1) + "\n\t\t\t" + mil(1), ["RUS_RS_war_economy"], filt=IND))
b(F("RUS_RS_ural_arsenals", "Уральские арсеналы", "Златоуст и Ижевск куют оружие нации.", "generic_construct_mil_factory", 14, 2, mil(2), ["RUS_RS_war_economy"], filt=IND))
b(F("RUS_RS_foreign_volunteers", "Иностранные добровольцы", "Белая эмиграция и единомышленники со всей Европы.", "generic_alliance", 16, 2, "add_manpower = 40000\n\t\t\tarmy_experience = 20", ["RUS_RS_foreign_friends"], filt=ARMY))
b(F("RUS_RS_total_mobilization", "Тотальная мобилизация", "Каждый русский — солдат.", "generic_production2", 13, 3, mil(1) + "\n\t\t\t" + eq("infantry_equipment_1", 3000) + "\n\t\t\tadd_manpower = 50000", ["RUS_RS_seize_factories", "RUS_RS_ural_arsenals"], filt=IND))
# после войны
b(F("RUS_RS_one_russia", "Единая Россия", "Смута окончена. Россия снова едина и свободна от красных и либералов.", "generic_national_unity", 10, 6,
    "add_stability = 0.15\n\t\t\tadd_political_power = 150\n\t\t\tremove_ideas = rus_black_legion_idea\n\t\t\tremove_ideas = rus_second_civil_war_idea\n\t\t\tcountry_event = { id = rus_civilwar.30 days = 3 }", avail=ONLY))
PATH = ["RUS_RS_fascist_state", "RUS_RS_restore_monarchy"]
VOZHD_DEAD = "custom_trigger_tooltip = {\n\t\t\t\ttooltip = RUS_vozhd_dead_tt\n\t\t\t\thas_country_flag = rus_vozhd_dead\n\t\t\t}"
L["RUS_vozhd_dead_tt"] = "Вождь Родзаевский умер, и вопрос о власти открыт"
b(F(PATH[0], "Национальное государство", "Наследником Вождя становится Сергей Таборицкий — старый соратник Родзаевского. Российское государство остаётся фашистским.", "support_fascism", 7, 7,
    "rus_black_fascist_path = yes", ["RUS_RS_one_russia"], [PATH[1]], avail=VOZHD_DEAD + "\n\t\t\tNOT = { has_country_flag = rus_wrangel_regent }", ai="factor = 2"))
b(F(PATH[1], "Земский собор", "Как в 1613 году, в Москве созван Земский собор. В этом мире Романовы пережили революцию — и собор призывает Николая II вернуться на престол.", "generic_political_pressure", 13, 7,
    "rus_black_monarchy_path = yes", ["RUS_RS_one_russia"], [PATH[0]], avail=VOZHD_DEAD, ai="factor = 1"))
b(F("RUS_RS_reclaim_borderlands", "Собрать земли", "Украина, Кавказ и Туркестан — неотделимые части России.", "generic_occupy_states_ongoing_war", 10, 8,
    "every_country = {\n\t\t\t\tlimit = { OR = { tag = UKR tag = BLR tag = GEO tag = ARM tag = AZR tag = KAZ tag = UZB tag = BUK } exists = yes NOT = { is_in_faction_with = ROOT } }\n\t\t\t\tROOT = { create_wargoal = { type = annex_everything target = PREV } }\n\t\t\t}", ["RUS_RS_one_russia"], filt=WAR))
b(F("RUS_RS_vozhd", "Культ Вождя", "Портреты Таборицкого — в каждом доме.", "support_fascism", 6, 8, "add_political_power = 100\n\t\t\tadd_war_support = 0.05", [PATH[0]]))
b(F("RUS_RS_berlin_axis", "Ось Москва — Берлин", "Национальная Россия и национал-социалистическая Германия — союзники против большевизма и плутократий.", "generic_major_alliance", 6, 9,
    "rus_black_join_germany = yes", ["RUS_RS_vozhd"], avail="country_exists = GER\n\t\t\tGER = { has_government = fascism }"))
b(F("RUS_RS_new_order", "Новый порядок", "Национальная Россия займёт достойное место в новом мире.", "generic_army_doctrines", 6, 10, "army_experience = 50\n\t\t\tadd_war_support = 0.10", ["RUS_RS_berlin_axis"], filt=ARMY))
b(F("RUS_RS_tokyo_pact", "Пакт с Токио", "Мир на Дальнем Востоке: Япония — не враг, а партнёр против коммунизма.", "generic_dangerous_deal", 9, 9,
    "rus_black_japan_pact = yes", ["RUS_RS_reclaim_borderlands"], avail="country_exists = JAP"))
b(F("RUS_RS_great_russia", "Великая Россия", "От Балтики до Тихого океана.", "generic_more_territorial_claims", 11, 9, "add_stability = 0.05\n\t\t\tadd_war_support = 0.10\n\t\t\t" + mil(2), ["RUS_RS_reclaim_borderlands"], filt=IND))
b(F("RUS_RS_return_of_the_tsar", "Возвращение царя", "Николай II вступает в Москву под звон колоколов.", "generic_political_pressure", 14, 8, "add_stability = 0.10\n\t\t\tadd_political_power = 100", [PATH[1]]))
b(F("RUS_RS_coronation", "Коронация в Успенском соборе", "Венчание на царство вновь объединяет Церковь, армию и народ.", "generic_national_unity", 14, 9, "add_stability = 0.10\n\t\t\tadd_war_support = 0.05\n\t\t\tadd_political_power = 150", ["RUS_RS_return_of_the_tsar"]))
b(F("RUS_RS_royal_cousins", "Царственные кузены", "Николай II — двоюродный брат британского короля Георга. Лондон готов говорить с Империей.", "generic_scientific_exchange", 16, 10,
    "if = {\n\t\t\t\tlimit = { country_exists = ENG }\n\t\t\t\tadd_opinion_modifier = { target = ENG modifier = rus_ideological_friend }\n\t\t\t\tENG = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }\n\t\t\t}\n\t\t\tadd_political_power = 50", ["RUS_RS_coronation"]))

# путь монархии: самодержавие или «фасадная демократия» с Правительствующим Сенатом
MON = ["RUS_RS_autocracy_forever", "RUS_RS_facade_democracy"]
b(F(MON[0], "Незыблемость самодержавия", "Никаких дум и советов: государь правит сам, как правили его предки. Министры отвечают только перед престолом.", "generic_political_pressure", 12, 10,
    "set_country_flag = rus_tsar_autocracy\n\t\t\tadd_political_power = 100\n\t\t\tadd_stability = 0.05", ["RUS_RS_coronation"], [MON[1]], ai="factor = 1"))
b(F("RUS_RS_okhrana", "Охранное отделение", "Жандармы и охранка возвращаются: всякая крамола будет выкорчевана.", "generic_police_action", 12, 11,
    "add_ideas = rus_rs_okhrana_idea", [MON[0]]))
b(F(MON[1], "Фасадная демократия", "Дума и Государственный совет распущены навсегда. Вместо них — Правительствующий Сенат: выборы проводятся, но списки утверждает Его Величество.", "generic_democracy_drift", 14, 10,
    "rus_cw2_facade_democracy = yes", ["RUS_RS_coronation"], [MON[0]], ai="factor = 2"))
b(F("RUS_RS_governing_senate", "Правительствующий Сенат", "Первые «выборы» в Сенат: губернаторы знают, кого выбрать. Победителя решает государь.", "generic_political_pressure", 14, 11,
    "add_political_power = 50\n\t\t\tcountry_event = { id = rus_cw2.70 days = 1 }", [MON[1]]))

# послевоенное строительство — экономика, армия, авиация (красные и Российское государство)
def postwar(add, P, root, x0, names):
    cols = []
    for k, (col, items) in enumerate(names):
        x = x0 + 3 * k; prev = root
        for j, (suf, n, d, icon, eff, filt) in enumerate(items):
            fid = f"{P}_pw_{suf}"
            add(F(fid, n, d, icon, x, 7 + j, eff, [prev], filt=filt, cost=7))
            prev = fid
RR_PW = [
 ("eco", [("restoration", "Восстановление народного хозяйства", "Разрушенные войной заводы и мосты восстанавливают субботники и трудармии.", "generic_construct_civ_factory",
           civ(2) + "\n\t\t\tadd_stability = 0.05", IND),
          ("goelro", "План ГОЭЛРО", "Электрификация всей страны: районные электростанции и новые линии от Волги до Урала.", "generic_construct_infrastructure",
           "every_owned_state = {\n\t\t\t\tlimit = { is_core_of = ROOT state_population > 1500000 }\n\t\t\t\tadd_building_construction = { type = infrastructure level = 1 instant_build = yes }\n\t\t\t}\n\t\t\t" + tech("industry", "RUS_RR_pw_goelro"), IND),
          ("ural", "Урало-Кузнецкий комбинат", "Магнитка, Кузбасс и Свердловск — новая кузница социализма в глубине страны.", "generic_construct_mil_factory", mil(3), IND),
          ("siberia", "Освоение Сибири", "Комсомольцы едут строить заводы и города от Тюмени до Красноярска.", "generic_production", civ(2) + "\n\t\t\tadd_manpower = 30000", IND)]),
 ("army", [("rkka", "Реорганизация РККА", "Отряды гражданской войны сводятся в регулярную армию с единым уставом.", "generic_army_doctrines",
            "army_experience = 50\n\t\t\tremove_ideas = rus_red_guard_idea", ARMY),
           ("cadres", "Кадровая армия", "Красные командиры учатся в академиях, а не только в боях.", "generic_army_doctrines",
            tech("land_doctrine", "RUS_RR_pw_cadres", 0.5, 2) + "\n\t\t\tarmy_experience = 25", ARMY),
           ("mechanization", "Мотомеханизация", "Конница уступает место танкам и грузовикам.", "generic_army_motorized",
            tech("armor", "RUS_RR_pw_mechanization", 0.5, 2) + "\n\t\t\t" + tech("motorized_equipment", "RUS_RR_pw_mechanization", 0.5, 1), ARMY),
           ("deep_battle", "Глубокая операция", "Тухачевский и Триандафиллов: удар на всю глубину обороны противника.", "generic_army_tanks",
            tech("land_doctrine", "RUS_RR_pw_deep_battle", 0.75, 1) + "\n\t\t\tarmy_experience = 50", ARMY)]),
 ("air", [("air_fleet", "Красный воздушный флот", "Авиаотряды гражданской войны становятся военно-воздушными силами.", "generic_air_doctrines",
           "air_experience = 50\n\t\t\tcapital_scope = { add_building_construction = { type = air_base level = 2 instant_build = yes } }", "FOCUS_FILTER_AIR_XP"),
          ("tsagi", "ЦАГИ", "Центральный аэрогидродинамический институт: Туполев, Поликарпов и молодые конструкторы.", "generic_air_fighter",
           tech("light_fighter", "RUS_RR_pw_tsagi", 0.5, 2), "FOCUS_FILTER_RESEARCH"),
          ("bombers", "Тяжёлые бомбардировщики", "Гигантские машины Туполева будут нести бомбы до любой столицы.", "generic_air_bomber",
           tech("cat_strategic_bomber", "RUS_RR_pw_bombers", 0.5, 1) + "\n\t\t\t" + tech("air_equipment", "RUS_RR_pw_bombers", 0.25, 1), "FOCUS_FILTER_RESEARCH"),
          ("osoaviakhim", "Осоавиахим", "Аэроклубы в каждом городе: молодёжь учится летать и прыгать с парашютом.", "generic_air_doctrines",
           "air_experience = 75\n\t\t\tadd_manpower = 10000", "FOCUS_FILTER_AIR_XP")]),
]
RS_PW = [
 ("eco", [("reconstruction", "Восстановление державы", "Казённые подряды и частный капитал поднимают разрушенное хозяйство.", "generic_construct_civ_factory",
           civ(2) + "\n\t\t\tadd_stability = 0.05", IND),
          ("railways", "Великий Сибирский путь", "Второй путь Транссиба и новые рокады связывают страну.", "generic_construct_infrastructure",
           "every_owned_state = {\n\t\t\t\tlimit = { is_core_of = ROOT state_population > 1500000 }\n\t\t\t\tadd_building_construction = { type = infrastructure level = 1 instant_build = yes }\n\t\t\t}\n\t\t\t" + tech("industry", "RUS_RS_pw_railways"), IND),
          ("donbass", "Донбасс и Урал", "Уголь Донбасса и руда Урала — основа национальной промышленности.", "generic_construct_mil_factory", mil(3), IND),
          ("corporations", "Корпоративное хозяйство", "Промышленники и рабочие — в единых корпорациях под надзором государства.", "generic_production", civ(2) + "\n\t\t\tadd_political_power = 50", IND)]),
 ("army", [("national_army", "Русская армия", "Добровольческие части, казаки и легионы сводятся в единую армию.", "generic_army_doctrines",
            "army_experience = 50\n\t\t\tremove_ideas = rus_black_legion_idea", ARMY),
           ("cossack_reform", "Казачья реформа", "Войсковые круги снова выставляют полки по старому положению.", "generic_army_motorized",
            "add_manpower = 40000\n\t\t\t" + tech("land_doctrine", "RUS_RS_pw_cossack_reform", 0.5, 1), ARMY),
           ("armor", "Бронетанковые войска", "Танки — главная ударная сила новой армии.", "generic_army_tanks",
            tech("armor", "RUS_RS_pw_armor", 0.5, 2) + "\n\t\t\t" + tech("motorized_equipment", "RUS_RS_pw_armor", 0.5, 1), ARMY),
           ("staff_academy", "Николаевская академия", "Академия Генерального штаба снова открывает двери.", "generic_army_doctrines",
            tech("land_doctrine", "RUS_RS_pw_staff_academy", 0.75, 1) + "\n\t\t\tarmy_experience = 50", ARMY)]),
 ("air", [("air_force", "Императорский воздушный флот", "Авиаотряды белых армий становятся военно-воздушными силами.", "generic_air_doctrines",
           "air_experience = 50\n\t\t\tcapital_scope = { add_building_construction = { type = air_base level = 2 instant_build = yes } }", "FOCUS_FILTER_AIR_XP"),
          ("sikorsky", "Возвращение Сикорского", "Игорь Сикорский и инженеры-эмигранты возвращаются в Россию.", "generic_air_fighter",
           tech("light_fighter", "RUS_RS_pw_sikorsky", 0.5, 2), "FOCUS_FILTER_RESEARCH"),
          ("ilya_muromets", "Новые «Ильи Муромцы»", "Наследники первого в мире бомбардировщика.", "generic_air_bomber",
           tech("cat_strategic_bomber", "RUS_RS_pw_ilya_muromets", 0.5, 1) + "\n\t\t\t" + tech("air_equipment", "RUS_RS_pw_ilya_muromets", 0.25, 1), "FOCUS_FILTER_RESEARCH"),
          ("aero_clubs", "Аэроклубы", "Молодёжь Национального Союза учится летать.", "generic_air_doctrines",
           "air_experience = 75\n\t\t\tadd_manpower = 10000", "FOCUS_FILTER_AIR_XP")]),
]
postwar(r, "RUS_RR", "RUS_RR_soviet_russia", 18, RR_PW)
postwar(b, "RUS_RS", "RUS_RS_one_russia", 19, RS_PW)

SEPT = []
t_ = SEPT.append
t_(F("RUS_SEP_independence", "Провозглашение независимости", "Империя пала во второй раз. Наш народ наконец свободен — но свободу ещё придётся отстоять с оружием в руках.", "generic_national_unity", 5, 0,
    "add_political_power = 100\n\t\t\tadd_war_support = 0.10\n\t\t\tadd_stability = 0.05"))
# армия
t_(F("RUS_SEP_national_guard", "Национальная гвардия", "Добровольцы со всей страны записываются в гвардию.", "generic_allies_build_infantry", 1, 1,
    "add_manpower = 40000\n\t\t\t" + eq("infantry_equipment_1", 2000), ["RUS_SEP_independence"], filt=ARMY))
t_(F("RUS_SEP_mobilization", "Всеобщая мобилизация", "Под ружьё — все, кто может держать винтовку.", "generic_axis_build_infantry", 0, 2,
    "add_ideas = rus_sep_mobilization\n\t\t\tadd_manpower = 30000", ["RUS_SEP_national_guard"], filt=ARMY))
t_(F("RUS_SEP_officer_corps", "Свой офицерский корпус", "Бывшие офицеры русской армии присягают новому государству.", "generic_army_doctrines", 2, 2,
    "army_experience = 30\n\t\t\t" + tech("land_doctrine", "RUS_SEP_officer_corps", 0.5, 1), ["RUS_SEP_national_guard"], filt=ARMY))
t_(F("RUS_SEP_militia", "Народное ополчение", "Каждое село выставляет свой отряд.", "generic_allies_build_infantry", 0, 3,
    """rus_sep_militia_template = yes
			capital_scope = {
				create_unit = {
					division = "division_template = \\"Natsionalnoe Opolchenie\\" start_experience_factor = 0.05 start_equipment_factor = 0.8"
					owner = PREV
					count = 3
				}
			}""", ["RUS_SEP_mobilization"], filt=ARMY))
t_(F("RUS_SEP_artillery", "Трофейная артиллерия", "Склады бывшей русской армии теперь наши.", "generic_army_artillery", 2, 3,
    eq("artillery_equipment_1", 200) + "\n\t\t\t" + eq("support_equipment_1", 150), ["RUS_SEP_officer_corps"], filt=ARMY))
t_(F("RUS_SEP_homeland_defense", "Защита родной земли", "Ни шагу назад — за нами наши дома.", "generic_defence", 1, 4,
    "add_ideas = rus_sep_homeland_defense", ["RUS_SEP_militia", "RUS_SEP_artillery"], filt=ARMY))
# промышленность
t_(F("RUS_SEP_war_economy", "Экономика независимости", "Всё, что производит страна, — для фронта.", "generic_production", 5, 1,
    "add_ideas = rus_sep_war_economy", ["RUS_SEP_independence"], filt=IND))
t_(F("RUS_SEP_requisitions", "Реквизиции", "Склады, вагоны и мастерские переходят в руки государства.", "generic_trade", 4, 2,
    eq("infantry_equipment_1", 1500) + "\n\t\t\tadd_political_power = 50\n\t\t\tadd_stability = -0.05", ["RUS_SEP_war_economy"], filt=IND))
t_(F("RUS_SEP_arms_workshops", "Оружейные мастерские", "Бывшие казённые заводы снова выпускают винтовки.", "generic_construct_mil_factory", 6, 2,
    mil(1), ["RUS_SEP_war_economy"], filt=IND))
t_(F("RUS_SEP_railways", "Железные дороги — фронту", "Эшелоны с войсками и снарядами идут без остановок.", "generic_construct_infrastructure", 4, 3,
    "random_owned_controlled_state = {\n\t\t\t\tlimit = { is_core_of = ROOT }\n\t\t\t\tadd_building_construction = { type = infrastructure level = 1 instant_build = yes }\n\t\t\t}\n\t\t\tadd_political_power = 25",
    ["RUS_SEP_requisitions"], filt=IND))
t_(F("RUS_SEP_arsenal", "Арсенал нации", "Своё оружие — залог своей свободы.", "generic_construct_mil_factory", 6, 3,
    mil(1) + "\n\t\t\t" + eq("infantry_equipment_1", 1000), ["RUS_SEP_arms_workshops"], filt=IND))
# дипломатия
t_(F("RUS_SEP_foreign_aid", "Помощь из-за рубежа", "Соседи, не желающие возрождения России, присылают оружие.", "generic_dangerous_deal", 9, 1,
    eq("infantry_equipment_1", 1500) + "\n\t\t\t" + eq("support_equipment_1", 100), ["RUS_SEP_independence"]))
t_(F("RUS_SEP_recognition", "Международное признание", "Иностранные консулы признают наше правительство.", "generic_scientific_exchange", 9, 2,
    "add_political_power = 75\n\t\t\tadd_stability = 0.05", ["RUS_SEP_foreign_aid"]))
t_(F("RUS_SEP_volunteers", "Иностранные добровольцы", "Эмигранты и добровольцы возвращаются защищать родину.", "generic_alliance", 9, 3,
    "add_manpower = 25000\n\t\t\tarmy_experience = 15", ["RUS_SEP_recognition"], filt=ARMY))
# итог
t_(F("RUS_SEP_freedom_defended", "Свобода отстояна", "Война окончена — наша страна выстояла.", "generic_national_unity", 5, 5,
    "remove_ideas = rus_sep_mobilization\n\t\t\tremove_ideas = rus_sep_war_economy\n\t\t\tadd_stability = 0.15\n\t\t\tadd_political_power = 100",
    ["RUS_SEP_homeland_defense", "RUS_SEP_railways"], avail="has_war = no", cost=10))

def tree(tid, focs, cy):
    return (f"focus_tree = {{\n\tid = {tid}\n\n\tcountry = {{\n\t\tfactor = 0\n\t}}\n\n\tdefault = no\n"
            f"\t# окно непрерывных фокусов — ниже дерева, чтобы не закрывать фокусы\n\tcontinuous_focus_position = {{ x = 50 y = {cy} }}\n\n" + "".join(focs) + "}\n")
w("common/national_focus/rus_communist.txt", tree("rus_communist_focus", RED, 1800))
w("common/national_focus/rus_fascist.txt", tree("rus_fascist_focus", BLK, 1800))
w("common/national_focus/rus_separatist.txt", tree("rus_separatist_focus", SEPT, 1100))

# =====================================================================
# Эффекты
# =====================================================================
# Генералы расходятся по политическим взглядам: левые — к красным, центр — в Республике, правые — к чёрным
LEFT_GEN = ["RUS_mikhail_tukhachevsky", "RUS_alexander_yegorov", "RUS_semyon_budyonny", "RUS_semyon_timoshenko", "RUS_avgust_kork",
            "RUS_georgy_zhukov", "RUS_pavel_rybalko", "RUS_mikhail_kedrov", "RUS_filipp_oktyabrsky"]
RIGHT_GEN = ["RUS_pyotr_wrangel", "RUS_pyotr_krasnov", "RUS_alexander_kutepov", "RUS_mikhail_diterikhs", "RUS_vladimir_kappel",
             "RUS_anton_turkul", "RUS_andrey_shkuro", "RUS_grigory_semyonov", "RUS_alexander_rodzyanko"]
# Урал — красные (Свердловск); юг и Поволжье — чёрные (Ростов)
RED_STATES = [653, 398, 399, 651, 652, 572, 400]
# Российское государство (тег RSG): восток Украины, Крым, Дон, Кубань, Ставрополье, Северный Кавказ,
# Поволжье от Астрахани до Казани и Чебоксар (Балаково, Ахтубинск, Михайловка, Пенза, Марий Эл)
BLK_STATES = [218, 238, 234, 235, 227, 228, 245, 221, 232, 233, 821, 827, 828, 236, 237, 217, 239, 829, 251, 250, 249,
              137, 401, 402, 265, 255, 256, 833]
def move(ch):
    # персонаж Республики переходит к повстанцам (скоуп: страна-повстанец)
    return f"""		SOV = {{
			if = {{
				limit = {{ has_character = {ch} }}
				{ch} = {{ set_nationality = PREV.PREV }}
			}}
			else_if = {{
				limit = {{ PREV = {{ NOT = {{ has_character = {ch} }} }} }}
				PREV = {{ recruit_character = {ch} }}
			}}
		}}
"""
def setup(kind):
    ide, flag, tree_, idea, tgt, cos, chs = {
        "red": ("communism", "rus_red_rebels", "rus_communist_focus", "rus_red_guard_idea", "rus_red_state", "RUS_RED_STATE", RED_CH),
        "black": ("fascism", "rus_black_rebels", "rus_fascist_focus", "rus_black_legion_idea", "rus_black_state", "RUS_BLACK_STATE", BLACK_CH)}[kind]
    leader, gens = ("RUS_leon_trotsky", LEFT_GEN) if kind == "red" else ("RUS_konstantin_rodzaevsky", RIGHT_GEN)
    cap = 653 if kind == "red" else 218   # Свердловск / Ростов
    s = f"""	every_country = {{
		limit = {{
			original_tag = SOV
			NOT = {{ tag = SOV }}
			has_government = {ide}
			NOT = {{ has_country_flag = {flag} }}
		}}
		set_country_flag = {flag}
		save_global_event_target_as = {tgt}
		set_cosmetic_tag = {cos}
		load_focus_tree = {{ tree = {tree_} keep_completed = no }}
		if = {{
			limit = {{ owns_state = {cap} }}
			set_capital = {{ state = {cap} }}
		}}
		add_ideas = {idea}
		add_ideas = rus_second_civil_war_idea
""" + ("\t\tadd_ideas = rus_red_split\n" if kind == "red" else "") + "".join(f"\t\trecruit_character = {c}\n" for c in chs)
    s += move(leader) + "".join(move(g) for g in gens)
    s += f"\t\tpromote_character = {leader}\n"
    return s + "\t}\n"
def setup_rsg():
    """скоуп: страна RSG (внутри эффекта Временного правительства)"""
    s = """		set_country_flag = rus_black_rebels
		save_global_event_target_as = rus_black_state
		inherit_technology = SOV
		set_politics = { ruling_party = fascism elections_allowed = no }
		set_popularities = { fascism = 70 neutrality = 20 democratic = 5 communism = 5 }
		load_focus_tree = { tree = rus_fascist_focus keep_completed = no }
		if = {
			limit = { owns_state = 218 }
			set_capital = { state = 218 }
		}
		add_ideas = rus_black_legion_idea
		add_ideas = rus_second_civil_war_idea
		add_manpower = 150000
		add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 20000 producer = SOV }
		add_equipment_to_stockpile = { type = artillery_equipment_1 amount = 1200 producer = SOV }
		add_equipment_to_stockpile = { type = support_equipment_1 amount = 600 producer = SOV }
		if = {
			limit = { NOT = { has_country_flag = rus_tpl_black_guard } }
			set_country_flag = rus_tpl_black_guard
			division_template = {
				name = "Chernaya Gvardiya"
				regiments = {
					infantry = { x = 0 y = 0 }
					infantry = { x = 0 y = 1 }
					infantry = { x = 0 y = 2 }
					infantry = { x = 1 y = 0 }
					infantry = { x = 1 y = 1 }
					infantry = { x = 1 y = 2 }
				}
				support = { artillery = { x = 0 y = 0 } }
			}
		}
		# армия: 1 дивизия на 500 тыс. жителей штата, от 1 до 4
		every_owned_state = {
			set_temp_variable = { rus_mil_n = state_population_k }
			divide_temp_variable = { rus_mil_n = 500 }
			round_temp_variable = rus_mil_n
			clamp_temp_variable = { var = rus_mil_n min = 1 max = 4 }
			create_unit = {
				division = "division_template = \\"Chernaya Gvardiya\\" start_experience_factor = 0.2 start_equipment_factor = 1.0"
				owner = PREV
				count = rus_mil_n
			}
		}
""" + "".join(f"\t\trecruit_character = {c}\n" for c in BLACK_CH)
    s += move("RUS_konstantin_rodzaevsky") + "".join(move(g) for g in RIGHT_GEN)
    return s + "\t\tpromote_character = RUS_konstantin_rodzaevsky\n"
def split(ide, size, states, label):
    filt = " ".join(f"state = {x}" for x in states)
    return f"""	# {label}
	if = {{
		limit = {{ any_owned_state = {{ OR = {{ {filt} }} is_fully_controlled_by = ROOT }} }}
		start_civil_war = {{
			ideology = {ide}
			size = {size}
			states = all
			states_filter = {{
				OR = {{ {filt} }}
				is_fully_controlled_by = ROOT
			}}
			keep_all_characters = yes
			keep_unit_leaders_trigger = {{ always = yes }}
		}}
	}}
	else = {{
		start_civil_war = {{
			ideology = {ide}
			size = {size}
			keep_all_characters = yes
			keep_unit_leaders_trigger = {{ always = yes }}
		}}
	}}
"""
eff = "# Вторая гражданская война (генерируется tools/civilwar.py)\n"
BS = " ".join(f"state = {x}" for x in BLK_STATES)
eff += f"""# «Последний конец»: красные восстают (раскол Советская Россия), Деникин берёт власть,
# а Национальный Союз отделяется как отдельная страна RSG «Российское государство» и объявляет войну всем.
rus_start_three_way_civil_war = {{
	set_country_flag = rus_second_civil_war
	set_global_flag = rus_civil_war_happened
	add_ideas = rus_second_civil_war_idea
	set_cosmetic_tag = RUS_DENIKIN	# «Российское Временное правительство» до фокуса «Восстановить выборы»
	remove_ideas = rus_red_agitation
	set_popularities = {{
		democratic = 48
		communism = 32
		fascism = 16
		neutrality = 4
	}}
{split("communism", 0.25, RED_STATES, "Советская Россия: Урал")}{setup("red")}	# Деникин распускает Государственный совет и берёт власть (если ещё не взял за 5 дней до войны)
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_denikin_regime }} }}
		rus_denikin_seizes_power = yes
	}}
	# в тот же день — Российское государство
	rus_start_black_uprising = yes
	# Сибирь — красным, Дальний Восток — Свободной России, флот — тем, кто держит порт (tools/cw2.py)
	rus_cw2_start = yes
	# национальные земли — всем трём сторонам, на землях автономий — претензии (tools/cwcores.py)
	rus_cw_cores_and_claims = yes
	country_event = {{ id = rus_civilwar.2 days = 1 }}
	# подготовка (tools/cwprep.py): банк — выбранной стороне, соперникам — их подготовка, игрока — за выбранную сторону
	rus_cwprep_deliver = yes
}}

rus_start_black_uprising = {{
	remove_ideas = rus_national_union_marches
	every_owned_state = {{
		limit = {{
			OR = {{ {BS} }}
			is_controlled_by = ROOT
		}}
		add_core_of = RSG
		transfer_state_to = RSG
	}}
	if = {{
		limit = {{ NOT = {{ country_exists = RSG }} }}
		release = RSG
	}}
	if = {{
		limit = {{ country_exists = RSG }}
		RSG = {{
{setup_rsg()}		}}
		# Кавказ — под властью Российского государства: восстание Грузии, Армении и Азербайджана будет против него
		every_owned_state = {{
			limit = {{
				OR = {{ is_core_of = GEO is_core_of = ARM is_core_of = AZR }}
				is_controlled_by = ROOT
			}}
			transfer_state_to = RSG
		}}
		RSG = {{
			declare_war_on = {{ target = SOV type = annex_everything }}
			if = {{
				limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
				declare_war_on = {{ target = event_target:rus_red_state type = annex_everything }}
			}}
		}}
	}}
	set_popularities = {{
		democratic = 45
		neutrality = 43
		communism = 6
		fascism = 6
	}}
	rus_cw_lore_schedule = yes
	# еженедельная проверка: кто победил в войне трёх сторон
	country_event = {{ id = rus_civilwar.40 days = 7 }}
	if = {{
		limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
		event_target:rus_red_state = {{ country_event = {{ id = rus_civilwar.40 days = 7 }} }}
	}}
	if = {{
		limit = {{ country_exists = RSG }}
		RSG = {{ country_event = {{ id = rus_civilwar.40 days = 7 }} }}
	}}
	country_event = {{ id = rus_civilwar.10 days = 3 }}
	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_side_chosen }} }}
		country_event = {{ id = rus_civilwar.5 days = 1 }}
	}}
}}
"""
eff += "\n# Страховка: повторная настройка повстанцев (если не сработала при расколе)\nrus_setup_rebels = {\n" + setup("red") + "\tif = {\n\t\tlimit = { country_exists = RSG RSG = { NOT = { has_country_flag = rus_black_rebels } } }\n\t\tRSG = {\n" + setup_rsg() + "\t\t}\n\t}\n}\n"
eff += """
# Послевоенный съезд красных
rus_red_clique_left = {
	add_ideas = rus_rr_world_revolution
	if = {
		limit = { NOT = { has_character = RUS_leon_trotsky } }
		recruit_character = RUS_leon_trotsky
	}
	promote_character = RUS_leon_trotsky
	set_party_name = { ideology = communism long_name = RUS_party_red_left_long name = RUS_party_red_left }
}
rus_red_clique_center = {
	add_ideas = rus_rr_collective_leadership
	if = {
		limit = { NOT = { has_character = RUS_grigory_zinoviev } }
		recruit_character = RUS_grigory_zinoviev
	}
	promote_character = RUS_grigory_zinoviev
	set_party_name = { ideology = communism long_name = RUS_party_red_center_long name = RUS_party_red_center }
}
rus_red_clique_right = {
	add_ideas = rus_rr_nep
	if = {
		limit = { NOT = { has_character = RUS_nikolai_bukharin } }
		recruit_character = RUS_nikolai_bukharin
	}
	promote_character = RUS_nikolai_bukharin
	set_party_name = { ideology = communism long_name = RUS_party_red_right_long name = RUS_party_red_right }
}

# Послевоенный путь Российского государства
rus_black_fascist_path = {
	set_country_flag = rus_black_fascist
	add_ideas = rus_rs_vozhdism
	if = {
		limit = { NOT = { has_character = RUS_sergey_taboritsky } }
		recruit_character = RUS_sergey_taboritsky
	}
	set_politics = { ruling_party = fascism elections_allowed = no }
	promote_character = RUS_sergey_taboritsky
	set_cosmetic_tag = RUS_BLACK_STATE
}
rus_black_monarchy_path = {
	set_country_flag = rus_black_monarchy
	add_ideas = rus_rs_autocracy
	if = {
		limit = { NOT = { has_character = RUS_nicholas_ii } }
		recruit_character = RUS_nicholas_ii
	}
	set_popularities = {
		neutrality = 65
		fascism = 25
		democratic = 7
		communism = 3
	}
	set_party_name = { ideology = neutrality long_name = RUS_party_monarchists_long name = RUS_party_monarchists }
	set_politics = { ruling_party = neutrality elections_allowed = no }
	promote_character = RUS_nicholas_ii
	set_cosmetic_tag = RUS_EMPIRE
}
rus_black_join_germany = {
	add_opinion_modifier = { target = GER modifier = rus_ideological_friend }
	GER = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
	if = {
		limit = { GER = { is_faction_leader = yes } is_in_faction = no }
		GER = { add_to_faction = ROOT }
	}
	else = {
		give_military_access = GER
		GER = { give_military_access = ROOT }
	}
}
rus_black_japan_pact = {
	add_opinion_modifier = { target = JAP modifier = rus_ideological_friend }
	JAP = { add_opinion_modifier = { target = ROOT modifier = rus_ideological_friend } }
	diplomatic_relation = { country = JAP relation = non_aggression_pact active = yes }
	if = {
		limit = {
			has_country_flag = rus_black_fascist
			JAP = { is_faction_leader = yes has_government = fascism }
			is_in_faction = no
		}
		JAP = { add_to_faction = ROOT }
	}
}
"""
w("common/scripted_effects/RUS_civil_war_effects.txt", eff)
L.update({
 "RUS_party_red_left": "Левая оппозиция", "RUS_party_red_left_long": "РКП (левая оппозиция)",
 "RUS_party_red_center": "Центр РКП", "RUS_party_red_center_long": "Российская коммунистическая партия (центр)",
 "RUS_party_red_right": "Правые РКП", "RUS_party_red_right_long": "Российская коммунистическая партия (правые)",
 "RUS_party_monarchists": "Монархисты", "RUS_party_monarchists_long": "Союз русского народа",
 "RUS_faction_comintern": "Красный Интернационал",
})
# старые определения в общем файле эффектов убрать
SE = f"{M}/common/scripted_effects/RUS_scripted_effects.txt"
se = open(SE, encoding="utf-8").read()
for name in ("rus_start_communist_civil_war", "rus_start_fascist_civil_war"):
    m = re.search(r"\n" + name + r" = \{\n.*?\n\}\n", se, re.S)
    if m: se = se[:m.start()] + "\n" + se[m.end():]
open(SE, "w", encoding="utf-8").write(se)

# =====================================================================
# События: выбор стороны и окончание войны
# =====================================================================
EP = f"{M}/events/RUS_civil_war.txt"
e = open(EP, encoding="utf-8").read()
a = e.index("\n", e.index("add_namespace")) + 1; z = e.index("# Скрытое: национальные восстания")
e = e[:a] + """
# «Последний конец» — восстание красных: Советская Россия
country_event = {
	id = rus_civilwar.1
	title = rus_civilwar.1.t
	desc = rus_civilwar.1.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	immediate = {
		hidden_effect = { rus_start_three_way_civil_war = yes }
	}

	option = {
		name = rus_civilwar.1.a
		custom_effect_tooltip = rus_civilwar.1.tt
	}
}

# После победы: Вождь Родзаевский убит, временно правит генерал Штейфон
country_event = {
	id = rus_civilwar.30
	title = rus_civilwar.30.t
	desc = rus_civilwar.30.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_civilwar.30.a
		set_country_flag = rus_vozhd_dead
		if = {
			limit = { NOT = { has_character = RUS_boris_shteifon } }
			recruit_character = RUS_boris_shteifon
		}
		promote_character = RUS_boris_shteifon
		if = {
			limit = { has_character = RUS_konstantin_rodzaevsky }
			retire_character = RUS_konstantin_rodzaevsky
		}
		add_stability = -0.10
		add_war_support = 0.05
		country_event = { id = rus_civilwar.31 days = 5 }
	}
}

# Кто наследует Вождю: переворот Таборицкого или регентство Врангеля и возвращение монархии
country_event = {
	id = rus_civilwar.31
	title = rus_civilwar.31.t
	desc = rus_civilwar.31.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	trigger = {
		has_country_flag = rus_vozhd_dead
		NOT = { has_completed_focus = RUS_RS_fascist_state }
		NOT = { has_completed_focus = RUS_RS_restore_monarchy }
	}

	option = {
		name = rus_civilwar.31.a
		ai_chance = { base = 2 }
		if = {
			limit = { has_character = RUS_boris_shteifon }
			retire_character = RUS_boris_shteifon
		}
		complete_national_focus = RUS_RS_fascist_state
	}
	option = {
		name = rus_civilwar.31.b
		ai_chance = { base = 1 }
		set_country_flag = rus_wrangel_regent
		if = {
			limit = { NOT = { has_character = RUS_pyotr_wrangel } }
			recruit_character = RUS_pyotr_wrangel
		}
		set_politics = { ruling_party = neutrality elections_allowed = no }
		add_popularity = { ideology = neutrality popularity = 0.30 }
		promote_character = RUS_pyotr_wrangel
		if = {
			limit = { has_character = RUS_boris_shteifon }
			retire_character = RUS_boris_shteifon
		}
		custom_effect_tooltip = rus_civilwar.31.b_tt
	}
}

# Национальный Союз отделился: Российское государство объявляет войну
country_event = {
	id = rus_civilwar.2
	title = rus_civilwar.2.t
	desc = rus_civilwar.2.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	option = {
		name = rus_civilwar.2.a
	}
}

# Скрытая еженедельная проверка: осталось ли одно русское правительство
country_event = {
	id = rus_civilwar.40
	hidden = yes
	is_triggered_only = yes

	immediate = {
		if = {
			limit = { NOT = { has_global_flag = rus_cw_over } }
			if = {
				limit = { NOT = { any_other_country = { rus_is_russian_gov = yes } } }
				set_global_flag = rus_cw_over
				rus_cw2_unlock_factions = yes
				if = {
					limit = { tag = SOV }
					country_event = { id = rus_civilwar.20 days = 1 }
				}
				else_if = {
					limit = { has_country_flag = rus_red_rebels }
					country_event = { id = rus_civilwar.21 days = 1 }
				}
				else_if = {
					limit = { has_country_flag = rus_black_rebels }
					country_event = { id = rus_civilwar.22 days = 1 }
				}
			}
			else = {
				country_event = { id = rus_civilwar.40 days = 7 }
			}
		}
	}

	option = {
		name = rus_civilwar.40.a
	}
}

# Республика в опасности: восстали и красные, и чёрные. Остаться за Республику или возглавить повстанцев
country_event = {
	id = rus_civilwar.5
	title = rus_civilwar.5.t
	desc = rus_civilwar.5.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes

	immediate = {
		hidden_effect = { rus_setup_rebels = yes }
	}

	option = {
		name = rus_civilwar.5.a
		ai_chance = { base = 100 }
		add_political_power = 100
		add_war_support = 0.10
	}
	option = {
		name = rus_civilwar.5.b
		trigger = { event_target:rus_red_state = { exists = yes } }
		ai_chance = { base = 0 }
		event_target:rus_red_state = { change_tag_from = ROOT }
	}
	option = {
		name = rus_civilwar.5.c
		trigger = { event_target:rus_black_state = { exists = yes } }
		ai_chance = { base = 0 }
		event_target:rus_black_state = { change_tag_from = ROOT }
	}
	option = {
		name = rus_civilwar.5.e
		trigger = { country_exists = FER FER = { has_country_flag = rus_fer_free } }
		ai_chance = { base = 0 }
		FER = { change_tag_from = ROOT }
	}
}

""" + e[z:]
open(EP, "w", encoding="utf-8").write(e)
L["rus_civilwar.30.t"] = "Смерть Вождя"
L["rus_civilwar.30.d"] = "На параде Победы на Красной площади в автомобиль Вождя бросили бомбу. Константин Родзаевский, тяжело раненный, промучился неделю — врачи боролись за его жизнь, но заражение крови оказалось сильнее. Вождь Национального Союза умер, не оставив наследника.\\n\\nВременно власть принял генерал §YБорис Штейфон§!. В Национальном Союзе раскол: одни требуют передать власть §YСергею Таборицкому§!, другие — созвать §YЗемский собор§! и вернуть на престол Николая II."
L["rus_civilwar.30.a"] = "Вечная память Вождю."
L["rus_civilwar.31.t"] = "Наследство Вождя"
L["rus_civilwar.31.d"] = "Генерал §YБорис Штейфон§! правит всего несколько дней, а Москва уже полна слухов. Чернорубашечники §YСергея Таборицкого§! заняли Лубянку и требуют передать власть «старому соратнику Вождя». Офицеры и казачьи атаманы стоят за §YПетра Врангеля§!: барон обещает созвать Земский собор и вернуть на престол Николая II.\\n\\nШтейфон не удержит власть. Вопрос лишь в том, кому он её отдаст."
L["rus_civilwar.31.a"] = "Таборицкий берёт власть: Национальное государство"
L["rus_civilwar.31.b"] = "Врангель — регент: монархия будет восстановлена"
L["rus_civilwar.31.b_tt"] = "§YПётр Врангель§! становится регентом. Откроется фокус §Y«Земский собор»§!: Николай II вернётся на престол. Путь Таборицкого будет закрыт."
L["rus_civilwar.5.b"] = "Возглавить красных: играть за Советскую Россию"
L["rus_civilwar.5.c"] = "Возглавить Национальный Союз: играть за Российское государство"
L["rus_civilwar.5.e"] = "Уехать во Владивосток: играть за Дальневосточную Россию"
L["rus_civilwar.1.tt"] = "В тот же день от России отделится §OРоссийское государство§! Национального Союза и объявит войну всем. Урал и Сибирь уйдут к §RСоветской России§!, Дальний Восток — к §GДальневосточному правительству Свободной России§!, которое не признает хунту и объявит временную независимость. Монголия присоединит Туву. Через несколько дней восстанут §Yнациональные окраины§!."
L["rus_civilwar.40.a"] = "ОК"
OA = f"{M}/common/on_actions/RUS_on_actions.txt"
o = open(OA, encoding="utf-8").read()
# победу в войне трёх сторон теперь определяет еженедельная проверка rus_civilwar.40 (война с RSG — не гражданская)
m = re.search(r"\n\t# Конец гражданской войны[^\n]*\n\ton_civil_war_end = \{\n.*?\n\t\}\n", o, re.S)
if m:
    o = o[:m.start()] + "\n" + o[m.end():]
open(OA, "w", encoding="utf-8").write(o)

# =====================================================================
# Ополчения, национальные восстания и решения гражданской войны
# =====================================================================
# Украина, Закавказье и Бухара восстают всегда (100%), остальные — с шансом. Бухара — раньше Узбекистана (общий штат 830)
SEP = [("UKR", 100), ("BLR", 40), ("GEO", 100), ("ARM", 100), ("AZR", 100), ("KAZ", 50), ("BUK", 100), ("UZB", 50)]
SEPFLAG = {"UKR": "ukr", "BLR": "blr", "GEO": "geo", "ARM": "arm", "AZR": "azr", "KAZ": "alash", "UZB": "turk", "BUK": "turk"}
# особая настройка после восстания: гетман, демократии Закавказья, эмир (tools/cw2.py)
SEPEXTRA = {"UKR": "rus_cw2_ukr_hetmanate", "GEO": "rus_cw2_geo_republic", "ARM": "rus_cw2_arm_republic", "AZR": "rus_cw2_azr_republic", "BUK": "rus_cw2_buk_emirate"}
def militia_in(state_scope, owner, per_k, mx, name):
    # число дивизий по населению штата: 1 на per_k тысяч жителей, от 1 до mx
    return f"""{state_scope} = {{
					set_temp_variable = {{ rus_mil_n = THIS.state_population_k }}
					divide_temp_variable = {{ rus_mil_n = {per_k} }}
					round_temp_variable = rus_mil_n
					clamp_temp_variable = {{ var = rus_mil_n min = 1 max = {mx} }}
					create_unit = {{
						division = "division_template = \\"{name}\\" start_experience_factor = 0.05 start_equipment_factor = 0.8"
						owner = {owner}
						count = rus_mil_n
					}}
				}}"""
TPL = """	if = {{
		limit = {{ NOT = {{ has_country_flag = rus_tpl_{flag} }} }}
		set_country_flag = rus_tpl_{flag}
		division_template = {{
			name = "{name}"
			regiments = {{
				infantry = {{ x = 0 y = 0 }}
				infantry = {{ x = 0 y = 1 }}
				infantry = {{ x = 0 y = 2 }}
				infantry = {{ x = 1 y = 0 }}
				infantry = {{ x = 1 y = 1 }}
			}}
		}}
	}}
"""
fx = "\n# Шаблоны ополчения: 5 пехотных батальонов\n"
fx += "rus_militia_template = {\n" + TPL.format(flag="militia", name="Opolchenie") + "}\n"
fx += "rus_sep_militia_template = {\n" + TPL.format(flag="sep_militia", name="Natsionalnoe Opolchenie") + "}\n"
# восставшие сепаратисты: ополчения во всех их штатах и война со всеми русскими правительствами
fx += """
# Вызывается в скоупе вышедшей национальной страны
rus_separatist_rise = {
	set_country_flag = rus_sep_risen
	load_focus_tree = { tree = rus_separatist_focus keep_completed = no }
	rus_sep_militia_template = yes
	add_manpower = 20000
	every_owned_state = {
		set_temp_variable = { rus_mil_n = state_population_k }
		divide_temp_variable = { rus_mil_n = 900 }
		round_temp_variable = rus_mil_n
		clamp_temp_variable = { var = rus_mil_n min = 1 max = 4 }
		create_unit = {
			division = "division_template = \\"Natsionalnoe Opolchenie\\" start_experience_factor = 0.05 start_equipment_factor = 0.8"
			owner = PREV
			count = rus_mil_n
		}
	}
	save_event_target_as = rus_separatist
	every_country = {
		limit = { rus_is_russian_gov = yes exists = yes NOT = { has_war_with = event_target:rus_separatist } }
		event_target:rus_separatist = { declare_war_on = { target = PREV type = annex_everything } }
	}
}

# Национальные восстания. Вызывается в скоупе любого русского правительства (Республика, красные, чёрные).
# Федеративный закон снижает шанс восстания, победа сепаратистов на выборах в автономии — удваивает.
rus_national_uprisings = {
"""
for t, ch_ in SEP:
    ext = f"\n\t\t{t} = {{ {SEPEXTRA[t]} = yes }}" if t in SEPEXTRA else ""
    if ch_ >= 100:
        fx += f"""	if = {{
		limit = {{ any_owned_state = {{ is_core_of = {t} }} NOT = {{ country_exists = {t} }} }}
		release = {t}
		{t} = {{ rus_separatist_rise = yes }}{ext}
	}}
"""
        continue
    fx += f"""	if = {{
		limit = {{ any_owned_state = {{ is_core_of = {t} }} NOT = {{ country_exists = {t} }} }}
		random_list = {{
			{ch_} = {{
				modifier = {{ factor = 0.4 SOV = {{ has_country_flag = rus_federal_law }} }}
				modifier = {{ factor = 2 SOV = {{ has_country_flag = rus_reg_{SEPFLAG[t]}_separatist }} }}
				release = {t}
				{t} = {{ rus_separatist_rise = yes }}
			}}
			{100 - ch_} = {{ }}
		}}
	}}
"""
fx += "\t# Кавказская коалиция и союз Украины с Беларусью\n\trus_cw2_sep_alliances = yes\n}\n"
EFF_ = f"{M}/common/scripted_effects/RUS_civil_war_effects.txt"
open(EFF_, "a", encoding="utf-8").write(fx)
se = open(SE, encoding="utf-8").read()
m = re.search(r"\n(# Национальные восстания[^\n]*\n(?:#[^\n]*\n)*)?rus_national_uprisings = \{\n.*?\n\}\n", se, re.S)
if m: se = se[:m.start()] + "\n" + se[m.end():]
open(SE, "w", encoding="utf-8").write(se)

# решения гражданской войны — для Республики, красных и чёрных
INWAR = """OR = {
				AND = { tag = SOV has_country_flag = rus_second_civil_war }
				has_country_flag = rus_red_rebels
				has_country_flag = rus_black_rebels
			}
			has_war = yes"""
cat = f"""rus_civil_war_category = {{
	icon = generic_political_actions
	allowed = {{ OR = {{ original_tag = SOV original_tag = RSG }} }}
	visible = {{
		{INWAR}
	}}
	priority = 100
}}
"""
w("common/decisions/categories/RUS_civil_war_category.txt", cat)
dec = f"""rus_civil_war_category = {{
	rus_cw_general_mobilization = {{
		icon = generic_prepare_civil_war
		cost = 50
		days_re_enable = 365
		available = {{ has_war = yes }}
		days_remove = 120
		complete_effect = {{
			add_manpower = 40000
		}}
		modifier = {{
			conscription_factor = 0.25
			training_time_factor = -0.20
			stability_factor = -0.05
		}}
		ai_will_do = {{ factor = 5 }}
	}}
	rus_cw_economic_mobilization = {{
		icon = generic_industry
		cost = 50
		days_re_enable = 180
		available = {{ has_war = yes }}
		days_remove = 180
		modifier = {{
			industrial_capacity_factory = 0.10
			production_speed_arms_factory_factor = 0.25
			consumer_goods_factor = -0.05
			stability_factor = -0.05
		}}
		ai_will_do = {{ factor = 5 }}
	}}
	rus_cw_raise_militia = {{
		icon = generic_prepare_civil_war
		cost = 25
		state_target = yes
		target_trigger = {{
			FROM = {{
				is_controlled_by = ROOT
				OR = {{ is_core_of = ROOT is_core_of = SOV }}
				NOT = {{ has_state_flag = rus_militia_raised }}
			}}
		}}
		available = {{
			has_war = yes
			custom_trigger_tooltip = {{
				tooltip = rus_cw_raise_militia_once_tt
				NOT = {{ has_country_flag = rus_militia_raised_year }}
			}}
		}}
		complete_effect = {{
			custom_effect_tooltip = rus_cw_raise_militia_tt
			hidden_effect = {{
				rus_militia_template = yes
				{militia_in("FROM", "ROOT", 700, 6, "Opolchenie")}
				FROM = {{ set_state_flag = {{ flag = rus_militia_raised days = 365 }} }}
				set_country_flag = {{ flag = rus_militia_raised_year days = 365 }}
			}}
			add_stability = -0.01
		}}
		ai_will_do = {{ factor = 3 }}
	}}
	rus_cw_disband_militia = {{
		icon = generic_army_support
		cost = 10
		visible = {{
			OR = {{
				has_template = "Opolchenie"
				has_template = "Natsionalnoe Opolchenie"
			}}
		}}
		available = {{
			OR = {{
				has_template = "Opolchenie"
				has_template = "Natsionalnoe Opolchenie"
			}}
		}}
		complete_effect = {{
			custom_effect_tooltip = rus_cw_disband_militia_tt
			hidden_effect = {{
				if = {{
					limit = {{ has_template = "Opolchenie" }}
					delete_units = {{ division_template = "Opolchenie" disband = yes }}
				}}
				if = {{
					limit = {{ has_template = "Natsionalnoe Opolchenie" }}
					delete_units = {{ division_template = "Natsionalnoe Opolchenie" disband = yes }}
				}}
			}}
			add_stability = 0.02
		}}
		ai_will_do = {{
			factor = 1
			modifier = {{ factor = 0 has_war = yes }}
		}}
	}}
}}
"""
w("common/decisions/RUS_civil_war_decisions.txt", dec)
L.update({
 "rus_civil_war_category": "Гражданская война",
 "rus_civil_war_category_desc": "Чрезвычайные меры: мобилизация людей и заводов, призыв ополчения в регионах.",
 "rus_cw_general_mobilization": "Всеобщая мобилизация",
 "rus_cw_general_mobilization_desc": "Под ружьё — все, кто может держать винтовку. Призыв +25%, обучение быстрее на 20% на 120 дней. Объявить можно не чаще раза в год.",
 "rus_cw_economic_mobilization": "Мобилизация экономики",
 "rus_cw_economic_mobilization_desc": "Заводы переходят на военные заказы: +10% к выпуску, +25% к постройке военных заводов на 180 дней.",
 "rus_cw_raise_militia": "Призыв ополчения: [FROM.GetName]",
 "rus_cw_raise_militia_desc": "Местные дружины из пяти батальонов. Чем больше жителей в регионе, тем больше дивизий.",
 "rus_cw_raise_militia_tt": "В регионе появляются дивизии §Yополчения§! (5 пехотных батальонов): 1 дивизия на 700 тыс. жителей, от 1 до 6. Следующий призыв ополчения — в любом регионе — только через год.",
 "rus_cw_disband_militia": "Распустить ополчение",
 "rus_cw_disband_militia_desc": "Ополченцы возвращаются по домам: в поля и на заводы. Оружие сдают на склады.",
 "rus_cw_disband_militia_tt": "Все дивизии §Yополчения§! распускаются: люди возвращаются в резерв живой силы, снаряжение — на склады.",
 "rus_cw_raise_militia_once_tt": "С прошлого призыва ополчения прошёл год (призыв — не чаще раза в год)",
})

# =====================================================================
# Косметические теги: название, цвет, флаг
# =====================================================================
COS = {"RUS_RED_STATE": ("Советская Россия", "советский", (110, 12, 18)),
       "RUS_DENIKIN": ("Российское Временное правительство", "российский", (46, 100, 58)),
       "RUS_BLACK_STATE": ("Российское государство", "российский", (82, 50, 24)),
       "RUS_EMPIRE": ("Российская империя", "имперский", (96, 64, 30))}
cos = open(f"{V}/common/countries/cosmetic.txt", encoding="utf-8-sig").read()
cos = cos.rstrip() + "\n\n# --- РДФР: повстанцы второй гражданской войны ---\n"
for k, (n, adj, c) in COS.items():
    cos += f"{k} = {{\n\tcolor = rgb {{ {c[0]} {c[1]} {c[2]} }}\n\tcolor_ui = rgb {{ {min(255, c[0] + 60)} {min(255, c[1] + 40)} {min(255, c[2] + 30)} }}\n}}\n"
    for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
        L[k + ide] = n; L[k + ide + "_DEF"] = n; L[k + ide + "_ADJ"] = adj
w("common/countries/cosmetic.txt", cos)
RED_, GOLD, BLK_, YEL, WHT, BRN = (170, 10, 20), (255, 205, 0), (20, 20, 20), (240, 190, 20), (250, 250, 250), (70, 40, 20)
def star(d, cx, cy, r, col):
    import math
    pts = [(cx + (r if k % 2 == 0 else r * 0.4) * math.cos(-math.pi / 2 + k * math.pi / 5), cy + (r if k % 2 == 0 else r * 0.4) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col + (255,))
def red_flag(w_, h_):
    im = Image.new("RGBA", (w_, h_), RED_ + (255,)); d = ImageDraw.Draw(im)
    star(d, w_ * 0.2, h_ * 0.3, h_ * 0.2, GOLD)
    d.rectangle([0, h_ * 0.86, w_, h_], fill=GOLD + (255,))
    return im
def black_flag(w_, h_):
    im = Image.new("RGBA", (w_, h_)); d = ImageDraw.Draw(im)
    for i, c in enumerate((BLK_, YEL, WHT)): d.rectangle([0, h_ * i // 3, w_, h_ * (i + 1) // 3], fill=c + (255,))
    d.ellipse([w_ * 0.42, h_ * 0.30, w_ * 0.58, h_ * 0.70], fill=BRN + (255,), outline=BLK_ + (255,))
    return im
def empire_flag(w_, h_):
    im = Image.new("RGBA", (w_, h_)); d = ImageDraw.Draw(im)
    for i, c in enumerate((BLK_, YEL, WHT)): d.rectangle([0, h_ * i // 3, w_, h_ * (i + 1) // 3], fill=c + (255,))
    d.rectangle([0, 0, w_ * 0.3, h_ * 0.45], fill=YEL + (255,))
    d.polygon([(w_ * 0.15, h_ * 0.08), (w_ * 0.07, h_ * 0.36), (w_ * 0.23, h_ * 0.36)], fill=BLK_ + (255,))
    return im
def rdfr_flag(w_, h_):
    im = Image.new("RGBA", (w_, h_)); d = ImageDraw.Draw(im)
    for i, c in enumerate((WHT, (0, 57, 166), (213, 43, 30))): d.rectangle([0, h_ * i // 3, w_, h_ * (i + 1) // 3], fill=c + (255,))
    return im
FL = {"RSG": black_flag, "RUS_DENIKIN": rdfr_flag, "RUS_RED_STATE": red_flag, "RUS_BLACK_STATE": black_flag, "RUS_EMPIRE": empire_flag}
for sub, (fw, fh) in {"": (82, 52), "medium": (41, 26), "small": (10, 7)}.items():
    dd = os.path.join(M, "gfx/flags", sub); os.makedirs(dd, exist_ok=True)
    for k, f in FL.items():
        for ide in ("", "_communism", "_fascism", "_neutrality", "_democratic"):
            (f(82, 52).resize((fw, fh), Image.LANCZOS) if sub else f(fw, fh)).save(os.path.join(dd, k + ide + ".tga"))

for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_civilwar2_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("civilwar: red focuses", len(RED), "black focuses", len(BLK), "characters", len(CH), "loc", len(L))
