#!/usr/bin/env python3
"""Правила игры для всего пути России: выборы (частота, послевоенные, съезды партий), гражданская война
и все страны, которые в ней появляются (Республика, Советская Россия, Российское государство, Дальний Восток,
Грузия и Кавказ, окраины, Монголия, Япония).

Механические правила действуют для всех; правила с пометкой «ИИ» меняют только выбор компьютера
(вес фокусов и вариантов событий), игрок выбирает сам.

Запуск в конце цепочки, после rsg.py и до kr_icons.py:  python3 -I tools/pathrules.py democratic_russia
"""
import sys, os, re

M = sys.argv[1]
L = {}

def rd(p): return open(f"{M}/{p}", encoding="utf-8-sig").read()
def wr(p, s, bom=False):
    os.makedirs(os.path.dirname(f"{M}/{p}"), exist_ok=True)
    open(f"{M}/{p}", "w", encoding="utf-8-sig" if bom else "utf-8").write(s)
def rule(r, o): return f"has_game_rule = {{ rule = {r} option = {o} }}"
def anyrule(r, opts): return rule(r, opts[0]) if len(opts) == 1 else "OR = { " + " ".join(rule(r, o) for o in opts) + " }"

def block_end(s, i):
    """индекс закрывающей скобки блока, открытого первой '{' начиная с i"""
    i = s.index("{", i); d = 0
    while True:
        c = s[i]
        if c == "{": d += 1
        elif c == "}":
            d -= 1
            if d == 0: return i
        i += 1

