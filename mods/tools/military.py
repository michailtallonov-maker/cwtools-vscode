"""Генералы, адмиралы и советники РДФР.
- Деникин: фельдмаршал и главнокомандующий (начальник штаба армии) с собственной чертой, назначен со старта.
- Тухачевский — командир корпуса, не фельдмаршал.
- Бывшие советские командиры, правдоподобные в республиканской армии, и белые генералы.
- Советники: политические и экономические, теоретики, начальники штабов армии/флота/ВВС, высшее командование.
Пишет common/characters/RUS_military_characters.txt, дописывает роли существующим персонажам,
recruit_character в историю SOV и tools/military_portraits.json для portraits.py.
Запуск: python3 -I tools/military.py democratic_russia  (после leaders.py, до portraits.py)"""
import sys, os, re, json
M = sys.argv[1]
TOOLS = os.path.dirname(os.path.abspath(__file__))

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

MIL = [[95,100,85],[30,32,25]]; SEA = [[50,70,100],[15,20,35]]; NEU = [[110,105,95],[35,33,30]]; DEM = [[70,90,130],[25,30,45]]
GEN_SPECS = {}
def gen(cid, seed, body="uniform", hair="short", hair_col=(60,50,40), facial=(), old=False, cap=None, glasses=None, bg=None, col=None):
    sp = dict(seed=seed, bg=bg or (SEA if body == "navy" else MIL if body in ("uniform","cossack") else NEU),
              body=body, body_col=list(col or {"uniform":(95,100,78),"navy":(26,30,52),"cossack":(60,70,90),"suit":(45,45,55)}[body]),
              hair=hair, hair_col=list(hair_col), medals=body != "suit")
    if facial: sp["facial"] = list(facial); sp["facial_col"] = list(hair_col)
    if old: sp["old"] = True
    if cap: sp["cap"] = cap
    if glasses: sp["glasses"] = glasses
    if body == "suit": sp["tie"] = [90, 30, 35]
    if body == "navy": sp["tone"] = [170, 180, 200]
    GEN_SPECS[cid] = sp
    return f'"gfx/leaders/RUS/{cid}.dds"', f'"gfx/leaders/RUS/small/{cid}.dds"'

def V(large, small=None): return large, small

