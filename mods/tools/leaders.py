# Генератор механики кандидатов партий: персонажи, эффекты, скриптовая локализация, локализация, портреты.
import sys, os, re
M = sys.argv[1]
SE = f"{M}/common/scripted_effects/RUS_scripted_effects.txt"

# party: (ideology_subtype, [(id, name, trait, portrait_spec)])
DEM=((70,90,130),(25,30,45)); NEU=((110,105,95),(35,33,30)); MIL=((95,100,85),(30,32,25))
POOLS = {
 "kadets": ("liberalism", [
   ("RUS_pavel_milyukov", "Павел Милюков", "rus_founding_father", None),
   ("RUS_vladimir_nabokov", "Владимир Набоков", "rus_jurist", dict(bg=DEM, body="suit", body_col=(40,40,50), hair="swept", hair_col=(60,50,40), facial=["mustache"], facial_col=(70,55,45))),
   ("RUS_pyotr_struve", "Пётр Струве", "rus_scholar", dict(bg=DEM, body="suit", body_col=(50,45,45), hair="receding", hair_col=(200,190,170), facial=["full_beard","mustache"], facial_col=(210,200,180), glasses="round", old=True)),
   ("RUS_vasily_maklakov", "Василий Маклаков", "rus_jurist", dict(bg=DEM, body="suit", body_col=(35,35,45), hair="bald", hair_col=(180,175,165), facial=["mustache"], facial_col=(190,185,175), old=True)),
   ("RUS_ariadna_tyrkova", "Ариадна Тыркова-Вильямс", "rus_publicist", dict(bg=DEM, body="dress", body_col=(45,40,55), hair="bun", hair_col=(185,180,175), female=True, old=True)),
   ("RUS_andrei_shingarev", "Андрей Шингарёв", "rus_economist", dict(bg=DEM, body="suit", body_col=(55,50,45), hair="short", hair_col=(80,70,60), facial=["short_beard","mustache"], facial_col=(90,80,70), glasses="pince")),
   ("RUS_georgy_vernadsky", "Георгий Вернадский", "rus_scholar", dict(bg=DEM, body="suit", body_col=(40,45,55), hair="short", hair_col=(70,60,50), facial=["small_mustache"], facial_col=(70,60,50), glasses="round")),
 ]),
 "esers": ("socialism", [
   ("RUS_alexander_kerensky", "Александр Керенский", "rus_orator", None),
   ("RUS_viktor_chernov", "Виктор Чернов", "rus_populist", dict(bg=DEM, body="suit", body_col=(60,50,40), hair="bushy", hair_col=(170,165,160), facial=["short_beard","mustache"], facial_col=(180,175,170), old=True, tie=(150,20,20))),
   ("RUS_nikolai_avksentiev", "Николай Авксентьев", "rus_orator", dict(bg=DEM, body="suit", body_col=(45,45,50), hair="swept", hair_col=(90,80,70), facial=["mustache","goatee"], facial_col=(100,90,80))),
   ("RUS_pitirim_sorokin", "Питирим Сорокин", "rus_scholar", dict(bg=DEM, body="suit", body_col=(50,55,60), hair="swept", hair_col=(40,35,30), tie=(150,20,20))),
   ("RUS_vladimir_zenzinov", "Владимир Зензинов", "rus_populist", dict(bg=DEM, body="suit", body_col=(55,50,50), hair="receding", hair_col=(120,110,100), facial=["mustache"], facial_col=(120,110,100), glasses="round")),
   ("RUS_mark_vishnyak", "Марк Вишняк", "rus_jurist", dict(bg=DEM, body="suit", body_col=(40,40,45), hair="short", hair_col=(50,45,40), facial=["small_mustache"], facial_col=(50,45,40), glasses="round")),
 ]),
 "agrarians": ("moderatism", [
   ("RUS_sergey_maslov", "Сергей Маслов", "rus_agrarian_reformer", None),
   ("RUS_alexander_chayanov", "Александр Чаянов", "rus_economist", dict(bg=NEU, body="suit", body_col=(70,60,45), hair="short", hair_col=(60,50,40), facial=["mustache"], facial_col=(60,50,40), glasses="round", tie=(40,80,40))),
   ("RUS_nikolai_kondratiev", "Николай Кондратьев", "rus_economist", dict(bg=NEU, body="suit", body_col=(55,55,50), hair="swept", hair_col=(45,40,35), tie=(40,80,40))),
   ("RUS_alexander_chelintsev", "Александр Челинцев", "rus_agrarian_reformer", dict(bg=NEU, body="suit", body_col=(75,65,50), hair="receding", hair_col=(100,90,80), facial=["short_beard","mustache"], facial_col=(110,100,90))),
   ("RUS_nikolai_makarov", "Николай Макаров", "rus_agrarian_reformer", dict(bg=NEU, body="suit", body_col=(60,55,45), hair="receding", hair_col=(130,120,110), facial=["mustache"], facial_col=(130,120,110))),
 ]),
 "patriots": ("oligarchism", [
   ("RUS_vasily_shulgin", "Василий Шульгин", "rus_patriot", None),
   ("RUS_pyotr_wrangel", "Пётр Врангель", "rus_white_general", dict(bg=MIL, body="cossack", body_col=(40,40,40), hair="short", hair_col=(60,55,50), facial=["small_mustache"], facial_col=(60,55,50), cap="papakha")),
   ("RUS_ivan_ilyin", "Иван Ильин", "rus_philosopher", dict(bg=NEU, body="suit", body_col=(30,30,35), hair="swept", hair_col=(130,120,110), facial=["goatee","mustache"], facial_col=(140,130,120), glasses="pince")),
   ("RUS_anton_kartashev", "Антон Карташёв", "rus_philosopher", dict(bg=NEU, body="suit", body_col=(30,30,30), hair="bald", hair_col=(180,175,170), facial=["full_beard","mustache"], facial_col=(190,185,180), old=True)),
   ("RUS_ivan_solonevich", "Иван Солоневич", "rus_populist", dict(bg=NEU, body="suit", body_col=(50,45,40), hair="crew", hair_col=(140,120,90), facial=["mustache"], facial_col=(150,130,100))),
 ]),
}
TRAITS = {
 "rus_jurist": ("Правовед", "stability_factor = 0.05\n\t\tpolitical_power_gain = 0.05"),
 "rus_scholar": ("Учёный", "research_speed_factor = 0.03\n\t\tstability_factor = 0.02"),
 "rus_publicist": ("Публицист", "political_power_gain = 0.10\n\t\tdemocratic_drift = 0.02"),
 "rus_economist": ("Экономист", "consumer_goods_factor = -0.03\n\t\tproduction_speed_buildings_factor = 0.05"),
 "rus_populist": ("Народник", "political_power_gain = 0.10\n\t\tstability_factor = 0.03"),
 "rus_white_general": ("Белый генерал", "army_org_factor = 0.05\n\t\twar_support_factor = 0.08"),
 "rus_philosopher": ("Философ-государственник", "stability_factor = 0.05\n\t\tneutrality_drift = 0.02"),
}
PNAME = {"kadets":"Кадеты","esers":"Правые эсеры","agrarians":"Аграрная партия","patriots":"Всероссийский Патриотический Союз"}