# =====================================================================
# Правила
# =====================================================================
AI, GP = "RULE_GROUP_AI_BEHAVIOR", "RULE_GROUP_GAMEPLAY"
RULES = [
 # --- демократия и выборы ---
 ("RUS_election_frequency", GP, "Россия: как часто выборы",
  "Как часто проходят выборы в Государственную Думу (вместе с предвыборной кампанией с 1 декабря по 1 июня).",
  [("FOUR", "Раз в 4 года", "1937, 1941, 1945… — как в истории Республики."),
   ("TWO", "Раз в 2 года", "Дополнительные выборы в 1939, 1943, 1947…"),
   ("ONE", "Каждый год", "Выборы каждый июнь, начиная с 1937 года.")]),
 ("RUS_postwar_elections", GP, "Россия: послевоенные выборы",
  "Если выборы были отложены из-за войны с великой державой (например, Второй мировой), когда пройдут послевоенные выборы.",
  [("SIX_MONTHS", "Через полгода после войны", "Выборы назначаются через 6 месяцев после мира, всё это время идёт кампания."),
   ("THREE_MONTHS", "Через 3 месяца после войны", "Короткая послевоенная кампания."),
   ("NONE", "Не проводятся", "Отложенные выборы отменяются, следующие — по обычному графику.")]),
 ("RUS_party_congresses", GP, "Россия: съезды партий",
  "Перед каждыми выборами Кадеты, правые эсеры, Аграрная партия и ВПС проводят съезды и выдвигают кандидата.",
  [("ON", "Съезды проводятся", "Игрок сам выбирает кандидата каждой партии (из трёх следующих по списку); ИИ чаще оставляет прежнего."),
   ("OFF", "Без съездов", "Кандидаты меняются автоматически, по списку партии.")]),
 # --- гражданская война: механика ---
 ("RUS_cw_uprisings", GP, "Гражданская война: восстания окраин",
  "Какие национальные окраины восстают во время второй гражданской войны.",
  [("DYNAMIC", "Как сложится", "Украина, Кавказ и Бухара — всегда; Беларусь, Казахстан и Узбекистан — с шансом."),
   ("ALL", "Все окраины", "Восстают все восемь окраин."),
   ("NONE", "Без восстаний", "Окраины остаются в составе России (за Грузию сыграть нельзя).")]),
 ("RUS_cw_coalitions", GP, "Гражданская война: коалиции окраин",
  "Объединяются ли восставшие окраины в региональные коалиции и могут ли вступать в чужие альянсы.",
  [("REGIONAL", "Коалиции, чужие альянсы запрещены", "Восточная, Кавказская и Туркестанская коалиции; до конца войны окраины и Монголия не вступают в другие альянсы."),
   ("REGIONAL_FREE", "Коалиции, без запрета", "Коалиции создаются, но окраины могут вступать и в другие альянсы."),
   ("NONE", "Без коалиций", "Каждая окраина воюет сама за себя.")]),
 ("RUS_caucasus_peace", GP, "Гражданская война: мир на Кавказе",
  "Через сколько дней кавказские республики заключают белый мир со всеми сторонами гражданской войны.",
  [("DAYS_150", "Через 150 дней", "Таймер в решениях «Кавказский фронт»."),
   ("DAYS_300", "Через 300 дней", "Вдвое больше времени, чтобы взять Кавказ."),
   ("NEVER", "Никогда", "Кавказ воюет до победы или поражения.")]),
 ("RUS_mongolia_tuva", GP, "Гражданская война: Монголия и Тува",
  "Что происходит с Монголией и Тувой в начале второй гражданской войны.",
  [("ANNEX", "Монголия присоединяет Туву", "Обе выходят из Союза свободных народов."),
   ("STAY", "Остаются с Россией", "Монголия и Тува остаются союзниками Республики.")]),
 ("RUS_rsg_foreign_aid", GP, "Гражданская война: помощь Российскому государству",
  "Присылают ли фашистские Германия, Италия и Япония оружие и добровольцев Российскому государству.",
  [("ON", "Присылают", "ИИ почти всегда соглашается."), ("OFF", "Не присылают", "Российское государство воюет само.")]),
 ("RUS_japan_primorye", GP, "Гражданская война: Япония в Приморье",
  "Вводит ли Япония войска в Приморье после красного переворота на Дальнем Востоке.",
  [("DYNAMIC", "Как решит Япония", "ИИ — 80%, меньше, если Дальний Восток взял американские займы."),
   ("ALWAYS", "Всегда", "Японская военная администрация во Владивостоке."), ("NEVER", "Никогда", "Япония не вмешивается.")]),
 ("RUS_japan_return", GP, "Гражданская война: возврат Приморья",
  "Вернёт ли Япония побережье победителю гражданской войны.",
  [("DYNAMIC", "По шансам", "Российскому государству — 90%, Республике — 50% и переговоры."),
   ("ALWAYS", "Всегда", "Япония уходит из Приморья (Северный Сахалин остаётся у неё)."), ("NEVER", "Никогда", "Хунта остаётся во Владивостоке.")]),
 # --- гражданская война: выбор ИИ ---
 ("RUS_ai_republic_after_cw", AI, "Республика (ИИ): после победы",
  "Что делает ИИ-Республика (Временное правительство Деникина), победив в гражданской войне.",
  [("RANDOM", "Как решит ИИ", "Обычные веса фокусов."),
   ("ELECTIONS", "Восстановить выборы", "Хунта уходит, Республика возвращается к демократии."),
   ("DICTATORSHIP", "Военная диктатура", "Деникин не отдаёт власть.")]),
 ("RUS_ai_red_clique", AI, "Советская Россия (ИИ): съезд партии",
  "Какая клика побеждает на послевоенном съезде красных.",
  [("RANDOM", "Как решит ИИ", ""), ("TROTSKY", "Троцкий", "Перманентная революция."),
   ("ZINOVIEV", "Зиновьев", "Центр партии, пятилетка, Политбюро."), ("BUKHARIN", "Бухарин", "Правые: НЭП, «Обогащайтесь!».")]),
 ("RUS_ai_rsg_path", AI, "Российское государство (ИИ): после смерти Вождя",
  "Куда ведёт страну ИИ-Российское государство после победы и смерти Родзаевского.",
  [("RANDOM", "Как решит ИИ", ""), ("TABORITSKY", "Таборицкий", "Национальное государство, ось Москва — Берлин."),
   ("AUTOCRACY", "Николай II: самодержавие", "Земский собор, коронация, Охранное отделение."),
   ("FACADE", "Николай II: Сенат", "Земский собор, коронация, «фасадная демократия» с Правительствующим Сенатом.")]),
 ("RUS_ai_fer_government", AI, "Дальний Восток (ИИ): выборы",
  "Кто побеждает на выборах во Временную думу Дальнего Востока, если им управляет ИИ.",
  [("RANDOM", "Как сложится", "Кадеты — 70%, переворот Дальревкома — 30%."),
   ("KADETS", "Восточные кадеты", "Правительство Болдырева."), ("DALREVKOM", "Дальревком", "Красный переворот и союз с Советской Россией.")]),
 ("RUS_ai_fer_path", AI, "Дальний Восток (ИИ): русский вопрос",
  "Чем заканчивается временная независимость Дальнего Востока под управлением ИИ.",
  [("RANDOM", "Как решит ИИ", ""), ("REPUBLIC", "С Республикой", "Когда в Москве нет хунты — союз и возвращение в Россию."),
   ("SIBERIA", "Сибирская республика", "Независимость и война за Сибирь.")]),
 ("RUS_ai_georgia_path", AI, "Грузия (ИИ): судьба Кавказа",
  "Какой путь выбирает ИИ-Грузия.",
  [("RANDOM", "Как решит ИИ", "Чаще — федерация."), ("FEDERATION", "Закавказская федерация", "Жордания, Качазнуни и Расулзаде."),
   ("KOBA", "Коба", "Переворот Иосифа Джугашвили, Красный Кавказ.")]),
 ("RUS_ai_caucasus_unity", AI, "Кавказ (ИИ): объединение",
  "Соглашаются ли ИИ-Армения и ИИ-Азербайджан войти в Закавказскую федерацию, а кавказские республики — вернуться в Россию по приглашению Республики.",
  [("RANDOM", "Как сложится", "Федерация — 70%, Россия — 35% (70% с федеративным законом)."),
   ("ACCEPT", "Всегда соглашаются", ""), ("REFUSE", "Всегда отказываются", "")]),
]
out = "# Правила пути России (генерируется tools/pathrules.py)\n"
for rid, grp, name, desc, opts in RULES:
    out += f'{rid} = {{\n\tname = "{rid}_NAME"\n\tdesc = "{rid}_DESC"\n\tgroup = "{grp}"\n'
    for i, (on, ot, od) in enumerate(opts):
        out += f'\t{"default" if i == 0 else "option"} = {{\n\t\tname = {on}\n\t\ttext = "{rid}_{on}"\n\t\tdesc = "{rid}_{on}_DESC"\n\t\tallow_achievements = yes\n\t}}\n'
        L[f"{rid}_{on}"] = ot; L[f"{rid}_{on}_DESC"] = od or ot
    out += "}\n\n"
    L[f"{rid}_NAME"] = name; L[f"{rid}_DESC"] = desc
