import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from army_data import step
from autonomies import REG as AREG, core_or
M = sys.argv[1]

def civ(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ free_building_slots = {{ building = industrial_complex size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = industrial_complex level = {n} instant_build = yes }}
			}}"""
def mil(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ free_building_slots = {{ building = arms_factory size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = arms_factory level = {n} instant_build = yes }}
			}}"""
def infra(n=2):
    return "\n\t\t\t".join([f"""random_owned_controlled_state = {{
				limit = {{ is_core_of = ROOT }}
				add_building_construction = {{ type = infrastructure level = 1 instant_build = yes }}
			}}"""]*n)
def tech(cat, name, bonus=0.5, uses=1):
    return f"add_tech_bonus = {{ name = {name} bonus = {bonus} uses = {uses} category = {cat} }}"

# Длительность фокусов (в неделях: 5 = 35 дней, 7 = 49, 10 = 70, 12 = 84)
COST = {
 # политика
 "RUS_legacy_of_february":5, "RUS_constituent_assembly":7, "RUS_shadows_of_october":7, "RUS_parliamentary_reform":7,
 "RUS_free_press":5, "RUS_elections_1937":3, "RUS_kadet_program":7, "RUS_eser_program":7, "RUS_federal_constitution":5,
 "RUS_land_to_peasants":10, "RUS_rights_of_nations":8, "RUS_petrograd_friendship":5, "RUS_free_peoples_union":7,
 "RUS_reform_csto":7, "RUS_join_allies":5, "RUS_csto_expansion":7,
 # путь кризиса: ~50 дней, сам переворот — 35
 "RUS_red_threat":7, "RUS_national_union_rises":7, "RUS_workers_soviets":7, "RUS_march_on_petrograd":7,
 "RUS_second_october":5, "RUS_national_putsch":5,
 "RUS_military_dictatorship":5, "RUS_order_and_unity":7, "RUS_reclaim_borderlands":7,
 # экономика
 "RUS_economic_program":5, "RUS_rebuild_railways":10, "RUS_civilian_industry":10, "RUS_foreign_concessions":7,
 "RUS_trans_siberian":12, "RUS_ural_industry":10, "RUS_donbass_coal":8, "RUS_baku_oil":7, "RUS_academy_of_sciences":10,
 "RUS_heavy_industry":10, "RUS_siberian_resources":8, "RUS_scientific_institutes":10, "RUS_development_plan":10, "RUS_economic_miracle":12,
 "RUS_federal_development_fund":5, "RUS_turkestan_cotton":8, "RUS_steppe_railway":8, "RUS_caucasus_highway":8,
 "RUS_belarus_melioration":7, "RUS_union_economy":7,
 # армия и авиация
 "RUS_army_reform":5, "RUS_military_service_law":5, "RUS_general_staff_academy":7, "RUS_rearmament":8, "RUS_federal_army":8, "RUS_general_staff":7,
 "RUS_new_rifles":7, "RUS_motorization":8, "RUS_officer_corps":7, "RUS_artillery_school":7, "RUS_supply_service":7,
 "RUS_land_doctrine":10, "RUS_armored_corps":10, "RUS_training_camps":7, "RUS_cossack_hosts":5, "RUS_mechanized_army":10,
 "RUS_army_of_the_republic":10,
 "RUS_air_force":7, "RUS_fighter_program":7, "RUS_sikorsky_bombers":8, "RUS_air_modernization":8, "RUS_aviation_industry":10,
 "RUS_air_force_of_the_republic":10,
 # флот
 "RUS_naval_ministry":5, "RUS_baltic_fleet":7, "RUS_black_sea_fleet":7, "RUS_pacific_fleet":7, "RUS_nikolaev_shipyards":10,
 "RUS_northern_fleet":8, "RUS_destroyer_program":7, "RUS_cruiser_program":8, "RUS_submarine_program":7, "RUS_dreadnought_revival":12,
 "RUS_naval_aviation":10, "RUS_makarov_legacy":8, "RUS_ocean_navy":12,
}

def F(id, icon, x, y, eff, pre=(), mx=(), avail=None, cost=10, bypass=None, filt="FOCUS_FILTER_POLITICAL", ai=None, allow=None):
    cost = COST.get(id, cost)
    s = f"\tfocus = {{\n\t\tid = {id}\n\t\ticon = {icon}\n\t\tx = {x}\n\t\ty = {y}\n\t\tcost = {cost}\n"
    for p in pre:
        if isinstance(p, tuple):
            s += "\t\tprerequisite = { " + " ".join(f"focus = {q}" for q in p) + " }\n"
        else:
            s += f"\t\tprerequisite = {{ focus = {p} }}\n"
    if mx:
        s += "\t\tmutually_exclusive = { " + " ".join(f"focus = {q}" for q in mx) + " }\n"
    if allow:
        s += f"\t\tallow_branch = {{\n\t\t\t{allow}\n\t\t}}\n"
    if avail:
        s += f"\t\tavailable = {{\n\t\t\t{avail}\n\t\t}}\n"
    if bypass:
        s += f"\t\tbypass = {{\n\t\t\t{bypass}\n\t\t}}\n"
    s += f"\t\tsearch_filters = {{ {filt} }}\n"
    if ai:
        s += f"\t\tai_will_do = {{ {ai} }}\n"
    s += f"\t\tcompletion_reward = {{\n\t\t\t{eff}\n\t\t}}\n\t}}\n\n"
    return s