# ---------- персонажи ----------
ch = open(f"{M}/common/characters/RUS_characters.txt", encoding="utf-8").read()
ch = re.sub(r"\n\t### Кандидаты партий \(генерируется\) ###.*?### Конец кандидатов ###\n", "\n", ch, flags=re.S)
new = ["\n\t### Кандидаты партий (генерируется) ###"]
for p,(ide,pool) in POOLS.items():
    for cid,name,trait,spec in pool:
        if spec is None: continue
        new.append(f"""	{cid} = {{
		name = {cid}
		portraits = {{
			civilian = {{
				large = "gfx/leaders/RUS/{cid}.dds"
				small = "gfx/leaders/RUS/small/{cid}.dds"
			}}
		}}
		country_leader = {{
			ideology = {ide}
			expire = "1965.1.1.1"
			id = -1
			traits = {{ {trait} }}
		}}
	}}""")
new.append("\t### Конец кандидатов ###\n")
i = ch.rindex("}")
ch = ch[:i].rstrip("\n") + "\n" + "\n".join(new) + "}\n"
open(f"{M}/common/characters/RUS_characters.txt","w",encoding="utf-8").write(ch)

# ---------- трейты ----------
tf = f"{M}/common/country_leader/RUS_traits.txt"
t = open(tf, encoding="utf-8").read()
for k,(n,mods) in TRAITS.items():
    if f"\t{k} = {{" not in t:
        i = t.rindex("}")
        t = t[:i] + f"\t{k} = {{\n\t\trandom = no\n\t\t{mods}\n\t}}\n" + t[i:]
open(tf,"w",encoding="utf-8").write(t)

