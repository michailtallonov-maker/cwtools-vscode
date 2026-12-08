#!/usr/bin/env python3
"""Иностранные фокусы, связанные с Россией (СССР), — под реальность мода: Россия — демократическая РДФР.

Берёт ванильные деревья фокусов (кроме soviet.txt), находит фокусы, где упоминается СССР (тег SOV),
и переписывает в мод только эти файлы:
  * все такие фокусы недоступны, пока в России идёт гражданская война (победитель не определён);
  * «идейные» фокусы (Коминтерн, искать поддержку Советов, следовать курсу Москвы, просоветское
    правительство…) требуют, чтобы правительство России разделяло идеологию страны;
  * фокусы сотрудничества (договоры, торговля, советники, поставки, «Сделка с дьяволом»…) требуют
    дружественной идеологии: та же, или обе страны — демократия/нейтралитет;
  * в фокусах сотрудничества рост популярности коммунизма заменён на рост популярности
    идеологии правительства России;
  * названия и описания: СССР → РДФР, «советский» → «российский», Москва → Петроград и т.п.

В копии ванильных файлов часть тегов SOV испорчена в SOU — здесь они возвращаются в SOV.

Запуск после volunteers.py:  python3 -I tools/foreign_focus.py democratic_russia <ванильная папка>
"""
import sys, os, re, glob

M, V = sys.argv[1], sys.argv[2]

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

HOST = re.compile(r"anti_comintern|antagonize|anti_soviet|anti_bolshevik|against_bolshevism|wrestle|free_asians|threat|"
                  r"stalinist_charade|subvert_soviet|defy_moscow|secure_the_soviet_border|against_trotskyism|war_with|"
                  r"strike_the_soviets|dismantle|intervene_in_the_ussr|embargo|break_relations|send_home|demand_corridor", re.I)
SAME = re.compile(r"comintern|comitern|cominterm|approach_the_soviets|seek_support_of_soviets|seek_support_from_ussr|soviet_guarantee|"
                  r"follow_the_soviet|loyalty_to_moscow|follow_moscow|toe_the_soviet|tow_the_stalinist|stalinist_doctrine|follow_the_stalinist|"
                  r"soviet_friendly_government|model_after_soviet|soviet_intervention|direct_intervention|further_soviet_integration|"
                  r"reaffirm_soviet|soviet_leadership|align_with_ussr|kurdish_socialist|belarus_ssr|join_the_chinese_soviet|two_soviets|"
                  r"appease_soviets|offer_military_basing|basing_rights_for_soviet", re.I)
COOP = re.compile(r"soviet|ussr|mutual_assistance|ROM_a_deal_with_the_devil|neutrality_pact|non_aggression|seek_help_from|"
                  r"subsidized_national_industrialization|military_advisors|"
                  r"molotov_ribbentrop|closer_ties_to_sov|ally_russia|funding_from_moscow|tehran_moscow_pact|supply_the_red_army", re.I)

OTHER = {"SPR_deal_with_the_devil", "BUL_foreign_aircraft_designers"}   # сделка с Германией, закупки у разных стран
def classify(fid):
    if fid in OTHER: return "other"
    if HOST.search(fid): return "host"
    if SAME.search(fid): return "same"
    if COOP.search(fid): return "coop"
    return "other"

def end_of(s, i):
    """i — позиция сразу после '{'; вернуть позицию после парной '}'"""
    d = 1
    while d:
        c = s[i]; d += (c == "{") - (c == "}"); i += 1
    return i

def top_block(t, key):
    """найти блок key = { ... } на верхнем уровне фокуса t (t начинается с 'focus = {')"""
    d = 0; i = 0
    while i < len(t):
        c = t[i]
        if c == "#":
            j = t.find("\n", i); i = len(t) if j < 0 else j; continue
        if c == "{": d += 1
        elif c == "}": d -= 1
        elif d == 1 and t.startswith(key, i) and (i == 0 or not (t[i-1].isalnum() or t[i-1] == "_")):
            m = re.match(re.escape(key) + r"\s*=\s*\{", t[i:])
            if m: return i, i + m.end(), end_of(t, i + m.end())
        i += 1
    return None