# ---------------- генералы ----------------
# (id, имя, роль, черты, навыки (skill, atk, def, plan, log), портрет (large, small), описание)
FM, CC, NL = "field_marshal", "corps_commander", "navy_leader"
UNITS = [
 # Республиканская армия из бывших красных командиров
 ("RUS_boris_shaposhnikov", "Борис Шапошников", FM, "career_officer skilled_staffer", (4,2,3,5,4), V("GFX_portrait_SOV_boris_shaposhnikov", "GFX_idea_boris_shaposhnikov")),
 ("RUS_alexander_yegorov", "Александр Егоров", FM, "career_officer", (3,3,3,3,3), V("GFX_portrait_SOV_aleksandr_yegorov", "GFX_idea_aleksandr_yegorov")),
 ("RUS_georgy_zhukov", "Георгий Жуков", CC, "harsh_leader cavalry_officer", (4,5,3,4,3), V("GFX_portrait_SOV_georgy_zhukov", "GFX_idea_georgy_zhukov")),
 ("RUS_konstantin_rokossovsky", "Константин Рокоссовский", CC, "cavalry_officer inspirational_leader", (4,4,4,3,3), V("GFX_portrait_SOV_konstantin_rokossovsky", "GFX_idea_konstantin_rokossovsky")),
 ("RUS_alexander_vasilevsky", "Александр Василевский", CC, "career_officer skilled_staffer", (4,3,3,5,3), V("GFX_portrait_SOV_aleksandr_vasilevsky", "GFX_idea_SOV_aleksandr_vasilevsky")),
 ("RUS_ivan_konev", "Иван Конев", CC, "infantry_officer", (3,4,3,2,2), V("GFX_portrait_SOV_ivan_konev", "GFX_idea_SOV_ivan_konev")),
 ("RUS_semyon_timoshenko", "Семён Тимошенко", CC, "cavalry_officer", (3,3,3,2,3), V("GFX_portrait_SOV_semyon_timoshenko", "GFX_idea_semyon_timoshenko")),
 ("RUS_leonid_govorov", "Леонид Говоров", CC, "trait_engineer", (3,2,4,3,3), V("GFX_portrait_SOV_leonid_govorov")),
 ("RUS_kirill_meretskov", "Кирилл Мерецков", CC, "career_officer", (3,3,3,3,2), V("GFX_portrait_SOV_kirill_meretskov")),
 ("RUS_nikolay_vatutin", "Николай Ватутин", CC, "career_officer", (3,3,2,4,2), V("GFX_portrait_SOV_nikolay_vatutin")),
 ("RUS_rodion_malinovsky", "Родион Малиновский", CC, "infantry_officer", (3,3,3,3,3), V("GFX_portrait_SOV_rodion_malinovsky")),
 ("RUS_semyon_budyonny", "Семён Будённый", CC, "cavalry_officer cavalry_leader", (2,3,1,1,2), V("GFX_portrait_SOV_semyon_budyonny")),
 ("RUS_ivan_chernyakhovsky", "Иван Черняховский", CC, "armor_officer", (2,3,2,2,2), V("GFX_portrait_SOV_ivan_chernyakhovsky")),
 ("RUS_pavel_rybalko", "Павел Рыбалко", CC, "armor_officer", (3,3,2,2,3), V("GFX_portrait_SOV_pavel_rybalko", "GFX_portrait_SOV_pavel_rybalko_small")),
 ("RUS_alexander_gorbatov", "Александр Горбатов", CC, "infantry_officer", (3,3,3,2,2), V("GFX_portrait_SOV_aleksandr_gorbatov")),
 ("RUS_dmitry_karbyshev", "Дмитрий Карбышев", CC, "trait_engineer", (3,1,5,3,3), gen("RUS_dmitry_karbyshev", 501, hair="receding", hair_col=(120,115,105), facial=["small_mustache"], glasses="round")),
 ("RUS_avgust_kork", "Август Корк", CC, "career_officer", (3,3,3,3,2), gen("RUS_avgust_kork", 502, hair="crew", hair_col=(150,120,80), facial=["small_mustache"])),
 # Белые генералы
 ("RUS_nikolai_yudenich", "Николай Юденич", FM, "old_guard defensive_doctrine", (3,2,4,3,3), gen("RUS_nikolai_yudenich", 511, hair="bald", hair_col=(200,200,195), facial=["big_mustache"], old=True)),
 ("RUS_alexander_kutepov", "Александр Кутепов", CC, "harsh_leader infantry_officer", (4,4,3,3,2), gen("RUS_alexander_kutepov", 512, hair="crew", hair_col=(40,32,28), facial=["short_beard","mustache"], cap="peaked")),
 ("RUS_evgeny_miller", "Евгений Миллер", CC, "career_officer", (3,2,3,3,3), gen("RUS_evgeny_miller", 513, hair="receding", hair_col=(170,165,160), facial=["mustache"], old=True)),
 ("RUS_mikhail_diterikhs", "Михаил Дитерихс", CC, "career_officer", (3,2,3,3,3), gen("RUS_mikhail_diterikhs", 514, hair="short", hair_col=(130,120,110), facial=["full_beard"], old=True)),
 ("RUS_yakov_slashchov", "Яков Слащёв", CC, "trait_reckless brilliant_strategist", (3,4,3,2,1), gen("RUS_yakov_slashchov", 515, hair="swept", hair_col=(45,35,28), cap="peaked")),
 ("RUS_vladimir_kappel", "Владимир Каппель", CC, "inspirational_leader", (3,4,3,3,2), gen("RUS_vladimir_kappel", 516, hair="short", hair_col=(80,60,40), facial=["short_beard","mustache"])),
 ("RUS_anton_turkul", "Антон Туркул", CC, "infantry_officer", (2,3,2,2,2), gen("RUS_anton_turkul", 517, hair="crew", hair_col=(35,30,28), cap="peaked")),
 ("RUS_andrey_shkuro", "Андрей Шкуро", CC, "cavalry_officer cavalry_leader", (2,3,1,2,2), V("GFX_portrait_SOV_andrey_shkuro", "GFX_idea_SOV_andrey_shkuro")),
 ("RUS_grigory_semyonov", "Григорий Семёнов", CC, "cavalry_officer", (2,3,2,1,2), V("GFX_portrait_SOV_grigory_semyonov", "GFX_idea_SOV_grigory_semyonov")),
 ("RUS_konstantin_nechayev", "Константин Нечаев", CC, "cavalry_officer", (2,3,2,2,2), V("GFX_portrait_SOV_konstantin_nechayev", "GFX_idea_SOV_konstantin_nechayev")),
 ("RUS_alexander_rodzyanko", "Александр Родзянко", CC, "cavalry_officer", (2,2,2,2,2), V("GFX_portrait_SOV_aleksandr_rodzyanko", "GFX_idea_SOV_aleksandr_rodzyanko")),
 # Флот
 ("RUS_mikhail_kedrov", "Михаил Кедров", NL, "old_guard_navy", (3,3,3,3,3), gen("RUS_mikhail_kedrov", 521, body="navy", hair="receding", hair_col=(140,130,120), facial=["mustache"], old=True)),
 ("RUS_ivan_isakov", "Иван Исаков", NL, "naval_lineage", (3,2,3,4,3), gen("RUS_ivan_isakov", 522, body="navy", hair="short", hair_col=(40,35,32), cap="peaked")),
 ("RUS_filipp_oktyabrsky", "Филипп Октябрьский", NL, "spotter", (2,2,2,2,2), V("GFX_portrait_SOV_filipp_oktyabrsky")),
 ("RUS_arseny_golovko", "Арсений Головко", NL, "blockade_runner", (3,3,2,3,3), V("GFX_portrait_SOV_arseny_golovko", "GFX_idea_arseniy_golovko")),
 ("RUS_sergey_gorshkov", "Сергей Горшков", NL, "seawolf", (2,3,2,2,2), V("GFX_portrait_SOV_sergey_gorshkov", "GFX_idea_sergey_gorshkov")),
]