# ---------- история: найм ----------
hf = f"{M}/history/countries/SOV - Soviet union.txt"
h = open(hf, encoding="utf-8").read()
for p,(ide,pool) in POOLS.items():
    for cid,_,_,_ in pool:
        if f"recruit_character = {cid}\n" not in h:
            h = h.replace("recruit_character = RUS_konstantin_rodzaevsky\n", f"recruit_character = {cid}\nrecruit_character = RUS_konstantin_rodzaevsky\n")
open(hf,"w",encoding="utf-8").write(h)

# ---------- эффекты ----------
se = open(SE, encoding="utf-8").read()
se = re.sub(r"\n############################################################\n# Кандидаты партий \(генерируется[^)]*\).*?# Конец кандидатов\n", "\n", se, flags=re.S)
out = ["\n############################################################\n# Кандидаты партий (генерируется tools/leaders.py)\n############################################################"]
for p,(ide,pool) in POOLS.items():
    n = len(pool)
    # повысить текущего лидера партии
    s = f"rus_{p}_promote_leader = {{\n"
    for i,(cid,_,_,_) in enumerate(pool):
        kw = "if" if i==0 else "else_if"
        s += f"\t{kw} = {{\n\t\tlimit = {{ check_variable = {{ rus_{p}_leader = {i} }} }}\n\t\tpromote_character = {cid}\n\t}}\n"
    s += "}\n"
    # уйти в отставку: следующий кандидат
    s += f"rus_{p}_next_leader = {{\n"
    # последний кандидат не уходит в отставку: иначе партии некого назначить
    for i,(cid,_,_,_) in enumerate(pool[:-1]):
        kw = "if" if i==0 else "else_if"
        s += f"\t{kw} = {{\n\t\tlimit = {{ check_variable = {{ rus_{p}_leader = {i} }} }}\n\t\tif = {{ limit = {{ has_character = {cid} }} retire_character = {cid} }}\n\t}}\n"
    s += f"\tif = {{\n\t\tlimit = {{ check_variable = {{ rus_{p}_leader < {n-1} }} }}\n\t\tadd_to_variable = {{ rus_{p}_leader = 1 }}\n\t}}\n"
    s += f"\tset_variable = {{ rus_{p}_terms = 0 }}\n"
    s += f"\tif = {{\n\t\tlimit = {{ has_country_flag = rus_ruling_{p} }}\n\t\trus_{p}_promote_leader = yes\n\t}}\n"
    s += "}\n"
    out.append(s)