wr("common/game_rules/RUS_path_game_rules.txt", out)

# =====================================================================
# Помощники: вес фокусов и вариантов событий для ИИ
# =====================================================================
def focus_ai(path, fid, mods):
    s = rd(path)
    i = s.index(f"\tid = {fid}\n")
    a = s.rindex("focus = {", 0, i); z = block_end(s, a)
    blk = s[a:z]
    if "ai_will_do = {" in blk:
        j = blk.index("ai_will_do = {"); k = block_end(blk, j)
        blk = blk[:k] + "\n\t\t\t" + "\n\t\t\t".join(mods) + "\n\t\t" + blk[k:]
    else:
        j = blk.index("\t\tcompletion_reward")
        blk = blk[:j] + "\t\tai_will_do = {\n\t\t\tfactor = 1\n\t\t\t" + "\n\t\t\t".join(mods) + "\n\t\t}\n" + blk[j:]
    wr(path, s[:a] + blk + s[z:])

def option_ai(path, okey, mods):
    s = rd(path)
    i = s.index(f"name = {okey}\n")
    a = s.rindex("option = {", 0, i); z = block_end(s, a)
    blk = s[a:z]
    if "ai_chance = {" in blk:
        j = blk.index("ai_chance = {"); k = block_end(blk, j)
        blk = blk[:k] + "\n\t\t\t" + "\n\t\t\t".join(mods) + "\n\t\t" + blk[k:]
    else:
        j = blk.index("\n", blk.index(f"name = {okey}")) + 1
        blk = blk[:j] + "\t\tai_chance = {\n\t\t\tbase = 1\n\t\t\t" + "\n\t\t\t".join(mods) + "\n\t\t}\n" + blk[j:]
    wr(path, s[:a] + blk + s[z:])

def choice(rid, mapping, kind, path):
    """mapping: вариант правила -> список id фокусов/вариантов событий; остальные варианты этих id получают вес 0"""
    every = {x for xs in mapping.values() for x in xs}
    for opt, ids in mapping.items():
        for x in ids:
            others = [o for o, xs in mapping.items() if x not in xs]
            mods = []
            if others: mods.append(f"modifier = {{ factor = 0 {anyrule(rid, others)} }}")
            mods.append(f"modifier = {{ factor = 20 {rule(rid, opt)} }}")
            (focus_ai if kind == "focus" else option_ai)(path, x, mods)