# ---------------- советники (только советник, без командной роли) ----------------
ADV_ONLY = [
 ("RUS_vyacheslav_tkachyov", "Вячеслав Ткачёв", V(None, "GFX_idea_SOV_vyacheslav_tkachyov")),
 ("RUS_alexander_seversky", "Александр Прокофьев-Северский", V(None, "GFX_idea_SOV_aleksandr_prokofyev_seversky")),
 ("RUS_alexander_novikov", "Александр Новиков", V(None, "GFX_idea_alexander_novikov")),
 ("RUS_sergey_khudyakov", "Сергей Худяков", V(None, "GFX_idea_sergei_khudyakov")),
 ("RUS_sergey_rudenko", "Сергей Руденко", V(None, "GFX_idea_sergei_rudenko")),
 ("RUS_alexander_golovanov", "Александр Голованов", V(None, "GFX_idea_alexander_golovanov")),
 ("RUS_nikolay_kuznetsov", "Николай Кузнецов", V(None, "GFX_idea_nikolay_kuznetsov")),
 ("RUS_alexander_svechin", "Александр Свечин", gen("RUS_alexander_svechin", 531, hair="receding", hair_col=(150,145,140), facial=["mustache"], old=True)),
 ("RUS_vladimir_triandafillov", "Владимир Триандафиллов", gen("RUS_vladimir_triandafillov", 532, hair="swept", hair_col=(35,30,28))),
 ("RUS_georgy_isserson", "Георгий Иссерсон", gen("RUS_georgy_isserson", 533, hair="short", hair_col=(45,38,32), glasses="round")),
 ("RUS_pavel_ryabushinsky", "Павел Рябушинский", gen("RUS_pavel_ryabushinsky", 541, body="suit", hair="receding", hair_col=(120,110,100), facial=["short_beard","mustache"], old=True)),
 ("RUS_alexei_putilov", "Алексей Путилов", gen("RUS_alexei_putilov", 542, body="suit", hair="bald", hair_col=(170,165,160), facial=["mustache"], old=True)),
 ("RUS_sergey_prokopovich", "Сергей Прокопович", gen("RUS_sergey_prokopovich", 543, body="suit", hair="short", hair_col=(150,150,145), facial=["full_beard"], glasses="pince", old=True)),
 ("RUS_vladimir_burtsev", "Владимир Бурцев", gen("RUS_vladimir_burtsev", 544, body="suit", hair="bushy", hair_col=(180,175,170), facial=["short_beard","mustache"], glasses="pince", old=True)),
 ("RUS_mikhail_tereshchenko", "Михаил Терещенко", gen("RUS_mikhail_tereshchenko", 545, body="suit", hair="swept", hair_col=(50,40,32))),
]

