"""Земельный закон как настоящее голосование в Думе и Госсовете (события rus_land.*).
Запуск: python3 -I tools/land.py democratic_russia"""
import sys, os, re
M = sys.argv[1]
def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

DP = f"{M}/common/decisions/RUS_decisions.txt"
s = open(DP, encoding="utf-8").read()
m = re.search(r"\n\trus_law_land_reform = \{.*?\n\t\}\n", s, re.S)
assert m
s = s[:m.start()] + """
	rus_law_land_reform = {
		icon = generic_political_discourse
		cost = 50
		days_re_enable = 90
		visible = {
			rus_parliament_active = yes
			has_idea = rus_unfinished_land_reform
		}
		complete_effect = {
			custom_effect_tooltip = rus_land_vote_tt
			if = {
				limit = {
					check_variable = { rus_gov_duma > 225 }
					check_variable = { rus_gov_gos > 75 }
				}
				country_event = { id = rus_land.1 hours = 6 }
			}
			else = {
				country_event = { id = rus_land.2 hours = 6 }
			}
		}
		ai_will_do = { factor = 1 }
	}
""" + s[m.end():]
open(DP, "w", encoding="utf-8").write(s)

ev = """add_namespace = rus_land

# Земельный закон принят
country_event = {
	id = rus_land.1
	title = rus_land.1.t
	desc = rus_land.1.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {
		name = rus_land.1.a
		remove_ideas = rus_unfinished_land_reform
		add_stability = 0.05
		add_popularity = { ideology = democratic popularity = 0.03 }
		add_popularity = { ideology = communism popularity = -0.03 }
		add_to_variable = { rus_kadet_share = -0.05 }
		add_to_variable = { rus_agrarian_share = 0.05 }
		clamp_variable = { var = rus_kadet_share min = 0.1 max = 0.9 }
		clamp_variable = { var = rus_agrarian_share min = 0.1 max = 0.9 }
	}
}

# Земельный закон провален
country_event = {
	id = rus_land.2
	title = rus_land.2.t
	desc = rus_land.2.d
	picture = GFX_report_event_generic_read_write
	is_triggered_only = yes
	option = {
		name = rus_land.2.a
		add_stability = -0.02
		add_popularity = { ideology = communism popularity = 0.01 }
	}
}
"""
w("events/RUS_land.txt", ev)
L = {
 "rus_land_vote_tt": "Законопроект будет поставлен на §Yголосование§!. Нужно больше §Y225§! голосов в Думе и больше §Y75§! в Госсовете (сейчас у коалиции §H[?rus_gov_duma|0]§! и §H[?rus_gov_gos|0]§!). Если закон провалится, внести его снова можно через §Y90 дней§!.",
 "rus_land.1.t": "Дума приняла земельный закон",
 "rus_land.1.d": "За законопроект проголосовали §G[?rus_gov_duma|0]§! депутатов Думы из 450 и §G[?rus_gov_gos|0]§! членов Госсовета из 150. Помещичьи земли сверх трудовой нормы переходят к крестьянам с выкупом за счёт казны. Земельные комитеты начинают работу по всей стране.",
 "rus_land.1.a": "Земля — тем, кто её обрабатывает!",
 "rus_land.2.t": "Земельный закон провален",
 "rus_land.2.d": "Коалиция не набрала большинства: за законопроект проголосовали лишь §R[?rus_gov_duma|0]§! депутатов Думы из 450 и §R[?rus_gov_gos|0]§! членов Госсовета из 150 (нужно больше 225 и 75). В деревне растёт недовольство.",
 "rus_land.2.a": "Придётся искать союзников в Думе.",
}
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_land_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("land ok")