pre = "rus_leaders_pre_election = {\n"
post = """rus_leaders_post_election = {
	# 1937: при поражении правых эсеров Керенский уходит в отставку (и, возможно, уезжает в США)
	if = {
		limit = {
			NOT = { has_country_flag = rus_first_election_done }
			NOT = { has_country_flag = rus_ruling_esers }
			check_variable = { rus_esers_leader = 0 }
		}
		country_event = { id = rus_leaders.2 days = 2 }
		if = {
			limit = { NOT = { has_country_flag = rus_prev_ruling_esers } }
			rus_esers_next_leader = yes
		}
	}
	# Победители выборов по срокам: 1937–1940, 1941–1944, 1945+
	if = {
		limit = { date < 1941.1.1 }
		if = { limit = { has_country_flag = rus_ruling_kadets } set_country_flag = rus_won_1937_kadets }
		if = { limit = { has_country_flag = rus_ruling_esers } set_country_flag = rus_won_1937_esers }
		if = { limit = { has_country_flag = rus_ruling_agrarians } set_country_flag = rus_won_1937_agrarians }
		if = { limit = { has_country_flag = rus_ruling_patriots } set_country_flag = rus_won_1937_patriots }
	}
	else_if = {
		limit = { date < 1945.1.1 }
		if = { limit = { has_country_flag = rus_ruling_kadets } set_country_flag = rus_won_1941_kadets }
		if = { limit = { has_country_flag = rus_ruling_esers } set_country_flag = rus_won_1941_esers }
		if = { limit = { has_country_flag = rus_ruling_agrarians } set_country_flag = rus_won_1941_agrarians }
		if = { limit = { has_country_flag = rus_ruling_patriots } set_country_flag = rus_won_1941_patriots }
	}
	else = {
		if = { limit = { has_country_flag = rus_ruling_kadets } set_country_flag = rus_won_1945_kadets }
		if = { limit = { has_country_flag = rus_ruling_esers } set_country_flag = rus_won_1945_esers }
		if = { limit = { has_country_flag = rus_ruling_agrarians } set_country_flag = rus_won_1945_agrarians }
		if = { limit = { has_country_flag = rus_ruling_patriots } set_country_flag = rus_won_1945_patriots }
	}
	# Кабинет победившей партии формируется сразу после объявления итогов
	if = { limit = { has_country_flag = rus_won_1937_kadets NOT = { has_completed_focus = RUS_K37_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_K37_cabinet }
	if = { limit = { has_country_flag = rus_won_1937_esers NOT = { has_completed_focus = RUS_E37_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_E37_cabinet }
	if = { limit = { has_country_flag = rus_won_1937_agrarians NOT = { has_completed_focus = RUS_A37_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_A37_cabinet }
	if = { limit = { has_country_flag = rus_won_1937_patriots NOT = { has_completed_focus = RUS_V37_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_V37_cabinet }
	if = { limit = { has_country_flag = rus_won_1941_kadets NOT = { has_completed_focus = RUS_K41_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_K41_cabinet }
	if = { limit = { has_country_flag = rus_won_1941_esers NOT = { has_completed_focus = RUS_E41_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_E41_cabinet }
	if = { limit = { has_country_flag = rus_won_1941_agrarians NOT = { has_completed_focus = RUS_A41_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_A41_cabinet }
	if = { limit = { has_country_flag = rus_won_1941_patriots NOT = { has_completed_focus = RUS_V41_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_V41_cabinet }
	if = { limit = { has_country_flag = rus_won_1945_kadets NOT = { has_completed_focus = RUS_K45_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_K45_cabinet }
	if = { limit = { has_country_flag = rus_won_1945_esers NOT = { has_completed_focus = RUS_E45_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_E45_cabinet }
	if = { limit = { has_country_flag = rus_won_1945_agrarians NOT = { has_completed_focus = RUS_A45_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_A45_cabinet }
	if = { limit = { has_country_flag = rus_won_1945_patriots NOT = { has_completed_focus = RUS_V45_cabinet } NOT = { has_country_flag = rus_second_civil_war } } complete_national_focus = RUS_V45_cabinet }
"""
for p in POOLS:
    pre += f"""	clr_country_flag = rus_{p}_term_limited
	clr_country_flag = rus_prev_ruling_{p}
	if = {{
		limit = {{ has_country_flag = rus_ruling_{p} }}
		set_country_flag = rus_prev_ruling_{p}
		if = {{
			limit = {{ check_variable = {{ rus_{p}_terms > 1 }} }}
			set_country_flag = rus_{p}_term_limited
			rus_{p}_next_leader = yes
		}}
	}}
"""
    post += f"""	if = {{
		limit = {{ has_country_flag = rus_prev_ruling_{p} has_country_flag = rus_ruling_{p} }}
		add_to_variable = {{ rus_{p}_terms = 1 }}
	}}
	else_if = {{
		limit = {{ has_country_flag = rus_prev_ruling_{p} NOT = {{ has_country_flag = rus_ruling_{p} }} }}
		rus_{p}_next_leader = yes
	}}
	else_if = {{
		limit = {{ has_country_flag = rus_ruling_{p} }}
		set_variable = {{ rus_{p}_terms = 1 }}
	}}
"""
post += """	set_country_flag = rus_first_election_done
}
"""
pre += "}\n"
out.append(pre); out.append(post)
init = "rus_leaders_init = {\n" + "".join(f"\tset_variable = {{ rus_{p}_leader = 0 }}\n\tset_variable = {{ rus_{p}_terms = 0 }}\n" for p in POOLS) + "\tset_variable = { rus_esers_terms = 1 }\n}\n"
out.append(init)
out.append("# Конец кандидатов\n")
se = se.rstrip("\n") + "\n" + "\n".join(out)
# take_power -> текущий лидер партии
for p,(ide,pool) in POOLS.items():
    se = se.replace(f"\tpromote_character = {pool[0][0]}\n}}", f"\trus_{p}_promote_leader = yes\n}}")
if "rus_leaders_init = yes" not in se:
    se = se.replace("\tset_country_flag = rus_ruling_kadets\n\tset_country_flag = rus_coal_kadets\n\tset_country_flag = rus_coal_esers\n\trus_calc_government = yes\n}",
                    "\tset_country_flag = rus_ruling_kadets\n\tset_country_flag = rus_coal_kadets\n\tset_country_flag = rus_coal_esers\n\trus_calc_government = yes\n\trus_leaders_init = yes\n}")
open(SE,"w",encoding="utf-8").write(se)