POL, IND, ARMY, RES, AIR, NAV, ALLY, WAR = ("FOCUS_FILTER_POLITICAL","FOCUS_FILTER_INDUSTRY","FOCUS_FILTER_ARMY_XP","FOCUS_FILTER_RESEARCH","FOCUS_FILTER_AIR_XP","FOCUS_FILTER_NAVY_XP","FOCUS_FILTER_POLITICAL","FOCUS_FILTER_WAR_SUPPORT")
G = "GFX_goal_"
# Видимость веток (allow_branch пересчитывается эффектом mark_focus_tree_layout_dirty)
PEACE = "OR = { NOT = { has_completed_focus = RUS_shadows_of_october } has_completed_focus = RUS_return_to_normalcy }"
WARTIME = "has_completed_focus = RUS_defend_the_republic\n\t\t\tNOT = { has_completed_focus = RUS_return_to_normalcy }"
DEMOC = "NOT = { has_completed_focus = RUS_shadows_of_october }"
CRISIS = "NOT = { has_completed_focus = RUS_constituent_assembly }"
S = lambda f: step(f)
DIRTY = "\n\t\t\tmark_focus_tree_layout_dirty = yes"
main = []
a = main.append
# ---------------- Политика ----------------
a(F("RUS_legacy_of_february", G+"generic_political_pressure", 7, 0, "add_political_power = 120\n\t\t\tadd_stability = 0.03"))
a(F("RUS_constituent_assembly", G+"support_democracy", 4, 1, "add_popularity = { ideology = democratic popularity = 0.05 }\n\t\t\tadd_stability = 0.05"+DIRTY, pre=["RUS_legacy_of_february"], mx=["RUS_shadows_of_october"], ai="factor = 10 modifier = { factor = 0 has_country_flag = rus_ai_civil_war }", allow=DEMOC))
a(F("RUS_shadows_of_october", G+"generic_dangerous_deal", 11, 1, "add_stability = -0.05\n\t\t\tadd_war_support = 0.05"+DIRTY, pre=["RUS_legacy_of_february"], mx=["RUS_constituent_assembly"], ai="factor = 0 modifier = { add = 100 has_country_flag = rus_ai_civil_war }", allow=CRISIS))
# демократия
a(F("RUS_parliamentary_reform", G+"generic_political_pressure", 3, 2, "remove_ideas = rus_ministerial_leapfrog\n\t\t\tadd_political_power = 75\n\t\t\tcustom_effect_tooltip = RUS_parliamentary_reform_tt", pre=["RUS_constituent_assembly"]))
a(F("RUS_free_press", G+"generic_propaganda", 5, 2, "add_ideas = rus_free_press_idea", pre=["RUS_constituent_assembly"]))
a(F("RUS_elections_1937", G+"support_democracy", 4, 3, "add_stability = 0.05\n\t\t\tremove_ideas = rus_fragile_republic\n\t\t\tadd_popularity = { ideology = democratic popularity = 0.05 }", pre=["RUS_parliamentary_reform","RUS_free_press"],
    avail="has_country_flag = rus_elections_held"))
a(F("RUS_kadet_program", G+"generic_construct_civ_factory", 2, 4, "add_ideas = rus_kadet_reforms", pre=["RUS_elections_1937"], mx=["RUS_eser_program"],
    avail="OR = { has_country_flag = rus_ruling_kadets has_country_flag = rus_ruling_patriots }"))
a(F("RUS_eser_program", G+"generic_national_unity", 6, 4, "add_ideas = rus_eser_reforms", pre=["RUS_elections_1937"], mx=["RUS_kadet_program"],
    avail="OR = { has_country_flag = rus_ruling_esers has_country_flag = rus_ruling_agrarians }"))
a(F("RUS_federal_constitution", G+"generic_political_pressure", 2, 5, "add_political_power = 100\n\t\t\tadd_stability = 0.05", pre=["RUS_kadet_program"]))
a(F("RUS_land_to_peasants", G+"generic_construct_infrastructure", 6, 5, "remove_ideas = rus_unfinished_land_reform\n\t\t\tadd_stability = 0.05\n\t\t\tadd_popularity = { ideology = communism popularity = -0.04 }\n\t\t\tadd_manpower = 50000", pre=["RUS_eser_program"]))
a(F("RUS_rights_of_nations", G+"generic_national_unity", 4, 6, "remove_ideas = rus_restless_borderlands\n\t\t\tadd_ideas = rus_federal_state\n\t\t\tset_country_flag = rus_federal_law", pre=[("RUS_federal_constitution","RUS_land_to_peasants")]))
a(F("RUS_petrograd_friendship", G+"generic_alliance", 2, 7, """FIN = {
				add_opinion_modifier = { target = ROOT modifier = rus_petrograd_friendship }
				add_political_power = 50
			}
			add_opinion_modifier = { target = FIN modifier = rus_petrograd_friendship }
			if = {
				limit = { is_faction_leader = yes NOT = { is_in_faction_with = FIN } FIN = { is_in_faction = no } }
				FIN = { country_event = rus_alliance.1 }
			}""", pre=["RUS_rights_of_nations"], filt=ALLY))
a(F("RUS_free_peoples_union", G+"generic_major_alliance", 6, 7, "add_political_power = 100\n\t\t\tevery_country = {\n\t\t\t\tlimit = { is_in_faction_with = ROOT NOT = { tag = ROOT } }\n\t\t\t\tadd_opinion_modifier = { target = ROOT modifier = rus_csto_partner }\n\t\t\t}", pre=["RUS_rights_of_nations"], filt=ALLY))
a(F("RUS_reform_csto", G+"generic_major_alliance", 5, 8, """if = {
				limit = { is_faction_leader = no }
				create_faction_from_template = faction_template_rus_csto
			}
			else = {
				set_faction_name = RUS_faction_csto
			}
			set_country_flag = rus_csto
			add_political_power = 50""", pre=["RUS_free_peoples_union"], mx=["RUS_join_allies"], filt=ALLY, ai="factor = 1 modifier = { factor = 20 has_game_rule = { rule = RUS_ai_alliance option = CSTO } } modifier = { factor = 0 has_game_rule = { rule = RUS_ai_alliance option = ALLIES } }"))