FOC = "common/national_focus/"
# Республика после победы
focus_ai(FOC + "soviet.txt", "RUS_restore_elections",
         [f"modifier = {{ factor = 0 {rule('RUS_ai_republic_after_cw', 'DICTATORSHIP')} }}",
          f"modifier = {{ factor = 20 {rule('RUS_ai_republic_after_cw', 'ELECTIONS')} }}"])
choice("RUS_ai_red_clique", {"TROTSKY": ["RUS_RR_permanent_revolution"], "ZINOVIEV": ["RUS_RR_party_center"],
                             "BUKHARIN": ["RUS_RR_party_right"]}, "focus", FOC + "rus_communist.txt")
choice("RUS_ai_rsg_path", {"TABORITSKY": ["RUS_RS_fascist_state"], "AUTOCRACY": ["RUS_RS_restore_monarchy", "RUS_RS_autocracy_forever"],
                           "FACADE": ["RUS_RS_restore_monarchy", "RUS_RS_facade_democracy"]}, "focus", FOC + "rus_fascist.txt")
choice("RUS_ai_rsg_path", {"TABORITSKY": ["rus_civilwar.31.a"], "AUTOCRACY": ["rus_civilwar.31.b"], "FACADE": ["rus_civilwar.31.b"]}, "event", "events/RUS_civil_war.txt")
choice("RUS_ai_fer_path", {"REPUBLIC": ["FER_with_republic"], "SIBERIA": ["FER_siberian_republic"]}, "focus", FOC + "rus_fer.txt")
choice("RUS_ai_georgia_path", {"FEDERATION": ["GEO_tiflis_conference"], "KOBA": ["GEO_bolshevik_underground"]}, "focus", FOC + "rus_georgia.txt")
choice("RUS_ai_fer_government", {"KADETS": ["rus_cw2.11.a"], "DALREVKOM": ["rus_cw2.11.b"]}, "event", "events/RUS_cw2.txt")
choice("RUS_ai_caucasus_unity", {"ACCEPT": ["rus_geo.1.a"], "REFUSE": ["rus_geo.1.b"]}, "event", "events/RUS_georgia.txt")
choice("RUS_ai_caucasus_unity", {"ACCEPT": ["rus_cw2.80.a"], "REFUSE": ["rus_cw2.80.b"]}, "event", "events/RUS_cw2.txt")
choice("RUS_japan_primorye", {"ALWAYS": ["rus_cw2.20.a"], "NEVER": ["rus_cw2.20.b"]}, "event", "events/RUS_cw2.txt")
choice("RUS_rsg_foreign_aid", {"ON": ["rus_cw2.40.a"], "OFF": ["rus_cw2.40.b"]}, "event", "events/RUS_cw2.txt")

# =====================================================================
# Механика гражданской войны
# =====================================================================
CE = "common/scripted_effects/RUS_cw2_effects.txt"
e = rd(CE)
def rep(s, a, b, cnt=1):
    assert s.count(a) == cnt, (a[:60], s.count(a)); return s.replace(a, b)
# Монголия и Тува
e = rep(e, "limit = { country_exists = MON country_exists = TAN }",
        f"limit = {{ country_exists = MON country_exists = TAN {rule('RUS_mongolia_tuva', 'ANNEX')} }}")
# возврат Приморья
e = rep(e, "\tJAP = { country_event = { id = rus_cw2.50 days = 3 } }\n",
        f"\tif = {{\n\t\tlimit = {{ {rule('RUS_japan_return', 'ALWAYS')} }}\n\t\tJAP = {{ set_country_flag = rus_jap_will_return }}\n\t}}\n"
        f"\tif = {{\n\t\tlimit = {{ {rule('RUS_japan_return', 'NEVER')} }}\n\t\tJAP = {{ clr_country_flag = rus_jap_will_return }}\n\t}}\n"
        "\tJAP = { country_event = { id = rus_cw2.50 days = 3 } }\n")
# коалиции: без коалиций — флаги «уже создана» ставятся заранее; запрет — только при REGIONAL
e = rep(e, "rus_cw2_sep_alliances = {\n",
        f"rus_cw2_sep_alliances = {{\n\tif = {{\n\t\tlimit = {{ {rule('RUS_cw_coalitions', 'NONE')} }}\n"
        "\t\tset_global_flag = rus_east_formed\n\t\tset_global_flag = rus_turkestan_formed\n"
        "\t\tif = {\n\t\t\tlimit = { country_exists = GEO GEO = { has_country_flag = rus_sep_risen } }\n\t\t\tset_global_flag = rus_caucasus_formed\n\t\t}\n\t}\n")