# ---------------- роли советников ----------------
# id -> [(слот, черта, цена, ledger)]
ADV = {
 # главнокомандующие
 "RUS_anton_denikin": [("army_chief", "rus_denikin_commander", 0, None)],
 "RUS_boris_shaposhnikov": [("army_chief", "army_chief_planning_2", 100, None)],
 "RUS_nikolai_golovin": [("army_chief", "army_chief_reform_2", 100, None)],
 "RUS_alexander_kutepov": [("army_chief", "army_chief_drill_2", 100, None)],
 "RUS_mikhail_tukhachevsky": [("army_chief", "army_chief_offensive_2", 100, None)],
 # начальники морского штаба
 "RUS_alexander_kolchak": [("navy_chief", "navy_chief_decisive_battle_2", 100, None)],
 "RUS_mikhail_kedrov": [("navy_chief", "navy_chief_reform_2", 100, None)],
 "RUS_nikolay_kuznetsov": [("navy_chief", "navy_chief_maneuver_2", 100, None)],
 # начальники ВВС
 "RUS_vyacheslav_tkachyov": [("air_chief", "air_chief_reform_2", 100, None)],
 "RUS_alexander_novikov": [("air_chief", "air_chief_ground_support_2", 100, None)],
 "RUS_sergey_khudyakov": [("air_chief", "air_chief_safety_2", 100, None)],
 # высшее командование
 "RUS_alexander_vasilevsky": [("high_command", "army_regrouping_2", 150, "army")],
 "RUS_konstantin_rokossovsky": [("high_command", "army_armored_2", 150, "army")],
 "RUS_ivan_konev": [("high_command", "army_infantry_2", 150, "army")],
 "RUS_semyon_budyonny": [("high_command", "army_cavalry_2", 150, "army")],
 "RUS_dmitry_karbyshev": [("high_command", "army_entrenchment_2", 150, "army")],
 "RUS_evgeny_miller": [("high_command", "army_logistics_2", 150, "army")],
 "RUS_arseny_golovko": [("high_command", "navy_fleet_logistics_2", 150, "navy")],
 "RUS_ivan_isakov": [("high_command", "navy_amphibious_assault_2", 150, "navy")],
 "RUS_sergey_rudenko": [("high_command", "air_close_air_support_2", 150, "air")],
 "RUS_alexander_golovanov": [("high_command", "air_strategic_bombing_2", 150, "air")],
 # теоретики
 "RUS_alexander_svechin": [("theorist", "military_theorist", 150, "army")],
 "RUS_vladimir_triandafillov": [("theorist", "mobile_warfare_expert", 150, "army")],
 "RUS_georgy_isserson": [("theorist", "grand_battle_plan_expert", 150, "army")],
 "RUS_alexander_nemitts": [("theorist", "naval_theorist", 150, "navy")],
 "RUS_alexander_seversky": [("theorist", "air_warfare_theorist", 150, "air")],
 # политические и экономические советники
 "RUS_nikolai_kondratiev": [("political_advisor", "economic_reformer", 150, None)],
 "RUS_alexander_chayanov": [("political_advisor", "compassionate_gentleman", 150, None)],
 "RUS_pyotr_struve": [("political_advisor", "democratic_reformer", 150, None)],
 "RUS_vladimir_nabokov": [("political_advisor", "silent_workhorse", 150, None)],
 "RUS_ivan_solonevich": [("political_advisor", "liberal_journalist", 150, None)],
 "RUS_pavel_ryabushinsky": [("political_advisor", "captain_of_industry", 150, None)],
 "RUS_alexei_putilov": [("political_advisor", "war_industrialist", 150, None)],
 "RUS_sergey_prokopovich": [("political_advisor", "armaments_organizer", 150, None)],
 "RUS_vladimir_burtsev": [("political_advisor", "head_of_intelligence", 150, None)],
 "RUS_mikhail_tereshchenko": [("political_advisor", "quartermaster_general", 150, None)],
 "RUS_pitirim_sorokin": [("political_advisor", "popular_figurehead", 150, None)],
}
# Врангель получает и роль фельдмаршала
EXTRA_ROLES = {
 "RUS_pyotr_wrangel": """		field_marshal = {
			traits = { cavalry_officer inspirational_leader }
			skill = 4
			attack_skill = 4
			defense_skill = 3
			planning_skill = 3
			logistics_skill = 3
		}
""",
}