a(F("RUS_join_allies", G+"generic_alliance", 7, 8, """if = {
				limit = { is_faction_leader = yes }
				dismantle_faction = yes
			}
			if = {
				limit = { ENG = { is_faction_leader = yes } }
				ENG = { add_to_faction = ROOT }
			}
			else_if = {
				limit = { FRA = { is_faction_leader = yes } }
				FRA = { add_to_faction = ROOT }
			}
			set_country_flag = rus_joined_allies
			add_war_support = 0.05""", pre=["RUS_free_peoples_union"], mx=["RUS_reform_csto"],
    avail="OR = { ENG = { is_faction_leader = yes } FRA = { is_faction_leader = yes } }\n\t\t\tNOT = { has_war_with = ENG }", filt=ALLY, ai="factor = 1 modifier = { factor = 20 has_game_rule = { rule = RUS_ai_alliance option = ALLIES } } modifier = { factor = 0 has_game_rule = { rule = RUS_ai_alliance option = CSTO } }"))
a(F("RUS_csto_expansion", G+"generic_more_territorial_claims", 5, 9, """every_country = {
				limit = {
					OR = { tag = FIN tag = EST tag = LAT tag = LIT tag = POL tag = MON tag = TAN tag = PER tag = TUR }
					is_in_faction = no
					NOT = { has_war_with = ROOT }
				}
				country_event = rus_alliance.1
			}""", pre=["RUS_reform_csto"], filt=ALLY))
# кризис
a(F("RUS_red_threat", G+"support_communism", 10, 2, "add_ideas = rus_red_agitation\n\t\t\tadd_popularity = { ideology = communism popularity = 0.10 }", pre=["RUS_shadows_of_october"], mx=["RUS_national_union_rises"], ai="factor = 1 modifier = { factor = 100 has_country_flag = rus_ai_red } modifier = { factor = 0 has_country_flag = rus_ai_black }"))
a(F("RUS_national_union_rises", G+"support_fascism", 12, 2, "add_ideas = rus_national_union_marches\n\t\t\tadd_popularity = { ideology = fascism popularity = 0.10 }", pre=["RUS_shadows_of_october"], mx=["RUS_red_threat"], ai="factor = 1 modifier = { factor = 100 has_country_flag = rus_ai_black } modifier = { factor = 0 has_country_flag = rus_ai_red }"))
a(F("RUS_workers_soviets", G+"support_communism", 10, 3, "add_popularity = { ideology = communism popularity = 0.10 }\n\t\t\tadd_stability = -0.05", pre=["RUS_red_threat"]))
a(F("RUS_march_on_petrograd", G+"support_fascism", 12, 3, "add_popularity = { ideology = fascism popularity = 0.10 }\n\t\t\tadd_stability = -0.05", pre=["RUS_national_union_rises"]))
a(F("RUS_second_october", G+"generic_occupy_states_ongoing_war", 10, 4, "country_event = rus_civilwar.1", pre=["RUS_workers_soviets"], cost=5, filt=WAR))
a(F("RUS_national_putsch", G+"generic_occupy_states_ongoing_war", 12, 4, "country_event = rus_civilwar.2", pre=["RUS_march_on_petrograd"], cost=5, filt=WAR))
# защита Республики
a(F("RUS_defend_the_republic", G+"generic_army_doctrines", 11, 5, "add_ideas = rus_defenders_of_the_republic\n\t\t\tadd_manpower = 100000"+DIRTY, pre=[("RUS_second_october","RUS_national_putsch")],
    avail="has_country_flag = rus_second_civil_war", cost=5, filt=WAR))
a(F("RUS_call_denikin", G+"generic_army_doctrines", 10, 6, """if = {
				limit = { NOT = { has_character = RUS_anton_denikin } }
				recruit_character = RUS_anton_denikin
			}
			army_experience = 25""", pre=["RUS_defend_the_republic"], cost=5, filt=ARMY))
a(F("RUS_arm_the_volunteers", G+"generic_small_arms", 12, 6, "add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 5000 producer = ROOT }\n\t\t\tadd_manpower = 75000", pre=["RUS_defend_the_republic"], cost=5, filt=ARMY))
a(F("RUS_total_mobilization", G+"generic_allies_build_infantry", 11, 7, "add_ideas = extensive_conscription\n\t\t\tadd_war_support = 0.10", pre=["RUS_call_denikin","RUS_arm_the_volunteers"], cost=5, filt=WAR))
a(F("RUS_military_dictatorship", G+"generic_political_pressure", 11, 8, "add_political_power = 150\n\t\t\tadd_stability = 0.10", pre=["RUS_total_mobilization"],
    avail="has_country_flag = rus_denikin_regime"))
a(F("RUS_order_and_unity", G+"generic_national_unity", 10, 9, "add_stability = 0.10\n\t\t\tadd_popularity = { ideology = neutrality popularity = 0.10 }", pre=["RUS_military_dictatorship"]))
a(F("RUS_reclaim_borderlands", G+"generic_more_territorial_claims", 12, 9, """every_country = {
				limit = {
					OR = { tag = UKR tag = BLR tag = GEO tag = ARM tag = AZR tag = KAZ tag = UZB }
					exists = yes
				}
				every_owned_state = {
					limit = { is_core_of = ROOT }
					add_claim_by = ROOT
				}
			}
			add_war_support = 0.10""", pre=["RUS_military_dictatorship"], filt=WAR))
# возврат к нормальной жизни после победы Республики
a(F("RUS_return_to_normalcy", G+"generic_national_unity", 11, 10, """remove_ideas = rus_defenders_of_the_republic
			remove_ideas = rus_cw_war_economy
			remove_ideas = rus_cw_victory_doctrine
			add_stability = 0.10
			add_political_power = 100
			custom_effect_tooltip = RUS_return_to_normalcy_tt"""+DIRTY, pre=[("RUS_order_and_unity","RUS_reclaim_borderlands")],
    avail="has_war = no"))
