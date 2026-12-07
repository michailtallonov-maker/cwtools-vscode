# Предвыборные кампании: общероссийские и в автономиях. Действуют только до ближайших выборов.
import sys, re
M = sys.argv[1]
SE = f"{M}/common/scripted_effects/RUS_scripted_effects.txt"
ST = f"{M}/common/scripted_triggers/RUS_scripted_triggers.txt"
PARTIES = ["kadets","esers","agrarians","patriots"]
PN = {"kadets":"Кадеты","esers":"Правые эсеры","agrarians":"Аграрная партия","patriots":"ВПС"}
PGEN = {"kadets":"Кадетов","esers":"правых эсеров","agrarians":"Аграрной партии","patriots":"ВПС"}
IDEO = {"kadets":"democratic","esers":"democratic","agrarians":"neutrality","patriots":"neutrality"}
MAXC = 3
L = {}

# --- триггер сезона кампании: 1 декабря — 1 июня перед плановыми выборами ---
st = open(ST, encoding="utf-8").read()
st = re.sub(r"\n# Сезон предвыборной кампании.*?\n# Конец сезона\n", "\n", st, flags=re.S)
ors = "\n".join(f"\t\t\t\t\tAND = {{ date > {y-1}.12.1 date < {y}.6.2 }}" for y in range(1937, 1966, 4))
st = st.rstrip("\n") + f"""

# Сезон предвыборной кампании (генерируется tools/campaigns.py)
rus_campaign_season = {{
	custom_trigger_tooltip = {{
		tooltip = rus_campaign_season_tt
		OR = {{
			has_country_flag = rus_postwar_election_scheduled
			AND = {{
				NOT = {{ has_country_flag = rus_elections_postponed }}
				OR = {{
{ors}
				}}
			}}
		}}
	}}
}}
# Конец сезона
"""
open(ST, "w", encoding="utf-8").write(st)

# --- эффекты ---
se = open(SE, encoding="utf-8").read()
# временный учёт кампаний при подсчёте Думы
if "rus_camp_dem" not in se:
    se = se.replace("""	set_temp_variable = { rus_dem_seats = rus_dem }""", """	# предвыборные кампании: ±2% голосов между демократами и нейтралами за каждую кампанию
	set_temp_variable = { rus_camp_dem = rus_camp_kadets }
	add_to_temp_variable = { rus_camp_dem = rus_camp_esers }
	subtract_from_temp_variable = { rus_camp_dem = rus_camp_agrarians }
	subtract_from_temp_variable = { rus_camp_dem = rus_camp_patriots }
	multiply_temp_variable = { rus_camp_dem = 0.02 }
	multiply_temp_variable = { rus_camp_dem = rus_tot }
	add_to_temp_variable = { rus_dem = rus_camp_dem }
	clamp_temp_variable = { var = rus_dem min = 0 max = rus_tot }
	# и ±4% доли внутри идеологии
	set_temp_variable = { rus_ks = rus_camp_kadets }
	subtract_from_temp_variable = { rus_ks = rus_camp_esers }
	multiply_temp_variable = { rus_ks = 0.04 }
	add_to_temp_variable = { rus_ks = rus_kadet_share }
	clamp_temp_variable = { var = rus_ks min = 0.1 max = 0.9 }
	set_temp_variable = { rus_as = rus_camp_agrarians }
	subtract_from_temp_variable = { rus_as = rus_camp_patriots }
	multiply_temp_variable = { rus_as = 0.04 }
	add_to_temp_variable = { rus_as = rus_agrarian_share }
	clamp_temp_variable = { var = rus_as min = 0.1 max = 0.9 }

	set_temp_variable = { rus_dem_seats = rus_dem }""")
    se = se.replace("multiply_variable = { rus_duma_kadets = rus_kadet_share }", "multiply_variable = { rus_duma_kadets = rus_ks }")
    se = se.replace("multiply_variable = { rus_duma_agrarians = rus_agrarian_share }", "multiply_variable = { rus_duma_agrarians = rus_as }")