def adv_block(cid, slot, trait, cost, ledger):
    s = f"\t\tadvisor = {{\n\t\t\tslot = {slot}\n\t\t\tidea_token = {cid}_{slot}\n"
    if ledger: s += f"\t\t\tledger = {ledger}\n"
    s += f"\t\t\tcost = {cost}\n\t\t\tallowed = {{ original_tag = SOV }}\n\t\t\ttraits = {{ {trait} }}\n\t\t\tai_will_do = {{ base = 1 }}\n\t\t}}\n"
    return s

def portraits(large, small, kinds):
    s = "\t\tportraits = {\n"
    for k in kinds:
        s += f"\t\t\t{k} = {{\n"
        if large: s += f"\t\t\t\tlarge = {large}\n"
        if small: s += f"\t\t\t\tsmall = {small}\n"
        s += "\t\t\t}\n"
    return s + "\t\t}\n"

L = {}
out = "characters = {\n"
recruit = []
for cid, name, role, traits, (sk, a, d, p, l), (lg, sm) in UNITS:
    L[cid] = name
    kind = "navy" if role == NL else "army"
    out += f"\t{cid} = {{\n\t\tname = {cid}\n" + portraits(lg, sm, [kind])
    if role == NL:
        out += f"\t\tnavy_leader = {{\n\t\t\ttraits = {{ {traits} }}\n\t\t\tskill = {sk}\n\t\t\tattack_skill = {a}\n\t\t\tdefense_skill = {d}\n\t\t\tmaneuvering_skill = {p}\n\t\t\tcoordination_skill = {l}\n\t\t}}\n"
    else:
        out += f"\t\t{role} = {{\n\t\t\ttraits = {{ {traits} }}\n\t\t\tskill = {sk}\n\t\t\tattack_skill = {a}\n\t\t\tdefense_skill = {d}\n\t\t\tplanning_skill = {p}\n\t\t\tlogistics_skill = {l}\n\t\t}}\n"
    for r in ADV.get(cid, []): out += adv_block(cid, *r)
    out += "\t}\n"
    recruit.append(cid)
for cid, name, (lg, sm) in ADV_ONLY:
    L[cid] = name
    out += f"\t{cid} = {{\n\t\tname = {cid}\n" + portraits(lg, sm, ["civilian"])
    for r in ADV[cid]: out += adv_block(cid, *r)
    out += "\t}\n"
    recruit.append(cid)
out += "}\n"
w("common/characters/RUS_military_characters.txt", out)

# ---------------- правка существующих персонажей ----------------
CF = f"{M}/common/characters/RUS_characters.txt"
ch = open(CF, encoding="utf-8").read()
ch = re.sub(r"\t\t# --- роли \(military\.py\) ---\n.*?\t\t# --- конец ролей ---\n", "", ch, flags=re.S)
def block_span(s, cid):
    m = re.search(r"\n\t" + cid + r" = \{", s)
    assert m, cid
    depth, j = 0, m.end() - 1
    while True:
        if s[j] == "{": depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0: return m.start() + 1, j
        j += 1
existing = set(re.findall(r"^\t(RUS_\w+) = \{", ch, re.M))
for cid in list(ADV) + list(EXTRA_ROLES):
    if cid not in existing: continue
    a, b = block_span(ch, cid)
    add = "".join(adv_block(cid, *r) for r in ADV.get(cid, [])) + EXTRA_ROLES.get(cid, "")
    b0 = ch.rfind("\n", 0, b) + 1
    ch = ch[:b0] + "\t\t# --- роли (military.py) ---\n" + add + "\t\t# --- конец ролей ---\n" + ch[b0:]