a(F("RUS_restore_elections", G+"support_democracy", 11, 11, """clr_country_flag = rus_denikin_regime
			remove_ideas = rus_denikin_regime
			drop_cosmetic_tag = yes
			set_country_flag = rus_elections_restored
			set_politics = { ruling_party = neutrality elections_allowed = yes }
			add_popularity = { ideology = democratic popularity = 0.15 }
			add_stability = -0.05
			country_event = { id = rus_elections.0 days = 30 }
			custom_effect_tooltip = RUS_restore_elections_tt"""+DIRTY, pre=["RUS_return_to_normalcy"]))
# кадетский путь к земельной реформе
a(F("RUS_land_redemption", G+"generic_construct_infrastructure", 0, 5, """remove_ideas = rus_unfinished_land_reform
			add_stability = 0.03
			add_political_power = -50
			add_popularity = { ideology = communism popularity = -0.02 }""", pre=["RUS_kadet_program"]))
# ---------------- Экономика гражданской войны (видна только во время войны) ----------------
a(F("RUS_CW_war_economy", G+"generic_production", 20, 0, "add_ideas = rus_cw_war_economy", filt=IND, cost=5, allow=WARTIME))
a(F("RUS_CW_requisitions", G+"generic_construct_infrastructure", 17, 1, "add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 3000 producer = ROOT }\n\t\t\tadd_manpower = 40000\n\t\t\tadd_stability = -0.03", pre=["RUS_CW_war_economy"], cost=5, filt=IND))
a(F("RUS_CW_war_industry_committees", G+"generic_construct_mil_factory", 20, 1, mil(2), pre=["RUS_CW_war_economy"], cost=5, filt=IND))
a(F("RUS_CW_allied_credits", G+"generic_trade", 23, 1, "add_political_power = 50\n\t\t\tadd_equipment_to_stockpile = { type = artillery_equipment_1 amount = 200 producer = ENG }\n\t\t\tadd_equipment_to_stockpile = { type = support_equipment_1 amount = 200 producer = FRA }", pre=["RUS_CW_war_economy"], cost=5, filt=IND))
a(F("RUS_CW_railway_troops", G+"generic_construct_infrastructure", 17, 2, infra(2)+"\n\t\t\t"+S("RUS_CW_railway_troops"), pre=["RUS_CW_requisitions"], cost=5, filt=IND))
a(F("RUS_CW_evacuate_factories", G+"generic_construct_mil_factory", 20, 2, mil(2), pre=["RUS_CW_war_industry_committees"], cost=5, filt=IND))
a(F("RUS_CW_foreign_arms", G+"generic_small_arms", 23, 2, "add_equipment_to_stockpile = { type = infantry_equipment_1 amount = 4000 producer = USA }\n\t\t\tadd_equipment_to_stockpile = { type = motorized_equipment_1 amount = 100 producer = USA }", pre=["RUS_CW_allied_credits"], cost=5, filt=IND))
a(F("RUS_CW_everything_for_front", G+"generic_production2", 20, 3, mil(3)+"\n\t\t\tadd_war_support = 0.10", pre=["RUS_CW_railway_troops","RUS_CW_evacuate_factories","RUS_CW_foreign_arms"], cost=5, filt=IND))
# ---------------- Армия гражданской войны ----------------
a(F("RUS_CW_army_council", G+"generic_army_doctrines", 30, 0, S("RUS_CW_army_council")+"\n\t\t\tarmy_experience = 25\n\t\t\tadd_command_power = 25", filt=ARMY, cost=5, allow=WARTIME))
a(F("RUS_CW_officer_mobilization", G+"generic_special_forces", 28, 1, S("RUS_CW_officer_mobilization")+"\n\t\t\tarmy_experience = 25", pre=["RUS_CW_army_council"], cost=5, filt=ARMY))
a(F("RUS_CW_volunteer_regiments", G+"generic_allies_build_infantry", 30, 1, "add_manpower = 80000\n\t\t\tadd_war_support = 0.05", pre=["RUS_CW_army_council"], cost=5, filt=ARMY))
a(F("RUS_CW_field_aviation", G+"generic_air_fighter", 33, 1, S("RUS_CW_field_aviation")+"\n\t\t\tair_experience = 25\n\t\t\tadd_equipment_to_stockpile = { type = fighter_equipment_0 amount = 50 producer = ROOT }", pre=["RUS_CW_army_council"], cost=5, filt=AIR))
a(F("RUS_CW_armored_trains", G+"generic_army_tanks", 28, 2, tech("armor","RUS_CW_armored_trains",0.5,1)+"\n\t\t\tadd_equipment_to_stockpile = { type = artillery_equipment_1 amount = 300 producer = ROOT }", pre=["RUS_CW_officer_mobilization"], cost=5, filt=ARMY))
a(F("RUS_CW_cavalry_corps", G+"generic_army_doctrines", 30, 2, "army_experience = 25\n\t\t\t"+tech("land_doctrine","RUS_CW_cavalry_corps",0.5,1), pre=["RUS_CW_volunteer_regiments"], cost=5, filt=ARMY))
a(F("RUS_CW_supply_lines", G+"generic_construct_infrastructure", 32, 2, S("RUS_CW_supply_lines")+"\n\t\t\t"+tech("support_tech","RUS_CW_supply_lines",0.5,1), pre=["RUS_CW_volunteer_regiments"], cost=5, filt=ARMY))
a(F("RUS_CW_victory_doctrine", G+"generic_army_doctrines", 30, 3, S("RUS_CW_victory_doctrine")+"\n\t\t\tadd_ideas = rus_cw_victory_doctrine", pre=["RUS_CW_armored_trains","RUS_CW_cavalry_corps","RUS_CW_supply_lines"], cost=5, filt=ARMY))
# ---------------- Экономика ----------------
def loyal(r, n=1):
    return f"""custom_effect_tooltip = RUS_loyal_{r}_tt
			hidden_effect = {{
				add_to_variable = {{ rus_reg_{r}_loyalty = {n} }}
				clamp_variable = {{ var = rus_reg_{r}_loyalty max = 5 }}
				rus_autonomy_info_update = yes
			}}"""