e = rep(e, "\trus_cw2_lock_factions = yes\n", f"\tif = {{\n\t\tlimit = {{ {rule('RUS_cw_coalitions', 'REGIONAL')} }}\n\t\trus_cw2_lock_factions = yes\n\t}}\n")
# таймер Кавказа: 150 дней, 300 дней или никогда
e = rep(e, "\t\tset_global_flag = rus_caucasus_war\n",
        "\t\tset_global_flag = rus_caucasus_war\n"
        f"\t\tif = {{\n\t\t\tlimit = {{ {rule('RUS_caucasus_peace', 'DAYS_300')} }}\n\t\t\tset_global_flag = rus_caucasus_war_long\n\t\t}}\n"
        f"\t\tif = {{\n\t\t\tlimit = {{ {rule('RUS_caucasus_peace', 'NEVER')} }}\n\t\t\tset_global_flag = rus_caucasus_no_peace\n\t\t}}\n")
e = e.replace("rus_caucasus_uprisings = {\n", f"rus_caucasus_uprisings = {{\n\tif = {{\n\t\tlimit = {{ {rule('RUS_cw_uprisings', 'NONE')} }}\n\t\tset_global_flag = rus_no_uprisings\n\t}}\n", 1)
e = e.replace("\tif = {\n\t\tlimit = { any_owned_state = { is_core_of = GEO } NOT = { country_exists = GEO } }",
              "\tif = {\n\t\tlimit = { NOT = { has_global_flag = rus_no_uprisings } any_owned_state = { is_core_of = GEO } NOT = { country_exists = GEO } }", 1)
for t in ("ARM", "AZR"):
    e = e.replace(f"\tif = {{\n\t\tlimit = {{ any_owned_state = {{ is_core_of = {t} }} NOT = {{ country_exists = {t} }} }}\n\t\trelease = {t}\n\t\t{t} = {{\n\t\t\trus_separatist_rise = yes",
                  f"\tif = {{\n\t\tlimit = {{ NOT = {{ has_global_flag = rus_no_uprisings }} any_owned_state = {{ is_core_of = {t} }} NOT = {{ country_exists = {t} }} }}\n\t\trelease = {t}\n\t\t{t} = {{\n\t\t\trus_separatist_rise = yes", 1)
wr(CE, e)

# коалиции без запрета: после вступления запрет не ставится
e = rd(CE)
e = rep(e, "PREV = { set_rule = { can_join_factions = no } }",
        f"if = {{ limit = {{ {rule('RUS_cw_coalitions', 'REGIONAL')} }} PREV = {{ set_rule = {{ can_join_factions = no }} }} }}", e.count("PREV = { set_rule = { can_join_factions = no } }"))
wr(CE, e)
# «мир на Кавказе: никогда» — категория с таймером не показывается
CC = "common/decisions/categories/RUS_cw2_categories.txt"
c = rd(CC)
c = rep(c, "\t\thas_global_flag = rus_caucasus_war\n\t\tNOT = { has_global_flag = rus_caucasus_peace }\n",
        "\t\thas_global_flag = rus_caucasus_war\n\t\tNOT = { has_global_flag = rus_caucasus_peace }\n\t\tNOT = { has_global_flag = rus_caucasus_no_peace }\n")
wr(CC, c)
# «без восстаний» — нет и события о восстаниях
EC = "events/RUS_civil_war.txt"
c = rd(EC)
i = c.index("\tid = rus_civilwar.11\n")
j = c.index("\tis_triggered_only = yes\n", i) + len("\tis_triggered_only = yes\n")
if "RUS_cw_uprisings" not in c[i:j + 200]:
    c = c[:j] + f"\ttrigger = {{ NOT = {{ {rule('RUS_cw_uprisings', 'NONE')} }} }}\n" + c[j:]
wr(EC, c)