def gate(kind, direct):
    g = "\t\t\tcustom_trigger_tooltip = {\n\t\t\t\ttooltip = rus_ff_cw_tt\n\t\t\t\trus_ff_cw_ok = yes\n\t\t\t}\n"
    if kind in ("same", "coop"):
        trg = f"rus_ff_russia_{'same' if kind == 'same' else 'friend'}{'_sov' if direct else ''}"
        g += f"\t\t\tcustom_trigger_tooltip = {{\n\t\t\t\ttooltip = {trg}_tt\n\t\t\t\t{trg} = yes\n\t\t\t}}\n"
    return g

POP = re.compile(r"add_popularity\s*=\s*\{\s*ideology\s*=\s*communism\s+popularity\s*=\s*([-\d.]+)\s*\}")
def pop_repl(m):
    x = m.group(1)
    s = ""
    for k, ide in enumerate(("democratic", "neutrality", "fascism")):
        s += f"{'if' if k == 0 else 'else_if'} = {{ limit = {{ rus_ff_russia_is_{ide} = yes }} add_popularity = {{ ideology = {ide} popularity = {x} }} }}\n\t\t\t"
    return s + f"else = {{ add_popularity = {{ ideology = communism popularity = {x} }} }}"

stats = {"files": 0, "host": 0, "same": 0, "coop": 0, "other": 0}
IDS = []
for f in sorted(glob.glob(f"{V}/common/national_focus/*.txt")):
    fn = os.path.basename(f)
    if fn == "soviet.txt": continue
    s = re.sub(r"\bSOU\b", "SOV", open(f, encoding="utf-8-sig").read())
    out, pos, changed = [], 0, False
    for m in re.finditer(r"(?m)^[ \t]*(focus|shared_focus)\s*=\s*\{", s):
        if m.start() < pos: continue
        a, b = m.start(), end_of(s, m.end())
        t = s[a:b]
        tc = re.sub(r"#[^\n]*", "", t)
        if not re.search(r"\bSOV\b", tc):
            continue
        fid = re.search(r"\bid\s*=\s*([\w\-.]+)", tc).group(1)
        kind = classify(fid); stats[kind] += 1; IDS.append(fid)
        cr = top_block(t, "completion_reward")
        direct = bool(cr and re.search(r"(?<!original_tag = )\bSOV\b", re.sub(r"#[^\n]*", "", t[cr[1]:cr[2]])))
        if kind == "coop" and cr:
            body = POP.sub(pop_repl, t[cr[1]:cr[2]])
            t = t[:cr[1]] + body + t[cr[2]:]
        av = top_block(t, "available")
        if av:
            t = t[:av[1]] + "\n" + gate(kind, direct) + t[av[1]:]
        else:
            idm = re.search(r"\bid\s*=\s*[\w\-.]+[^\n]*\n", t)
            t = t[:idm.end()] + "\t\tavailable = {\n" + gate(kind, direct) + "\t\t}\n" + t[idm.end():]
        out.append(s[pos:a]); out.append(t); pos = b; changed = True
    if changed:
        out.append(s[pos:])
        w(f"common/national_focus/{fn}", "".join(out), bom=True)
        stats["files"] += 1

# ---------- триггеры ----------
SAMEI = "\n".join(f"\t\t\tAND = {{ has_government = {i} ROOT = {{ has_government = {i} }} }}" for i in ("democratic", "communism", "fascism", "neutrality"))
FRIENDI = SAMEI + "\n\t\t\tAND = {\n\t\t\t\tOR = { has_government = democratic has_government = neutrality }\n\t\t\t\tROOT = { OR = { has_government = democratic has_government = neutrality } }\n\t\t\t}"
T = """# Генерируется tools/foreign_focus.py — иностранные фокусы, связанные с Россией
# В России нет гражданской войны (или победитель уже определён)
rus_ff_cw_ok = {
	NOT = {
		AND = {
			has_global_flag = rus_civil_war_happened
			NOT = { has_global_flag = rus_cw_over }
		}
	}
}
"""
for name, body, sov in (("same", SAMEI, False), ("friend", FRIENDI, False), ("same_sov", SAMEI, True), ("friend_sov", FRIENDI, True)):
    scope = "SOV = {\n\t\texists = yes" if sov else "any_country = {\n\t\trus_is_russian_gov = yes"
    T += f"""rus_ff_russia_{name} = {{
	{scope}
		NOT = {{ has_war_with = ROOT }}
		OR = {{
{body}
		}}
	}}
}}
"""
for ide in ("democratic", "neutrality", "fascism", "communism"):
    T += f"rus_ff_russia_is_{ide} = {{\n\tany_country = {{\n\t\trus_is_russian_gov = yes\n\t\thas_government = {ide}\n\t}}\n}}\n"