def regciv(r, n=1, kind="industrial_complex"):
    return f"""random_owned_controlled_state = {{
				limit = {{ {core_or(r)} free_building_slots = {{ building = {kind} size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = {kind} level = {n} instant_build = yes }}
			}}"""
def reginfra(r, n=2):
    return "\n\t\t\t".join([f"""random_owned_controlled_state = {{
				limit = {{ {core_or(r)} infrastructure < 5 }}
				add_building_construction = {{ type = infrastructure level = 1 instant_build = yes }}
			}}"""]*n)
a(F("RUS_economic_program", G+"generic_production", 20, 0, "add_political_power = 50\n\t\t\t"+civ(1), filt=IND, allow=PEACE))
a(F("RUS_rebuild_railways", G+"generic_construct_infrastructure", 17, 1, infra(3), pre=["RUS_economic_program"], filt=IND))
a(F("RUS_civilian_industry", G+"generic_construct_civ_factory", 19, 1, civ(2)+"\n\t\t\t"+civ(1), pre=["RUS_economic_program"], filt=IND))
a(F("RUS_foreign_concessions", G+"generic_trade", 23, 1, "rus_settle_war_debts = yes\n\t\t\tadd_ideas = rus_foreign_concessions", pre=["RUS_economic_program"], filt=IND))
a(F("RUS_trans_siberian", G+"generic_construct_infrastructure", 18, 2, infra(3)+"\n\t\t\t"+civ(1), pre=["RUS_rebuild_railways"], filt=IND))
a(F("RUS_ural_industry", G+"generic_construct_mil_factory", 20, 2, mil(2)+"\n\t\t\t"+mil(1), pre=["RUS_civilian_industry"], filt=IND))
a(F("RUS_donbass_coal", G+"generic_production2", 22, 2, regciv("ukr",2)+"\n\t\t\tremove_ideas = rus_civil_war_scars\n\t\t\t"+loyal("ukr"), pre=["RUS_civilian_industry"], filt=IND))
a(F("RUS_baku_oil", G+"generic_construct_civ_factory", 24, 2, "add_ideas = rus_baku_oil_fields\n\t\t\t"+loyal("azr"), pre=["RUS_foreign_concessions"], filt=IND))
a(F("RUS_academy_of_sciences", G+"generic_scientific_exchange", 18, 3, "add_research_slot = 1", pre=["RUS_trans_siberian"], filt=RES))
a(F("RUS_heavy_industry", G+"generic_production", 21, 3, mil(2)+"\n\t\t\t"+civ(2), pre=["RUS_ural_industry","RUS_donbass_coal"], filt=IND))
a(F("RUS_siberian_resources", G+"generic_construct_civ_factory", 24, 3, civ(2)+"\n\t\t\t"+tech("industry","RUS_siberian_resources"), pre=["RUS_baku_oil"], filt=IND))
a(F("RUS_scientific_institutes", G+"generic_secret_weapon", 19, 4, "add_research_slot = 1", pre=["RUS_academy_of_sciences","RUS_heavy_industry"], filt=RES))
a(F("RUS_development_plan", G+"generic_construct_mil_factory", 22, 4, mil(3)+"\n\t\t\t"+civ(2), pre=["RUS_heavy_industry"], filt=IND))
# национальные автономии
a(F("RUS_federal_development_fund", G+"generic_trade", 15, 1, "add_political_power = 50\n\t\t\tadd_stability = 0.02\n\t\t\tcustom_effect_tooltip = RUS_federal_development_fund_tt", pre=["RUS_economic_program"], filt=IND))
a(F("RUS_turkestan_cotton", G+"generic_construct_civ_factory", 14, 2, regciv("turk",1)+"\n\t\t\t"+reginfra("turk",1)+"\n\t\t\t"+loyal("turk"), pre=["RUS_federal_development_fund"], filt=IND))
a(F("RUS_steppe_railway", G+"generic_construct_infrastructure", 16, 2, reginfra("alash",2)+"\n\t\t\t"+regciv("alash",1)+"\n\t\t\t"+loyal("alash"), pre=["RUS_federal_development_fund"], filt=IND))
a(F("RUS_caucasus_highway", G+"generic_construct_infrastructure", 14, 3, reginfra("geo",1)+"\n\t\t\t"+reginfra("arm",1)+"\n\t\t\t"+regciv("geo",1)+"\n\t\t\t"+loyal("geo")+"\n\t\t\t"+loyal("arm"), pre=["RUS_turkestan_cotton"], filt=IND))
a(F("RUS_belarus_melioration", G+"generic_construct_civ_factory", 16, 3, regciv("blr",1)+"\n\t\t\t"+reginfra("blr",1)+"\n\t\t\t"+loyal("blr"), pre=["RUS_steppe_railway"], filt=IND))
a(F("RUS_union_economy", G+"generic_national_unity", 15, 4, "\n\t\t\t".join(loyal(r) for r in AREG)+"\n\t\t\tadd_stability = 0.05\n\t\t\tremove_ideas = rus_restless_borderlands", pre=["RUS_caucasus_highway","RUS_belarus_melioration"], filt=IND))
a(F("RUS_economic_miracle", G+"generic_production2", 20, 6, "add_ideas = rus_economic_miracle_idea\n\t\t\t"+civ(3)+"\n\t\t\t"+civ(2)+"\n\t\t\t"+mil(3)+"\n\t\t\t"+infra(3)+"\n\t\t\tadd_research_slot = 1\n\t\t\tadd_stability = 0.05",
   pre=["RUS_development_plan","RUS_scientific_institutes","RUS_siberian_resources","RUS_union_economy"],
   avail="""NOT = { has_idea = rus_corruption }
			NOT = { has_idea = rus_unfinished_land_reform }
			NOT = { has_idea = rus_civil_war_scars }
			has_country_flag = rus_war_debts_settled""", filt=IND))
