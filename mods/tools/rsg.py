#!/usr/bin/env python3
"""Отдельный тег RSG «Российское государство» (Национальный Союз).

Во второй гражданской войне чёрные — не второе восстание (второй start_civil_war
в HoI4 не срабатывает), а отдельная страна: SOV передаёт ей юг (часть Украины,
Кавказ, Поволжье до Казани), и RSG объявляет войну России и Советской России.

Запуск последним в цепочке: python3 tools/rsg.py democratic_russia
"""
import sys, os, re

M = sys.argv[1]
def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

# --- тег, страна, цвет ---
w("common/country_tags/RUS_rsg_tags.txt", '# Российское государство (Национальный Союз) — появляется во второй гражданской войне\nRSG = "countries/RSG.txt"\n')
w("common/countries/RSG.txt", "graphical_culture = eastern_european_gfx\ngraphical_culture_2d = eastern_european_2d\n\ncolor = { 82 50 24 }\n")
CP = f"{M}/common/countries/colors.txt"
c = open(CP, encoding="utf-8-sig").read()
c = re.sub(r"\n# --- РДФР: Российское государство ---\nRSG = \{[^}]*\}[^}]*\}\n", "\n", c)
c = c.rstrip() + "\n\n# --- РДФР: Российское государство ---\nRSG = {\n\tcolor = rgb { 82 50 24 }\n\tcolor_ui = rgb { 142 90 54 }\n}\n"
open(CP, "w", encoding="utf-8").write(c)

w("history/countries/RSG - Russian State.txt", """# Российское государство: на старте не существует, получает штаты в «Последнем конце»
capital = 218 # Ростов-на-Дону

set_research_slots = 3
set_stability = 0.60
set_war_support = 0.80
set_convoys = 10

set_politics = {
	ruling_party = fascism
	last_election = "1932.1.1"
	election_frequency = 48
	elections_allowed = no
}
set_popularities = {
	fascism = 70
	neutrality = 20
	democratic = 5
	communism = 5
}
""")

# --- локализация ---
L = {}
for ide, n in (("", "Российское государство"), ("_fascism", "Российское государство"),
               ("_neutrality", "Российское государство"), ("_democratic", "Российское государство"),
               ("_communism", "Российское государство")):
    L["RSG" + ide] = n; L["RSG" + ide + "_DEF"] = n; L["RSG" + ide + "_ADJ"] = "российский"
for ide, (n, ln) in {"fascism": ("Национальный Союз", "Всероссийский Национальный Союз"),
                     "neutrality": ("Монархисты", "Союз русского народа"),
                     "democratic": ("Октябристы", "Союз 17 октября"),
                     "communism": ("Подполье", "Левое подполье")}.items():
    L[f"RSG_{ide}_party"] = n; L[f"RSG_{ide}_party_long"] = ln
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_rsg_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)

# --- скриптовый триггер «русское правительство» ---
ST = f"{M}/common/scripted_triggers/RUS_scripted_triggers.txt"
t = open(ST, encoding="utf-8-sig").read()
t = re.sub(r"\n# Любое из русских правительств[^\n]*\nrus_is_russian_gov = \{.*?\n\}\n", "\n", t, flags=re.S)
t = t.rstrip() + "\n\n# Любое из русских правительств (РДФР, Советская Россия, Российское государство)\nrus_is_russian_gov = {\n\tOR = {\n\t\toriginal_tag = SOV\n\t\toriginal_tag = RSG\n\t}\n}\n"
open(ST, "w", encoding="utf-8").write(t)

# --- allowed: идеи, персонажи, решения доступны и RSG ---
OLD, NEW = "allowed = { original_tag = SOV }", "allowed = { OR = { original_tag = SOV original_tag = RSG } }"
n = 0
for root, _, files in os.walk(f"{M}/common"):
    for f in files:
        if not f.endswith(".txt"): continue
        p = os.path.join(root, f); s = open(p, encoding="utf-8-sig").read()
        if OLD in s:
            n += s.count(OLD); open(p, "w", encoding="utf-8").write(s.replace(OLD, NEW))
print("rsg: tag RSG, allowed widened:", n)

# национальные восстания — и в землях Российского государства
EP = f"{M}/events/RUS_civil_war.txt"
e = open(EP, encoding="utf-8-sig").read()
e = e.replace("limit = { original_tag = SOV }\n\t\t\trus_national_uprisings = yes", "limit = { rus_is_russian_gov = yes }\n\t\t\trus_national_uprisings = yes")
open(EP, "w", encoding="utf-8").write(e)

# уборка: генераторы, вырезающие и вставляющие блоки, оставляют растущие пустые строки
for root, _, files in os.walk(M):
    for f in files:
        if not f.endswith(".txt"): continue
        p = os.path.join(root, f); raw = open(p, "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf"); s = raw.decode("utf-8-sig")
        s2 = re.sub(r"\n{4,}", "\n\n\n", s)
        if s2 != s: open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(s2)