w("common/scripted_triggers/RUS_foreign_focus_triggers.txt", T)

# ---------- локализация ----------
L = {
    "rus_ff_cw_tt": "В России §Yнет гражданской войны§! (или победитель уже определён)",
    "rus_ff_russia_same_tt": "Правительство России §Yразделяет нашу идеологию§! и не воюет с нами",
    "rus_ff_russia_same_sov_tt": "Россию возглавляет §YРеспублика (РДФР)§!, она §Yразделяет нашу идеологию§! и не воюет с нами",
    "rus_ff_russia_friend_tt": "Правительство России §Yидейно близко§! нам (та же идеология или обе страны — демократия/нейтралитет) и не воюет с нами",
    "rus_ff_russia_friend_sov_tt": "Россию возглавляет §YРеспублика (РДФР)§!, она §Yидейно близка§! нам (та же идеология или обе — демократия/нейтралитет) и не воюет с нами",
}
VL = {}
for f in glob.glob(f"{V}/localisation/russian/*focus*_l_russian.yml"):
    for m in re.finditer(r'(?m)^\s+([\w.\-]+):\d*\s+"(.*)"\s*$', open(f, encoding="utf-8-sig").read()):
        VL[m.group(1)] = re.sub(r"\bSOU\b", "SOV", m.group(2))
SKIP = {"CHI_join_the_chinese_soviet", "CHI_sea_join_the_chinese_soviet", "PRC_two_soviets_together", "SPR_against_trotskyism_and_stalinism"}
SUBS = [
    (r"Советск(ий|ого|ому|им|ом) Союз(|а|у|ом|е)\b", lambda m: {"": "Россия", "а": "России", "у": "России", "ом": "Россией", "е": "России"}[m.group(2)]),
    (r"СССР", "РДФР"),
    (r"\bСоветы\b", "Россия"), (r"\bСоветов\b", "России"), (r"\bСоветам\b", "России"), (r"\bСоветами\b", "Россией"), (r"\bСоветах\b", "России"),
    (r"Советск", "Российск"), (r"советск", "российск"),
    (r"Коминтерн(а|у|ом|е)?\b", lambda m: {None: "Красный Интернационал", "а": "Красного Интернационала", "у": "Красному Интернационалу", "ом": "Красным Интернационалом", "е": "Красном Интернационале"}[m.group(1)]),
    (r"Москв(а|ы|е|у|ой)\b", lambda m: {"а": "Петроград", "ы": "Петрограда", "е": "Петрограду", "у": "Петроград", "ой": "Петроградом"}[m.group(1)]),
    (r"сталинист", "троцкист"), (r"Сталинист", "Троцкист"), (r"сталинск", "троцкистск"), (r"Сталинск", "Троцкистск"),
    (r"Сталин(а|у|ым|е)?\b", lambda m: {None: "Троцкий", "а": "Троцкого", "у": "Троцкому", "ым": "Троцким", "е": "Троцком"}[m.group(1)]),
]
def ru(t):
    for a, b in SUBS: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)в Петрограду\b", "в Петрограде", t)
    return t
nloc = 0
for fid in IDS:
    if fid in SKIP: continue
    for k in (fid, fid + "_desc"):
        if k in VL:
            n = ru(VL[k])
            if n != VL[k]: L[k] = n; nloc += 1
L["ROM_a_deal_with_the_devil_desc"] = ("[SOV.GetNameDefCap] снова набирает силу, и с востока вот-вот зазвучат претензии на Бессарабию. "
    "Возможно, разумнее договориться с Петроградом и сблизиться с ним, чем ждать войны.")
def esc(v): return v.replace('"', "'")
for lang in ("russian", "english"):
    w(f"localisation/{lang}/replace/rus_foreign_focus_l_{lang}.yml",
      f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("foreign_focus:", stats, "loc", nloc)