# ---------------- Армия ----------------
a(F("RUS_army_reform", G+"generic_army_doctrines", 30, 0, S("RUS_army_reform")+"\n\t\t\tarmy_experience = 25\n\t\t\tadd_political_power = 25", filt=ARMY, allow=PEACE))
a(F("RUS_military_service_law", G+"generic_allies_build_infantry", 26, 1, "rus_bill_conscription_propose = yes\n\t\t\tcustom_effect_tooltip = RUS_military_service_law_tt", pre=["RUS_army_reform"], filt=ARMY))
a(F("RUS_general_staff_academy", G+"generic_army_doctrines", 28, 1, S("RUS_general_staff_academy")+"\n\t\t\tarmy_experience = 25", pre=["RUS_army_reform"], filt=ARMY))
a(F("RUS_rearmament", G+"generic_small_arms", 30, 1, S("RUS_rearmament")+"\n\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 4000 producer = ROOT }\n\t\t\tadd_equipment_to_stockpile = { type = artillery_equipment_1 amount = 300 producer = ROOT }\n\t\t\tadd_equipment_to_stockpile = { type = support_equipment_1 amount = 300 producer = ROOT }", pre=["RUS_army_reform"], filt=ARMY))
a(F("RUS_federal_army", G+"generic_national_unity", 32, 1, S("RUS_federal_army")+"\n\t\t\tadd_manpower = 50000\n\t\t\tadd_stability = -0.02", pre=["RUS_army_reform"], filt=ARMY))
a(F("RUS_general_staff", G+"generic_army_doctrines", 28, 2, S("RUS_general_staff")+"\n\t\t\tadd_ideas = rus_general_staff_idea", pre=["RUS_general_staff_academy"], filt=ARMY))
a(F("RUS_new_rifles", G+"generic_small_arms", 30, 2, tech("infantry_weapons","RUS_new_rifles",0.5,2)+"\n\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 3000 producer = ROOT }", pre=["RUS_rearmament"], filt=RES))
a(F("RUS_motorization", G+"generic_army_motorized", 32, 2, S("RUS_motorization")+"\n\t\t\t"+tech("motorized_equipment","RUS_motorization",0.5,2), pre=["RUS_federal_army"], filt=RES))
a(F("RUS_officer_corps", G+"generic_special_forces", 28, 3, S("RUS_officer_corps")+"\n\t\t\tarmy_experience = 50\n\t\t\tadd_war_support = 0.05", pre=["RUS_general_staff"], filt=ARMY))
a(F("RUS_artillery_school", G+"generic_army_artillery", 26, 3, S("RUS_artillery_school")+"\n\t\t\t"+tech("artillery","RUS_artillery_school",0.5,2), pre=["RUS_general_staff"], filt=RES))
a(F("RUS_supply_service", G+"generic_construct_infrastructure", 32, 3, S("RUS_supply_service")+"\n\t\t\t"+tech("support_tech","RUS_supply_service",0.5,1), pre=["RUS_motorization"], filt=ARMY))
a(F("RUS_land_doctrine", G+"generic_army_doctrines", 28, 4, S("RUS_land_doctrine")+"\n\t\t\t"+tech("land_doctrine","RUS_land_doctrine",0.5,2)+"\n\t\t\tarmy_experience = 25", pre=["RUS_officer_corps","RUS_artillery_school"], filt=ARMY))
a(F("RUS_armored_corps", G+"generic_army_tanks", 30, 3, tech("armor","RUS_armored_corps",0.5,2), pre=["RUS_new_rifles"], filt=RES))
a(F("RUS_training_camps", G+"generic_army_doctrines", 32, 4, S("RUS_training_camps")+"\n\t\t\tarmy_experience = 25", pre=["RUS_supply_service"], filt=ARMY))
a(F("RUS_cossack_hosts", G+"generic_army_doctrines", 26, 5, "add_manpower = 60000\n\t\t\tarmy_experience = 15", pre=["RUS_land_doctrine"], filt=ARMY))
a(F("RUS_mechanized_army", G+"generic_army_motorized", 30, 4, S("RUS_mechanized_army")+"\n\t\t\t"+mil(2)+"\n\t\t\t"+tech("motorized_equipment","RUS_mechanized_army",0.5,1), pre=["RUS_armored_corps"], filt=ARMY))
a(F("RUS_army_of_the_republic", G+"generic_army_doctrines", 30, 5, "rus_army_disarray_clear = yes\n\t\t\tadd_ideas = rus_army_of_the_republic\n\t\t\tarmy_experience = 50",
   pre=["RUS_land_doctrine","RUS_mechanized_army","RUS_training_camps"], avail="has_country_flag = rus_war_debts_settled", filt=ARMY))