# ---------- скриптовая локализация ----------
os.makedirs(f"{M}/common/scripted_localisation", exist_ok=True)
sl = []
for p,(ide,pool) in POOLS.items():
    sl.append(f"defined_text = {{\n\tname = RUS_Get_{p}_leader")
    for i,(cid,_,_,_) in enumerate(pool):
        sl.append(f"\ttext = {{\n\t\ttrigger = {{ check_variable = {{ rus_{p}_leader = {i} }} }}\n\t\tlocalization_key = {cid}\n\t}}")
    sl.append("}\n")
    sl.append(f"defined_text = {{\n\tname = RUS_Get_{p}_term_note\n\ttext = {{\n\t\ttrigger = {{ has_country_flag = rus_{p}_term_limited }}\n\t\tlocalization_key = RUS_term_limited_note\n\t}}\n\ttext = {{\n\t\tlocalization_key = RUS_empty\n\t}}\n}}\n")
open(f"{M}/common/scripted_localisation/RUS_scripted_localisation.txt","w",encoding="utf-8").write("\n".join(sl))

# ---------- локализация (дописываем отдельный файл) ----------
L = {}
for p,(ide,pool) in POOLS.items():
    for cid,name,_,spec in pool:
        if spec: L[cid] = name
for k,(n,_) in TRAITS.items(): L[k] = n
L["RUS_term_limited_note"] = " §O(прежний лидер отслужил два срока подряд)§!"
L["RUS_empty"] = ""
L["rus_elections.0.t"] = "Выборы в Государственную Думу"
L["rus_elections.0.d"] = ("Россия идёт на выборы. Партии выдвинули своих кандидатов на пост председателя правительства:\\n\\n"
  " §YКадеты§!: §H[RUS_Get_kadets_leader]§![RUS_Get_kadets_term_note]\\n"
  " §YПравые эсеры§!: §H[RUS_Get_esers_leader]§![RUS_Get_esers_term_note]\\n"
  " §YАграрная партия§!: §H[RUS_Get_agrarians_leader]§![RUS_Get_agrarians_term_note]\\n"
  " §YВсероссийский Патриотический Союз§!: §H[RUS_Get_patriots_leader]§![RUS_Get_patriots_term_note]\\n\\n"
  "Глава правительства может занимать пост не более двух сроков подряд. Лидер правящей партии, проигравшей выборы, уходит в отставку.")
L["rus_elections.0.a"] = "Подсчитать голоса."
L["rus_leaders.1.t"] = "Милюков уходит в отставку"
L["rus_leaders.1.d"] = ("Патриарх русского либерализма Павел Николаевич Милюков объявил, что не будет участвовать в выборах 1937 года. «Республика построена, и строить её дальше должны молодые», — сказал он, слагая полномочия председателя партии. Кадеты выдвинули нового лидера — §H[RUS_Get_kadets_leader]§!.")
L["rus_leaders.1.a"] = "Спасибо за всё, Павел Николаевич."
L["rus_leaders.2.t"] = "Керенский уходит в отставку"
L["rus_leaders.2.d"] = ("После поражения правых эсеров на выборах президент Александр Фёдорович Керенский сложил с себя руководство партией и объявил об уходе из политики. Новым лидером эсеров стал §H[RUS_Get_esers_leader]§!.")
L["rus_leaders.2.a"] = "Эпоха Керенского закончилась."
L["rus_leaders.3.t"] = "Керенский уезжает в Америку"
L["rus_leaders.3.d"] = ("После поражения правых эсеров на выборах президент Александр Фёдорович Керенский ушёл в отставку и, приняв приглашение американских университетов, уехал в Соединённые Штаты читать лекции о русской революции. Новым лидером эсеров стал §H[RUS_Get_esers_leader]§!.")
L["rus_leaders.3.a"] = "Счастливого пути."
L["rus_leaders.4.t"] = "Керенский в Нью-Йорке"
L["rus_leaders.4.d"] = "Бывший глава Временного правительства России Александр Керенский прибыл в Нью-Йорк. Он будет читать лекции в американских университетах и писать мемуары."
L["rus_leaders.4.a"] = "Добро пожаловать в Америку."
L["RUS_party_leaders_desc"] = ("§YЛидеры партий§!:\\n Кадеты — [RUS_Get_kadets_leader]\\n Правые эсеры — [RUS_Get_esers_leader]\\n"
  " Аграрная партия — [RUS_Get_agrarians_leader]\\n ВПС — [RUS_Get_patriots_leader]\\n\\n")
for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_leaders_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')

# ---------- спецификации портретов ----------
specs = {}
seed = 100
for p,(ide,pool) in POOLS.items():
    for cid,_,_,spec in pool:
        if spec: seed += 1; specs[cid] = dict(spec, seed=seed)
import json; json.dump(specs, open(sys.argv[2],"w"))
print("ok", sum(len(v[1]) for v in POOLS.values()))