# второй таймер Кавказа (300 дней) и «никогда»
CD = "common/decisions/RUS_cw2_decisions.txt"
d = rd(CD)
i = d.index("\trus_caucasus_deadline = {"); z = block_end(d, i)
m = d[i:z + 1]
d = d[:i] + rep(m, "has_global_flag = rus_caucasus_war\n", "has_global_flag = rus_caucasus_war\n\t\t\tNOT = { has_global_flag = rus_caucasus_no_peace }\n\t\t\tNOT = { has_global_flag = rus_caucasus_war_long }\n") + "\n" + \
    rep(rep(rep(m, "rus_caucasus_deadline = {", "rus_caucasus_deadline_long = {"), "has_global_flag = rus_caucasus_war\n", "has_global_flag = rus_caucasus_war_long\n"),
        "days_mission_timeout = 150", "days_mission_timeout = 300").replace("tooltip = rus_caucasus_deadline_tt", "tooltip = rus_caucasus_deadline_tt") + d[z + 1:]
wr(CD, d)
L["rus_caucasus_deadline_long"] = "Мир на Кавказе"
L["rus_caucasus_deadline_long_desc"] = "Если за 300 дней Кавказ не будет побеждён, Грузия, Армения и Азербайджан заключат белый мир со всеми сторонами гражданской войны."

# восстания окраин: «без восстаний» и «все окраины»
CWE = "common/scripted_effects/RUS_civil_war_effects.txt"
c = rd(CWE)
i = c.index("rus_national_uprisings = {\n"); z = block_end(c, i)
body = c[i:z + 1]
body2 = re.sub(r"\n(\t+)(\d+) = \{ \}", lambda m: f"\n{m.group(1)}{m.group(2)} = {{ modifier = {{ factor = 0 {rule('RUS_cw_uprisings', 'ALL')} }} }}", body)
body2 = body2.replace("rus_national_uprisings = {\n", "rus_national_uprisings_all = {\n", 1)
c = c[:i] + f"rus_national_uprisings = {{\n\tif = {{\n\t\tlimit = {{ NOT = {{ {rule('RUS_cw_uprisings', 'NONE')} }} }}\n\t\trus_national_uprisings_all = yes\n\t}}\n}}\n" + body2 + c[z + 1:]
wr(CWE, c)

# =====================================================================
# Выборы: частота, послевоенные выборы
# =====================================================================
ST = "common/scripted_triggers/RUS_scripted_triggers.txt"
s = rd(ST)
s = re.sub(r"\n# Дополнительные выборы \(pathrules\).*?# Конец дополнительных выборов\n", "\n", s, flags=re.S)
YEARS = range(1938, 1971)
def extra(y, opt): return (y - 1937) % 4 != 0 if opt == "ONE" else (y - 1937) % 4 == 2
win = ""
for opt in ("TWO", "ONE"):
    ys = [y for y in YEARS if extra(y, opt)]
    win += f"\t\t\tAND = {{\n\t\t\t\t{rule('RUS_election_frequency', opt)}\n\t\t\t\tOR = {{\n" + "".join(
        f"\t\t\t\t\tAND = {{ date > {y-1}.11.30 date < {y}.6.2 }}\n" for y in ys) + "\t\t\t\t}\n\t\t\t}\n"
s = s.rstrip("\n") + f"""

# Дополнительные выборы (pathrules): сезон кампании перед внеочередными выборами по правилу «как часто выборы»
rus_campaign_season_extra = {{
	NOT = {{ has_country_flag = rus_elections_postponed }}
	OR = {{
{win}	}}
}}
# Конец дополнительных выборов
"""
if "rus_campaign_season_extra = yes" not in s:
    s = rep(s, "\t\tOR = {\n\t\t\thas_country_flag = rus_postwar_election_scheduled\n",
            "\t\tOR = {\n\t\t\thas_country_flag = rus_postwar_election_scheduled\n\t\t\trus_campaign_season_extra = yes\n")
wr(ST, s)

ev = "add_namespace = rus_extra_elections\n\n# Скрытое: каждый июнь — внеочередные выборы, если их требует правило «как часто выборы»\ncountry_event = {\n\tid = rus_extra_elections.1\n\thidden = yes\n\tis_triggered_only = yes\n\timmediate = {\n\t\tcountry_event = { id = rus_extra_elections.1 days = 365 }\n"
conds = []
for opt in ("TWO", "ONE"):
    for y in YEARS:
        if extra(y, opt): conds.append(f"AND = {{ {rule('RUS_election_frequency', opt)} date > {y}.5.10 date < {y}.7.20 }}")