# ---------------- Авиация ----------------
a(F("RUS_air_force", G+"generic_air_fighter", 35, 1, S("RUS_air_force")+"\n\t\t\tair_experience = 25\n\t\t\trandom_owned_controlled_state = {\n\t\t\t\tlimit = { is_capital = yes }\n\t\t\t\tadd_building_construction = { type = air_base level = 2 instant_build = yes }\n\t\t\t}", pre=["RUS_army_reform"], filt=AIR))
a(F("RUS_fighter_program", G+"generic_air_fighter", 34, 2, S("RUS_fighter_program")+"\n\t\t\t"+tech("light_fighter","RUS_fighter_program",0.5,2), pre=["RUS_air_force"], filt=AIR))
a(F("RUS_sikorsky_bombers", G+"generic_air_bomber", 36, 2, S("RUS_sikorsky_bombers")+"\n\t\t\t"+tech("cat_strategic_bomber","RUS_sikorsky_bombers",0.5,2)+"\n\t\t\tair_experience = 15", pre=["RUS_air_force"], filt=AIR))
a(F("RUS_air_modernization", G+"generic_air_production", 35, 3, S("RUS_air_modernization")+"\n\t\t\tair_experience = 25\n\t\t\tadd_equipment_to_stockpile = { type = fighter_equipment_1 amount = 100 producer = ROOT }", pre=["RUS_fighter_program","RUS_sikorsky_bombers"], filt=AIR))
a(F("RUS_aviation_industry", G+"generic_air_bomber", 35, 4, mil(2)+"\n\t\t\tair_experience = 25\n\t\t\t"+tech("air_equipment","RUS_aviation_industry",0.5,2), pre=["RUS_air_modernization"], filt=AIR))
a(F("RUS_air_force_of_the_republic", G+"generic_air_fighter", 35, 5, "rus_air_obsolete_clear = yes\n\t\t\tadd_ideas = rus_air_force_of_the_republic\n\t\t\tair_experience = 50", pre=["RUS_aviation_industry"], filt=AIR))

# ---------------- Флот ----------------
def dock(n):
    return f"""random_owned_controlled_state = {{
				limit = {{ is_coastal = yes free_building_slots = {{ building = dockyard size > {n-1} include_locked = yes }} }}
				add_extra_state_shared_building_slots = {n}
				add_building_construction = {{ type = dockyard level = {n} instant_build = yes }}
			}}"""
def nbase(state, prov, lvl=2):
    return f"""if = {{
				limit = {{ {state} = {{ is_owned_and_controlled_by = ROOT }} }}
				{state} = {{ add_building_construction = {{ type = naval_base level = {lvl} province = {prov} instant_build = yes }} }}
			}}"""
NX = 39
a(F("RUS_naval_ministry", G+"generic_navy_doctrines_tactics", NX+2, 0, "navy_experience = 25\n\t\t\t"+dock(1), filt=NAV, allow=PEACE))
a(F("RUS_baltic_fleet", G+"generic_navy_doctrines_tactics", NX, 1, "navy_experience = 15\n\t\t\t"+nbase(195,3151,1)+"\n\t\t\t"+dock(1), pre=["RUS_naval_ministry"], filt=NAV))
a(F("RUS_black_sea_fleet", G+"generic_navy_doctrines_tactics", NX+2, 1, "navy_experience = 15\n\t\t\t"+nbase(137,3686,2)+"\n\t\t\t"+dock(1), pre=["RUS_naval_ministry"], filt=NAV))
a(F("RUS_pacific_fleet", G+"generic_navy_doctrines_tactics", NX+4, 1, "navy_experience = 15\n\t\t\t"+nbase(408,957,2), pre=["RUS_naval_ministry"], filt=NAV))
a(F("RUS_nikolaev_shipyards", G+"generic_production", NX+1, 2, dock(2)+"\n\t\t\t"+dock(1), pre=["RUS_baltic_fleet","RUS_black_sea_fleet"], filt=IND))
a(F("RUS_northern_fleet", G+"generic_navy_doctrines_tactics", NX+4, 2, "navy_experience = 15\n\t\t\t"+nbase(213,3134,3)+"\n\t\t\t"+dock(1), pre=["RUS_pacific_fleet"], filt=NAV))
a(F("RUS_destroyer_program", G+"generic_navy_doctrines_tactics", NX, 3, "add_tech_bonus = { name = RUS_destroyer_program bonus = 0.5 uses = 2 category = dd_tech }", pre=["RUS_nikolaev_shipyards"], filt=RES))
a(F("RUS_cruiser_program", G+"generic_navy_doctrines_tactics", NX+2, 3, "add_tech_bonus = { name = RUS_cruiser_program bonus = 0.5 uses = 2 category = cl_tech category = ca_tech }", pre=["RUS_nikolaev_shipyards"], filt=RES))
a(F("RUS_submarine_program", G+"generic_navy_doctrines_tactics", NX+4, 3, "add_tech_bonus = { name = RUS_submarine_program bonus = 0.5 uses = 2 category = ss_tech }", pre=["RUS_northern_fleet"], filt=RES))
a(F("RUS_dreadnought_revival", G+"generic_navy_doctrines_tactics", NX+1, 4, "add_tech_bonus = { name = RUS_dreadnought_revival bonus = 0.5 uses = 2 category = bb_tech }\n\t\t\t"+dock(2), pre=["RUS_destroyer_program","RUS_cruiser_program"], filt=RES))
a(F("RUS_naval_aviation", G+"generic_air_bomber", NX+3, 4, "add_tech_bonus = { name = RUS_naval_aviation bonus = 0.5 uses = 2 category = cv_tech }\n\t\t\tair_experience = 15", pre=["RUS_cruiser_program","RUS_submarine_program"], filt=AIR))
a(F("RUS_makarov_legacy", G+"generic_navy_doctrines_tactics", NX+2, 5, "add_ideas = rus_makarov_legacy\n\t\t\tadd_tech_bonus = { name = RUS_makarov_legacy bonus = 0.5 uses = 1 category = naval_doctrine }", pre=["RUS_dreadnought_revival","RUS_naval_aviation"], filt=NAV))
a(F("RUS_ocean_navy", G+"generic_navy_doctrines_tactics", NX+2, 6, "add_ideas = rus_ocean_navy\n\t\t\t"+dock(3), pre=["RUS_makarov_legacy"], cost=12, filt=NAV))