# Тухачевский — командир корпуса
a, b = block_span(ch, "RUS_mikhail_tukhachevsky")
blk = ch[a:b].replace("field_marshal = {", "corps_commander = {")
ch = ch[:a] + blk + ch[b:]
# ванильные портреты военных
VP = {"RUS_anton_denikin": ("GFX_portrait_SOV_anton_denikin", "GFX_idea_SOV_anton_denikin"),
      "RUS_mikhail_tukhachevsky": ("GFX_portrait_SOV_mikhail_tukhachevsky", "GFX_idea_mikhail_tukhachevsky"),
      "RUS_pyotr_krasnov": ("GFX_portrait_SOV_pyotr_krasnov", "GFX_idea_SOV_pyotr_krasnov")}
for cid, (lg, sm) in VP.items():
    a, b = block_span(ch, cid)
    blk = re.sub(r'large = "gfx/leaders/RUS/' + cid + r'\.dds"', f"large = {lg}", ch[a:b])
    blk = re.sub(r'small = "gfx/leaders/RUS/small/' + cid + r'\.dds"', f"small = {sm}", blk)
    ch = ch[:a] + blk + ch[b:]
open(CF, "w", encoding="utf-8").write(ch)

# ---------------- черта Деникина ----------------
w("common/country_leader/RUS_advisor_traits.txt", """leader_traits = {
	rus_denikin_commander = {
		sprite = 7
		random = no
		army_attack_factor = 0.05
		army_defence_factor = 0.05
		army_org_factor = 0.05
		experience_gain_army = 0.30
		command_cap_increase = 20
		ai_will_do = { factor = 1 }
	}
}
""")
L["rus_denikin_commander"] = "Верховный главнокомандующий"
L["rus_denikin_commander_desc"] = "Ветеран Ледяного похода и освободитель Москвы. Армия верит ему."

# ---------------- история ----------------
HF = f"{M}/history/countries/SOV - Soviet union.txt"
h = open(HF, encoding="utf-8").read()
h = re.sub(r"\n# --- Военные кадры \(military\.py\) ---.*?# --- конец военных кадров ---\n", "\n", h, flags=re.S)
blk = "\n# --- Военные кадры (military.py) ---\n" + "".join(f"recruit_character = {c}\n" for c in recruit)
blk += "recruit_character = RUS_anton_denikin\nactivate_advisor = RUS_anton_denikin_army_chief\n# --- конец военных кадров ---\n"
anchor = "recruit_character = RUS_alexander_nemitts\n"
assert anchor in h
h = h.replace(anchor, anchor + blk, 1)
open(HF, "w", encoding="utf-8").write(h)

# ---------------- локализация и портреты ----------------
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_military_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
# запасные портреты для тех, у кого ванильный портрет из дополнения No Step Back (без него — пусто);
# tools/kr_portraits.py делает два варианта персонажа: с дополнением — ванильный, без — этот
gen("RUS_pavel_rybalko", 801, cap="peaked", hair_col=(70,55,40))
gen("RUS_filipp_oktyabrsky", 802, body="navy", cap="peaked", hair_col=(60,50,45))
gen("RUS_sergey_gorshkov", 803, body="navy", hair="swept", hair_col=(45,35,30))
gen("RUS_alexander_seversky", 804, body="suit", hair="swept", hair_col=(40,35,30), facial=["small_mustache"])
gen("RUS_sergey_khudyakov", 805, hair="short", hair_col=(60,50,40))
gen("RUS_alexander_golovanov", 806, hair="swept", hair_col=(50,40,30))
gen("RUS_alexander_novikov", 807, hair="short", hair_col=(55,45,35))
gen("RUS_sergey_rudenko", 808, hair="swept", hair_col=(45,38,30))
gen("RUS_nikolay_kuznetsov", 809, body="navy", hair="short", hair_col=(50,40,32))
json.dump(GEN_SPECS, open(f"{TOOLS}/military_portraits.json", "w"), ensure_ascii=False, indent=1)
print("military: units", len(UNITS), "advisors-only", len(ADV_ONLY), "advisor roles", sum(len(v) for v in ADV.values()), "generated portraits", len(GEN_SPECS))