ev += "\t\tif = {\n\t\t\tlimit = {\n\t\t\t\ttag = SOV\n\t\t\t\tNOT = { has_country_flag = rus_denikin_regime }\n\t\t\t\tNOT = { has_country_flag = rus_second_civil_war }\n\t\t\t\tNOT = { has_country_flag = rus_state_council }\n\t\t\t\thas_country_flag = rus_first_election_done\n\t\t\t\trus_parliament_active = yes\n\t\t\t\thas_elections = yes\n\t\t\t\tOR = {\n" + \
      "".join(f"\t\t\t\t\t{x}\n" for x in conds) + "\t\t\t\t}\n\t\t\t}\n"
ev += f"""			if = {{
				limit = {{
					any_enemy_country = {{ is_major = yes }}
					{rule("RUS_wartime_elections", "POSTPONE")}
				}}
				if = {{
					limit = {{ NOT = {{ has_country_flag = rus_elections_postponed }} NOT = {{ has_country_flag = rus_postwar_election_scheduled }} }}
					set_country_flag = rus_elections_postponed
					rus_campaign_reset = yes
					country_event = rus_wartime.1
				}}
			}}
			else_if = {{
				limit = {{ NOT = {{ has_country_flag = rus_postwar_election_scheduled }} }}
				country_event = rus_elections.0
			}}
		}}
	}}
}}

# Скрытое: война окончена, а послевоенных выборов по правилу нет — выборы по обычному графику
country_event = {{
	id = rus_extra_elections.2
	hidden = yes
	trigger = {{
		tag = SOV
		has_country_flag = rus_elections_postponed
		NOT = {{ has_country_flag = rus_postwar_election_scheduled }}
		NOT = {{ any_enemy_country = {{ is_major = yes }} }}
		{rule("RUS_postwar_elections", "NONE")}
	}}
	mean_time_to_happen = {{ days = 1 }}
	immediate = {{
		clr_country_flag = rus_elections_postponed
	}}
}}
"""
# послевоенные выборы: 6 или 3 месяца, или не проводятся
w = rd("events/RUS_wartime.txt")
w = rep(w, "\t\tNOT = { any_enemy_country = { is_major = yes } }\n\t}\n\tmean_time_to_happen",
        f"\t\tNOT = {{ any_enemy_country = {{ is_major = yes }} }}\n\t\tNOT = {{ {rule('RUS_postwar_elections', 'NONE')} }}\n\t}}\n\tmean_time_to_happen")
w = rep(w, "\t\tcountry_event = { id = rus_wartime.3 days = 182 }\n",
        f"\t\tif = {{\n\t\t\tlimit = {{ {rule('RUS_postwar_elections', 'THREE_MONTHS')} }}\n\t\t\tcountry_event = {{ id = rus_wartime.3 days = 91 }}\n\t\t}}\n"
        "\t\telse = {\n\t\t\tcountry_event = { id = rus_wartime.3 days = 182 }\n\t\t}\n")
wr("events/RUS_wartime.txt", w)

# =====================================================================
# Съезды партий
# =====================================================================
src = open(os.path.join(os.path.dirname(__file__), "leaders.py"), encoding="utf-8").read()
a = src.index("POOLS = {"); z = src.index("\n}\n", a) + 3
DEM = NEU = MIL = None
POOLS = eval(src[a + len("POOLS = "):z], {"DEM": DEM, "NEU": NEU, "MIL": MIL, "dict": dict})
PART = {"kadets": ("Кадетов", "Конституционно-демократической партии"), "esers": ("правых эсеров", "Партии социалистов-революционеров"),
        "agrarians": ("Аграрной партии", "Аграрной партии России"), "patriots": ("ВПС", "Всероссийского Патриотического Союза")}