hdr = """focus_tree = {
	id = rus_republic_focus

	country = {
		factor = 0
		modifier = {
			add = 100
			tag = SOV
		}
	}

	default = no
	continuous_focus_position = { x = 50 y = 4800 }

"""
import json as _j, os as _o
_roots = _j.load(open(_o.path.join(_o.path.dirname(sys.argv[2]), "party_roots.json")))
hdr += "\t# Ветки правящих партий (common/national_focus/rus_party_focus.txt)\n" + "".join(f"\tshared_focus = {r}\n" for r in _roots) + "\n"
open(f"{M}/common/national_focus/soviet.txt","w", encoding="utf-8").write(hdr + "".join(main) + "}\n")

# ---------------- Коммунисты России ----------------
red = []
r = red.append
r(F("RUS_RED_second_october", G+"support_communism", 5, 0, "add_political_power = 100\n\t\t\tadd_war_support = 0.10"))
r(F("RUS_RED_red_guard", G+"generic_allies_build_infantry", 3, 1, "add_manpower = 100000\n\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 4000 producer = ROOT }", pre=["RUS_RED_second_october"], cost=5, filt=ARMY))
r(F("RUS_RED_workers_councils", G+"generic_propaganda", 7, 1, "add_popularity = { ideology = communism popularity = 0.10 }\n\t\t\tadd_stability = 0.10", pre=["RUS_RED_second_october"], cost=5))
r(F("RUS_RED_war_communism", G+"generic_construct_mil_factory", 3, 2, mil(2), pre=["RUS_RED_red_guard"], cost=5, filt=IND))
r(F("RUS_RED_international_brigades", G+"generic_alliance", 7, 2, "add_manpower = 50000\n\t\t\tarmy_experience = 25", pre=["RUS_RED_workers_councils"], cost=5, filt=ARMY))
r(F("RUS_RED_red_army", G+"generic_army_doctrines", 5, 3, "army_experience = 50\n\t\t\t"+tech("land_doctrine","RUS_RED_red_army",0.5,1), pre=["RUS_RED_war_communism","RUS_RED_international_brigades"], cost=5, filt=ARMY))
r(F("RUS_RED_march_on_moscow", G+"generic_occupy_states_ongoing_war", 5, 4, "add_war_support = 0.15\n\t\t\tarmy_experience = 25", pre=["RUS_RED_red_army"], cost=5, filt=WAR))
r(F("RUS_RED_soviet_russia", G+"support_communism", 5, 5, "add_stability = 0.15\n\t\t\tadd_political_power = 150", pre=["RUS_RED_march_on_moscow"], avail="has_country_flag = rus_red_victory"))
open(f"{M}/common/national_focus/rus_communist.txt","w", encoding="utf-8").write(
    "focus_tree = {\n\tid = rus_communist_focus\n\n\tcountry = {\n\t\tfactor = 0\n\t}\n\n\tdefault = no\n\n" + "".join(red) + "}\n")

# ---------------- Национальный Союз ----------------
blk = []
b = blk.append
b(F("RUS_NS_national_revolution", G+"support_fascism", 5, 0, "add_political_power = 100\n\t\t\tadd_war_support = 0.10"))
b(F("RUS_NS_black_legion", G+"generic_allies_build_infantry", 3, 1, "add_manpower = 80000\n\t\t\tadd_equipment_to_stockpile = { type = infantry_equipment_1 amount = 4000 producer = ROOT }", pre=["RUS_NS_national_revolution"], cost=5, filt=ARMY))
b(F("RUS_NS_officers_support", G+"generic_army_doctrines", 7, 1, "army_experience = 40\n\t\t\tadd_stability = 0.05", pre=["RUS_NS_national_revolution"], cost=5, filt=ARMY))
b(F("RUS_NS_war_economy", G+"generic_construct_mil_factory", 3, 2, mil(2), pre=["RUS_NS_black_legion"], cost=5, filt=IND))
b(F("RUS_NS_foreign_friends", G+"generic_dangerous_deal", 7, 2, "add_equipment_to_stockpile = { type = artillery_equipment_1 amount = 300 producer = ROOT }\n\t\t\tadd_equipment_to_stockpile = { type = support_equipment_1 amount = 300 producer = ROOT }", pre=["RUS_NS_officers_support"], cost=5))
b(F("RUS_NS_national_army", G+"generic_army_doctrines", 5, 3, "army_experience = 50\n\t\t\t"+tech("land_doctrine","RUS_NS_national_army",0.5,1), pre=["RUS_NS_war_economy","RUS_NS_foreign_friends"], cost=5, filt=ARMY))
b(F("RUS_NS_march_on_moscow", G+"generic_occupy_states_ongoing_war", 5, 4, "add_war_support = 0.15\n\t\t\tarmy_experience = 25", pre=["RUS_NS_national_army"], cost=5, filt=WAR))
b(F("RUS_NS_national_state", G+"support_fascism", 5, 5, "add_stability = 0.15\n\t\t\tadd_political_power = 150", pre=["RUS_NS_march_on_moscow"], avail="has_country_flag = rus_black_victory"))
open(f"{M}/common/national_focus/rus_fascist.txt","w", encoding="utf-8").write(
    "focus_tree = {\n\tid = rus_fascist_focus\n\n\tcountry = {\n\t\tfactor = 0\n\t}\n\n\tdefault = no\n\n" + "".join(blk) + "}\n")

# список id для локализации
import re, json
ids = re.findall(r"id = (RUS_\w+)", "".join(main+red+blk))
json.dump(ids, open(sys.argv[2],"w"))
print(len(ids))