se = re.sub(r"\n# Кампании \(генерируется[^)]*\).*?# Конец кампаний\n", "\n", se, flags=re.S)
reset = "rus_campaign_reset = {\n\trus_campaign_events_reset = yes\n" + "".join(f"\tset_variable = {{ rus_camp_{p} = 0 }}\n" for p in PARTIES) + "}\n"
se = se.rstrip("\n") + "\n\n# Кампании (генерируется tools/campaigns.py)\n" + reset + "# Конец кампаний\n"
if "rus_campaign_reset = yes" not in se:
    se = se.replace("\trus_regions_init = yes\n", "\trus_regions_init = yes\n\trus_campaign_reset = yes\n", 1)
open(SE, "w", encoding="utf-8").write(se)

# сброс после общероссийских выборов
ep = f"{M}/events/RUS_elections.txt"
e = open(ep, encoding="utf-8").read()
if "rus_campaign_reset = yes" not in e:
    e = e.replace("\t\trus_leaders_post_election = yes\n", "\t\trus_leaders_post_election = yes\n\t\trus_campaign_reset = yes\n", 1)
open(ep, "w", encoding="utf-8").write(e)

# --- убрать старые «Поддержать кампанию» из парламентских решений ---
dp = f"{M}/common/decisions/RUS_decisions.txt"
d = open(dp, encoding="utf-8").read()
d = re.sub(r"\n\trus_campaign_\w+ = \{\n.*?\n\t\}\n", "\n", d, flags=re.S)
open(dp, "w", encoding="utf-8").write(d)

# --- новые решения ---
dec = ["rus_parliament_category = {"]
for p in PARTIES:
    dec.append(f"""	rus_campaign_{p} = {{
		icon = generic_political_rally
		cost = 30
		days_re_enable = 14
		visible = {{ rus_campaign_season = yes }}
		available = {{
			rus_campaign_season = yes
			custom_trigger_tooltip = {{
				tooltip = rus_campaign_limit_tt
				check_variable = {{ rus_camp_{p} < {MAXC} }}
			}}
		}}
		complete_effect = {{
			add_to_variable = {{ rus_camp_{p} = 1 }}
			custom_effect_tooltip = rus_campaign_{p}_tt
		}}
		ai_will_do = {{
			factor = 0
			modifier = {{ add = 1 has_country_flag = rus_ruling_{p} }}
			modifier = {{ add = 0.5 has_country_flag = rus_coal_{p} }}
		}}
	}}""")
    L[f"rus_campaign_{p}"] = f"Предвыборная кампания: {PN[p]}"
    L[f"rus_campaign_{p}_desc"] = f"Митинги, газеты и агитаторы {PGEN[p]} по всей стране."
    L[f"rus_campaign_{p}_tt"] = (f"На §Yближайших§! общероссийских выборах: доля {PGEN[p]} внутри своего лагеря §G+4%§!, "
                                 f"{'демократы' if IDEO[p]=='democratic' else 'нейтралы'} получают §G+2%§! голосов. Кампания: §Y[?rus_camp_{p}|0]§!/{MAXC}.")
dec.append("}\n")
open(f"{M}/common/decisions/RUS_campaign_decisions.txt", "w", encoding="utf-8").write("\n".join(dec))

L["rus_campaign_season_tt"] = "Идёт предвыборная кампания (с §Y1 декабря§! до выборов §Y1 июня§!)"
L["rus_campaign_limit_tt"] = f"Не более §Y{MAXC}§! кампаний одной партии перед выборами"
L["RUS_campaign_season_on"] = "§Gидёт§! — выборы 1 июня"
L["RUS_campaign_season_off"] = "§Yначнётся 1 декабря перед выборами§!"
sl = """defined_text = {
	name = RUS_CampaignSeason
	text = {
		trigger = { rus_campaign_season = yes }
		localization_key = RUS_campaign_season_on
	}
	text = {
		localization_key = RUS_campaign_season_off
	}
}
"""
open(f"{M}/common/scripted_localisation/RUS_campaign_scripted_localisation.txt", "w", encoding="utf-8").write(sl)
for lang in ("russian","english"):
    with open(f"{M}/localisation/{lang}/rus_campaign_l_{lang}.yml","w",encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k,v in L.items(): f.write(f' {k}:0 "{v}"\n')
print("ok")
