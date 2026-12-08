#!/usr/bin/env python3
"""Добровольцы во второй гражданской войне: помогают только своим.

Фашисты шлют добровольцев только фашистам (Российскому государству), коммунисты — только коммунистам
(Советской России), демократии — не фашистам и не коммунистам. Нейтралы — кому угодно.
ИИ это запрещают стратегии send_volunteers_desire; если добровольцев всё же отправили (ИИ или игрок),
через день их отзывают (on_send_volunteers → событие rus_volunteers.1 → recall_volunteers_from).

Запуск после pathrules.py:  python3 -I tools/volunteers.py democratic_russia
"""
import sys, os

M = sys.argv[1]

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

CW = "has_global_flag = rus_civil_war_happened\n\t\tNOT = { has_global_flag = rus_cw_over }"

w("common/scripted_triggers/RUS_volunteers_triggers.txt", """# Генерируется tools/volunteers.py
# Сторона второй гражданской войны (Республика, Советская Россия, Российское государство, Дальний Восток)
rus_cw_side = {
	OR = {
		original_tag = SOV
		original_tag = RSG
		original_tag = FER
	}
	has_global_flag = rus_civil_war_happened
	NOT = { has_global_flag = rus_cw_over }
}

# Скоуп — получатель, ROOT — отправитель: идеологии несовместимы
rus_volunteers_forbidden_from_root = {
	rus_cw_side = yes
	OR = {
		AND = {
			ROOT = { has_government = fascism }
			NOT = { has_government = fascism }
		}
		AND = {
			ROOT = { has_government = communism }
			NOT = { has_government = communism }
		}
		AND = {
			ROOT = { has_government = democratic }
			OR = {
				has_government = fascism
				has_government = communism
			}
		}
	}
}
""")

w("common/on_actions/RUS_volunteers_on_actions.txt", """# Генерируется tools/volunteers.py
on_actions = {
	# ROOT — отправитель, FROM — получатель
	on_send_volunteers = {
		effect = {
			if = {
				limit = { FROM = { rus_volunteers_forbidden_from_root = yes } }
				country_event = { id = rus_volunteers.1 days = 1 }
			}
		}
	}
}
""")

w("events/RUS_volunteers.txt", """# Генерируется tools/volunteers.py
add_namespace = rus_volunteers

# Отзыв добровольцев, отправленных идеологическим противникам (скоуп — отправитель)
country_event = {
	id = rus_volunteers.1
	hidden = yes
	is_triggered_only = yes
	immediate = {
		every_country = {
			limit = { rus_volunteers_forbidden_from_root = yes }
			ROOT = { recall_volunteers_from = PREV }
		}
		if = {
			limit = { is_ai = no }
			country_event = { id = rus_volunteers.2 }
		}
		# повторная проверка — для тех, кто ещё был в пути
		if = {
			limit = { NOT = { has_country_flag = rus_volunteers_rechecked } }
			set_country_flag = { flag = rus_volunteers_rechecked days = 10 }
			country_event = { id = rus_volunteers.1 days = 7 }
		}
	}
}

country_event = {
	id = rus_volunteers.2
	title = rus_volunteers.2.t
	desc = rus_volunteers.2.d
	picture = GFX_report_event_generic_military_parade
	is_triggered_only = yes
	option = { name = rus_volunteers.2.a }
}
""")

def strat(name, ide, prefs):
    s = f"""{name} = {{
	allowed = {{ always = yes }}
	enable = {{
		has_government = {ide}
		{CW}
	}}
	abort_when_not_enabled = yes
"""
    for tag, v in prefs:
        s += f"\tai_strategy = {{\n\t\ttype = send_volunteers_desire\n\t\tid = {tag}\n\t\tvalue = {v}\n\t}}\n"
        if v < 0:
            s += f"\tai_strategy = {{\n\t\ttype = send_lend_lease_desire\n\t\tid = {tag}\n\t\tvalue = {v}\n\t}}\n"
    return s + "}\n\n"

w("common/ai_strategy/RUS_volunteers.txt", "# Генерируется tools/volunteers.py\n"
  + strat("RUS_fascists_help_rsg", "fascism", [("SOV", -1000), ("FER", -1000), ("RSG", 300)])
  + strat("RUS_communists_help_reds", "communism", [("SOV", -1000), ("RSG", -1000)])
  + strat("RUS_democracies_shun_rsg", "democratic", [("RSG", -1000)]))

L = {
    "rus_volunteers.2.t": "Добровольцы отозваны",
    "rus_volunteers.2.d": "Наши добровольцы не станут сражаться за режим, чуждый нашим идеалам. В русской смуте фашисты помогают только Российскому государству, коммунисты — только Советской России, а демократии — не тем и не другим. Отряд возвращается домой.",
    "rus_volunteers.2.a": "Жаль.",
}
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_volunteers_l_{lang}.yml",
      f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("volunteers: ok")