eff = "\n############################################################\n# Съезды партий: выбор кандидата (генерируется tools/pathrules.py)\n"
cev = "add_namespace = rus_congress\n\n"
for n, (p, (ide, pool)) in enumerate(POOLS.items(), 1):
    N = len(pool)
    for j in range(1, N):
        eff += f"rus_{p}_choose_{j} = {{\n"
        for k in range(j):
            eff += f"\tif = {{\n\t\tlimit = {{ check_variable = {{ rus_{p}_leader = {k} }} has_character = {pool[k][0]} }}\n\t\tretire_character = {pool[k][0]}\n\t}}\n"
        eff += f"\tset_variable = {{ rus_{p}_leader = {j} }}\n\tset_variable = {{ rus_{p}_terms = 0 }}\n\tclr_country_flag = rus_{p}_term_limited\n"
        eff += f"\tif = {{\n\t\tlimit = {{ has_country_flag = rus_ruling_{p} }}\n\t\trus_{p}_promote_leader = yes\n\t}}\n}}\n"
    k = f"rus_congress.{n}"
    L[f"{k}.t"] = f"Съезд {PART[p][1]}"
    L[f"{k}.d"] = (f"Перед выборами делегаты {PART[p][0]} съехались на съезд. Нынешний кандидат партии — §H[RUS_Get_{p}_leader]§![RUS_Get_{p}_term_note].\\n\\n"
                   "Съезд может снова выдвинуть его или назвать нового кандидата на пост председателя правительства. "
                   "Если партия победит на выборах, кандидат возглавит правительство.")
    cev += f"country_event = {{\n\tid = {k}\n\ttitle = {k}.t\n\tdesc = {k}.d\n\tpicture = GFX_report_event_gathering_protest\n\tis_triggered_only = yes\n"
    cev += f"\toption = {{\n\t\tname = {k}.a\n\t\tai_chance = {{ base = 70 modifier = {{ factor = 0 has_country_flag = rus_{p}_term_limited }} }}\n\t\tadd_political_power = 10\n\t}}\n"
    L[f"{k}.a"] = f"Оставить кандидатом [RUS_Get_{p}_leader]"
    for j in range(1, N):
        o = f"{k}.c{j}"
        cev += (f"\toption = {{\n\t\tname = {o}\n\t\ttrigger = {{\n\t\t\tcheck_variable = {{ rus_{p}_leader < {j} }}\n\t\t\tcheck_variable = {{ rus_{p}_leader > {j - 4} }}\n\t\t}}\n"
                f"\t\tai_chance = {{ base = 10 }}\n\t\trus_{p}_choose_{j} = yes\n\t}}\n")
        L[o] = f"Выдвинуть: {pool[j][1]}"
    cev += "}\n\n"
wr("events/RUS_congress.txt", cev)
se = rd("common/scripted_effects/RUS_scripted_effects.txt")
se = re.sub(r"\n############################################################\n# Съезды партий: выбор кандидата \(генерируется tools/pathrules.py\)\n.*?# Конец съездов\n", "\n", se, flags=re.S)
se = se.rstrip("\n") + "\n" + eff + "# Конец съездов\n"
wr("common/scripted_effects/RUS_scripted_effects.txt", se)
# съезды — в начале кампании (перед первыми выборами — после ухода Милюкова, в марте 1937)
cs = rd("events/RUS_campaign_start.txt")
if "rus_congress.1" not in cs:
    inj = f"\t\tif = {{\n\t\t\tlimit = {{ {rule('RUS_party_congresses', 'ON')} }}\n\t\t\tif = {{\n\t\t\t\tlimit = {{ has_country_flag = rus_first_election_done }}\n"
    inj += "".join(f"\t\t\t\tcountry_event = {{ id = rus_congress.{n} days = {3 * n} }}\n" for n in range(1, 5))
    inj += "\t\t\t}\n\t\t\telse = {\n" + "".join(f"\t\t\t\tcountry_event = {{ id = rus_congress.{n} days = {100 + 3 * n} }}\n" for n in range(1, 5)) + "\t\t\t}\n\t\t}\n"
    cs = rep(cs, "\t\tset_country_flag = rus_campaign_started\n", "\t\tset_country_flag = rus_campaign_started\n" + inj)
    wr("events/RUS_campaign_start.txt", cs)

# запуск внеочередных выборов (первые — июнь 1938)
oa = rd("common/on_actions/RUS_on_actions.txt")
if "rus_extra_elections.1" not in oa:
    oa = rep(oa, "\t\t\t\tcountry_event = { id = rus_ai.1 days = 2 }\n",
             "\t\t\t\tcountry_event = { id = rus_ai.1 days = 2 }\n\t\t\t\tcountry_event = { id = rus_extra_elections.1 days = 882 } # 1 июня 1938\n")
    wr("common/on_actions/RUS_on_actions.txt", oa)
wr("events/RUS_extra_elections.txt", ev)

def esc(v): return v.replace('"', "'")
for lang in ("russian", "english"):
    wr(f"localisation/{lang}/rus_pathrules_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{esc(v)}"\n' for k, v in L.items()), bom=True)
print("pathrules: rules", len(RULES), "loc", len(L))
