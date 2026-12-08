#!/usr/bin/env python3
"""Гражданская война: национальные территории, претензии на автономии, национализация и полная аннексия.

* На старте игры все штаты России помечаются флагом rus_sov_start_state.
* В начале войны трёх сторон Республика, Советская Россия и Российское государство получают
  национальные территории (core) на всех стартовых штатах России, кроме земель автономий
  (Украина, Беларусь, Кавказ, Алаш-Орда, Туркестан, Бухара) — на них все три получают претензии.
* Решение «Национализация: <штат>» (50 дней): штат автономии, который держит сторона, становится
  её национальным; пока решение идёт — ТНП +10% и стабильность −10%.
* Победа над стороной гражданской войны (окончание мирной конференции) — полная аннексия,
  без остатков и марионеток.

Запуск после foreign_focus.py:  python3 -I tools/cwcores.py democratic_russia
"""
import sys, os

M = sys.argv[1]

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

SEP = ["UKR", "BLR", "GEO", "ARM", "AZR", "KAZ", "UZB", "BUK"]
AUT = "OR = { " + " ".join(f"is_core_of = {t}" for t in SEP) + " }"
SEPTAG = "OR = { " + " ".join(f"original_tag = {t}" for t in SEP) + " }"
SIDES = """		rus_is_russian_gov = yes
		original_tag = FER"""

w("common/scripted_triggers/RUS_cw_cores_triggers.txt", f"""# Генерируется tools/cwcores.py
# Штат — земля национальной автономии
rus_autonomy_state = {{
	{AUT}
}}
# Сторона гражданской войны, которая может аннексировать побеждённых
rus_cw_side_country = {{
	OR = {{
{SIDES}
	}}
}}
# Побеждённый, которого аннексируют целиком: русские стороны и восставшие окраины
rus_cw_annexable = {{
	OR = {{
{SIDES}
		{SEPTAG}
	}}
}}
""")

def cores(tgt, t="\t\t"):
    return (f"{t}if = {{\n{t}\tlimit = {{ rus_autonomy_state = yes }}\n{t}\tadd_claim_by = {tgt}\n{t}}}\n"
            f"{t}else = {{\n{t}\tadd_core_of = {tgt}\n{t}}}\n")

w("common/scripted_effects/RUS_cw_cores_effects.txt", f"""# Генерируется tools/cwcores.py
# В начале войны трёх сторон: национальные земли и претензии для Республики, красных и Российского государства
rus_cw_cores_and_claims = {{
	every_state = {{
		limit = {{ has_state_flag = rus_sov_start_state }}
{cores("SOV")}		if = {{
			limit = {{ event_target:rus_red_state = {{ exists = yes }} }}
{cores("event_target:rus_red_state", chr(9)*3)}		}}
		if = {{
			limit = {{ country_exists = RSG }}
{cores("RSG", chr(9)*3)}		}}
	}}
}}
""")

w("common/on_actions/RUS_cw_cores_on_actions.txt", """# Генерируется tools/cwcores.py
on_actions = {
	on_startup = {
		effect = {
			every_state = {
				limit = { is_owned_by = SOV }
				set_state_flag = rus_sov_start_state
			}
		}
	}
	# ROOT — победитель, FROM — побеждённый: сторону гражданской войны аннексируют целиком
	on_peaceconference_ended = {
		effect = {
			if = {
				limit = {
					has_global_flag = rus_civil_war_happened
					rus_cw_side_country = yes
					FROM = {
						exists = yes
						rus_cw_annexable = yes
						NOT = { tag = ROOT }
					}
				}
				annex_country = { target = FROM transfer_troops = no }
			}
		}
	}
}
""")

w("common/decisions/categories/RUS_nationalization_category.txt", """# Генерируется tools/cwcores.py
rus_nationalization_category = {
	icon = generic_nationalism
	allowed = { OR = { original_tag = SOV original_tag = RSG } }
	visible = {
		has_global_flag = rus_civil_war_happened
		rus_is_russian_gov = yes
	}
	priority = 90
}
""")

w("common/decisions/RUS_nationalization_decisions.txt", """# Генерируется tools/cwcores.py
rus_nationalization_category = {
	rus_cw_nationalize_state = {
		icon = generic_nationalism
		cost = 50
		state_target = yes
		target_trigger = {
			FROM = {
				has_state_flag = rus_sov_start_state
				is_owned_by = ROOT
				is_fully_controlled_by = ROOT
				NOT = { is_core_of = ROOT }
			}
		}
		available = {
			custom_trigger_tooltip = {
				tooltip = rus_cw_nationalize_one_tt
				NOT = { has_country_flag = rus_nationalizing }
			}
		}
		days_remove = 50
		complete_effect = {
			set_country_flag = rus_nationalizing
			custom_effect_tooltip = rus_cw_nationalize_tt
		}
		modifier = {
			consumer_goods_factor = 0.10
			stability_factor = -0.10
		}
		remove_effect = {
			clr_country_flag = rus_nationalizing
			FROM = {
				add_core_of = ROOT
				remove_claim_by = ROOT
			}
		}
		ai_will_do = {
			factor = 5
			modifier = { factor = 0 has_stability < 0.35 }
		}
	}
}
""")

L = {
    "rus_nationalization_category": "Национализация окраин",
    "rus_nationalization_category_desc": "Земли бывших автономий, которые мы держим, можно объявить исконно российскими. Это дорого обходится казне и раздражает население.",
    "rus_cw_nationalize_state": "Национализация: [FROM.GetName]",
    "rus_cw_nationalize_state_desc": "Губерния переходит под прямое управление: местные советы распускаются, назначаются наши губернаторы.",
    "rus_cw_nationalize_tt": "Через §Y50 дней§! штат станет нашей §Yнациональной территорией§!. Пока идёт национализация: товары народного потребления §R+10%§!, стабильность §R−10%§!.",
    "rus_cw_nationalize_one_tt": "Одновременно можно национализировать только §Yодин§! штат",
}
for lang in ("russian", "english"):
    w(f"localisation/{lang}/rus_cw_cores_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("cwcores: ok")
