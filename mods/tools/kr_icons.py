#!/usr/bin/env python3
"""Иконки фокусов из Kaiserreich (KR) и Kaiserredux (KX), подобранные по смыслу.

Запуск в конце цепочки (после всех генераторов фокусов):
  python3 tools/kr_icons.py democratic_russia /home/user/michailtallonov-maker

Иконка копируется в gfx/interface/goals/rus_kr/<имя>.dds, спрайт GFX_goal_rus_kr_<имя>
описывается в interface/RUS_kr_goals.gfx, а icon = ... фокуса переписывается.
"""
import sys, os, re, glob
from PIL import Image

M = sys.argv[1]
R = sys.argv[2] if len(sys.argv) > 2 else "/home/user/michailtallonov-maker"
SRC = {"KR": f"{R}/kaiserreich-hoi4/gfx/interface/goals", "KX": f"{R}/kx/gfx/interface/goals"}

I = {
 # --- Советская Россия (красные) ---
 "RUS_RR_second_october": "KX:RUS_Raise_The_Red_Banners",
 "RUS_RR_red_guard": "KX:RUS_Red_Guard",
 "RUS_RR_commissars": "KX:RUS_Front_Line_Commisars",
 "RUS_RR_red_cavalry": "KR:RUS_cavalry_charge",
 "RUS_RR_workers_militia": "KR:integrate_workers_militia",
 "RUS_RR_red_army": "KR:RUS_army_socialist",
 "RUS_RR_armored_trains": "KR:generic_railway_gun",
 "RUS_RR_frunze_doctrine": "KX:RUS_Red_Marshal",
 "RUS_RR_march_on_moscow": "KR:RUS_red_flag_over_kremlin",
 "RUS_RR_war_communism": "KX:RUS_Comprehensive_Nationalization",
 "RUS_RR_unite_left": "KX:RUS_Homogeneous_Socialist_Government",
 "RUS_RR_nationalization": "KX:RUS_Nationalize_Vital_Sectors",
 "RUS_RR_prodrazverstka": "KX:RUS_Bread_Monopoly",
 "RUS_RR_international_brigades": "KX:RUS_Internationalists",
 "RUS_RR_red_arsenals": "KR:generic_artillery_factories",
 "RUS_RR_soviet_russia": "KX:RUS_Workers_Peasants_State",
 "RUS_RR_party_congress": "KX:RUS_VI_Congress_RSDRP",
 "RUS_RR_permanent_revolution": "KX:RUS_Resurrect_Memory_Trotsky",
 "RUS_RR_party_center": "KX:RUS_Democratic_Centralism",
 "RUS_RR_party_right": "KX:RUS_Bukharin_Plan",
 "RUS_RR_world_revolution": "KX:RUS_Communism_Marches_Through_Planet",
 "RUS_RR_comintern": "KX:RUS_Triumph_Internationalism",
 "RUS_RR_export_revolution": "KR:generic_spreading_the_revolution",
 "RUS_RR_five_year_plan": "KX:RUS_Follow_The_Plan",
 "RUS_RR_politburo": "KX:RUS_Internationalist_Politburo",
 "RUS_RR_nep_returns": "KX:RUS_Introduce_NEP",
 "RUS_RR_peaceful_coexistence": "KR:generic_deals",
 "RUS_RR_enrich_yourselves": "KX:RUS_Support_Kulaks",
 # --- Российское государство (чёрные) ---
 "RUS_RS_national_revolution": "KX:RUS_National_Revolution",
 "RUS_RS_black_legion": "KX:RUS_black_hundred",
 "RUS_RS_officers_support": "KX:RUS_Appease_Military",
 "RUS_RS_cossack_hosts": "KX:RUS_Cossack_Bedrock",
 "RUS_RS_shock_battalions": "KR:generic_intense_warfare",
 "RUS_RS_national_army": "KX:RUS_The_Might_Of_Russian_Army",
 "RUS_RS_armored_columns": "KR:generic_heavy_armour_russian",
 "RUS_RS_staff_of_victory": "KR:generic_army_high_command",
 "RUS_RS_march_on_moscow": "KR:RUS_liberation_march",
 "RUS_RS_war_economy": "KX:RUS_Industrial_Draft_Scheme",
 "RUS_RS_foreign_friends": "KR:generic_spy_connections",
 "RUS_RS_seize_factories": "KR:generic_takeover_industries",
 "RUS_RS_ural_arsenals": "KR:RUS_urals_industry",
 "RUS_RS_foreign_volunteers": "KR:volunteer_alliance",
 "RUS_RS_total_mobilization": "KR:generic_drafted_army",
 "RUS_RS_one_russia": "KX:RUS_United_Russia",
 "RUS_RS_fascist_state": "KX:RUS_State_Order",
 "RUS_RS_restore_monarchy": "KX:TRM_zemsky_sobor",
 "RUS_RS_reclaim_borderlands": "KX:RUS_Indivisible_Russia",
 "RUS_RS_vozhd": "KR:RUS_cult_of_vozhd",
 "RUS_RS_berlin_axis": "KX:RUS_Russo_German_Diplomacy",
 "RUS_RS_new_order": "KX:RUS_Strength_Through_Order",
 "RUS_RS_tokyo_pact": "KR:RUS_japan",
 "RUS_RS_great_russia": "KX:RUS_Restore_Russias_Greatness",
 "RUS_RS_return_of_the_tsar": "KX:RUS_Tsar_Nick",
 "RUS_RS_coronation": "KR:RUS_crown",
 "RUS_RS_royal_cousins": "KX:RUS_Imperial_Benevolence",
 # --- Партийные фокусы ---
 "RUS_K37_cabinet": "KR:RUS_entrench_kadets",
 "RUS_K37_rule_of_law": "KX:RUS_Reform_The_Judicial_System",
 "RUS_K37_property": "KX:RUS_Private_Property",
 "RUS_K37_civil_service": "KX:RUS_Purify_Bureaucray",
 "RUS_K37_liberal_russia": "KX:RUS_Russian_Liberalism",
 "RUS_K41_cabinet": "KX:RUS_Milyukov",
 "RUS_K41_stock_exchange": "KR:generic_financial_markets",
 "RUS_K41_universities": "KR:AST_national_university",
 "RUS_K41_allied_credits": "KR:generic_loans",
 "RUS_K41_modern_state": "KX:RUS_New_Liberal_Era",
 "RUS_K45_cabinet": "KX:RUS_Nabokov_Authority",
 "RUS_K45_reconstruction": "KR:generic_recovery",
 "RUS_K45_european_russia": "KX:RUS_Light_Facing_West",
 "RUS_E37_cabinet": "KR:RUS_rebuild_eser_party",
 "RUS_E37_black_repartition": "KX:RUS_Second_Black_Repartition",
 "RUS_E37_zemstvo": "KX:RUS_Zemskaya_Reforma",
 "RUS_E37_cooperatives": "KX:RUS_Support_Peasant_Cooperatives",
 "RUS_E37_peoples_republic": "KX:RUS_Revolutionary_Democracy",
 "RUS_E41_cabinet": "KX:RUS_Chernovs_Address",
 "RUS_E41_labor_code": "KX:RUS_Fair_Labour_Act",
 "RUS_E41_electrification": "KX:RUS_Rural_Electro",
 "RUS_E41_peoples_militia": "KR:generic_paramilitary",
 "RUS_E41_social_republic": "KX:RUS_Social_Justice",
 "RUS_E45_cabinet": "KX:RUS_Convince_Chernov",
 "RUS_E45_rebuild_villages": "KX:RUS_Relief_For_Peasants",
 "RUS_E45_federation": "KX:RUS_Embrace_Federalism",
 "RUS_A37_cabinet": "KX:RUS_Agricultural_Committee",
 "RUS_A37_peasant_bank": "KX:RUS_National_Agrarian_Fund",
 "RUS_A37_grain_exports": "KR:generic_agriculture",
 "RUS_A37_mechanization": "KX:RUS_Agricultural_Mechanization",
 "RUS_A37_prosperous_village": "KX:RUS_Prosperity_For_Peasants",
 "RUS_A41_cabinet": "KX:RUS_Reach_Out_To_Peasantry",
 "RUS_A41_food_reserves": "KR:generic_food_processing",
 "RUS_A41_tractor_plants": "KX:RUS_Machine_Tractor_Stations",
 "RUS_A41_rural_conscription": "KX:RUS_Peasant_Marshal",
 "RUS_A41_breadbasket": "KR:generic_agriculture2",
 "RUS_A45_cabinet": "KX:RUS_Bring_Prosperity_To_Peasants",
 "RUS_A45_land_restoration": "KR:generic_land_reform",
 "RUS_A45_green_russia": "KX:RUS_A_Russian_Farmer",
 "RUS_V37_cabinet": "KX:RUS_Conservative_Russia",
 "RUS_V37_strong_executive": "KX:RUS_Strong_Executive",
 "RUS_V37_officers_honor": "KX:RUS_Honor_White_Veterans",
 "RUS_V37_indivisible": "KX:RUS_One_And_Indivisible",
 "RUS_V37_great_russia": "KX:RUS_Revive_National_Identity",
 "RUS_V41_cabinet": "KX:RUS_Strong_Government",
 "RUS_V41_defense_industry": "KX:RUS_Putilov_War_Machine",
 "RUS_V41_border_guard": "KX:RUS_Hold_Line",
 "RUS_V41_orthodox_revival": "KX:RUS_Support_Russian_Orthodoxy",
 "RUS_V41_national_power": "KX:RUS_The_Bear_Awakens",
 "RUS_V45_cabinet": "KX:RUS_Order_Before_Liberty",
 "RUS_V45_postwar_order": "KX:RUS_Defending_Russian_Order",
 "RUS_V45_russian_world": "KX:RUS_Protector_Of_Slavs",
 # --- Сепаратисты ---
 "RUS_SEP_independence": "KR:RUS_self_determination",
 "RUS_SEP_national_guard": "KX:RUS_Parallel_Natsgvardiya",
 "RUS_SEP_mobilization": "KR:generic_drafted_army",
 "RUS_SEP_officer_corps": "KR:generic_officer",
 "RUS_SEP_militia": "KR:integrate_the_militia",
 "RUS_SEP_artillery": "KR:generic_army_superior_firepower",
 "RUS_SEP_homeland_defense": "KR:generic_barricades",
 "RUS_SEP_war_economy": "KR:generic_improve_industry",
 "RUS_SEP_requisitions": "KR:generic_seize_money",
 "RUS_SEP_arms_workshops": "KR:generic_military_equipment",
 "RUS_SEP_railways": "KR:generic_seize_railway",
 "RUS_SEP_arsenal": "KR:generic_artillery_factories",
 "RUS_SEP_foreign_aid": "KR:SWI_international_aid",
 "RUS_SEP_recognition": "KR:generic_globe",
 "RUS_SEP_volunteers": "KR:volunteer_alliance",
 "RUS_SEP_freedom_defended": "KR:generic_eagle",
 # --- Республика: политика ---
 "RUS_legacy_of_february": "KR:RUS_values_of_february",
 "RUS_constituent_assembly": "KR:RUS_taurida_palace",
 "RUS_shadows_of_october": "KX:RUS_Remember_1917",
 "RUS_parliamentary_reform": "KR:generic_parliament",
 "RUS_free_press": "KR:AST_freedom_of_the_press",
 "RUS_elections_1937": "KR:generic_elections",
 "RUS_kadet_program": "KX:RUS_Cooperation_With_Kadets",
 "RUS_eser_program": "KX:RUS_Land_Socialization",
 "RUS_federal_constitution": "KX:RUS_New_Constitution",
 "RUS_land_to_peasants": "KR:generic_land_reform",
 "RUS_rights_of_nations": "KX:RUS_Protect_Originality_Of_Cultures",
 "RUS_petrograd_friendship": "KR:russian_cooperation",
 "RUS_free_peoples_union": "KR:generic_join_faction",
 "RUS_reform_csto": "KR:generic_council",
 "RUS_join_allies": "KR:RUS_franco_russian_treaty",
 "RUS_csto_expansion": "KR:generic_carrying_the_weight_of_the_world",
 # --- Республика: кризис и гражданская война ---
 "RUS_the_last_end": "KR:generic_destruction_civil_war",
 "RUS_defend_the_republic": "KX:RUS_Rally_Republicans",
 "RUS_call_denikin": "KR:RUS_denikin",
 "RUS_arm_the_volunteers": "KX:RUS_Arm_The_Combat_Squads",
 "RUS_total_mobilization": "KR:generic_army_mass_assault",
 "RUS_military_dictatorship": "KR:RUS_denikin_2",
 "RUS_order_and_unity": "KR:RUS_solidify_power",
 "RUS_reclaim_borderlands": "KX:RUS_Localize_Pockets_Rebellion",
 "RUS_return_to_normalcy": "KR:RUS_republic_victorious",
 "RUS_restore_elections": "KX:RUS_Restore_Duma",
 "RUS_land_redemption": "KX:RUS_Land_Quotas_Bill",
 "RUS_CW_war_economy": "KX:RUS_All_For_Needs_Front",
 "RUS_CW_requisitions": "KR:generic_seize_money",
 "RUS_CW_war_industry_committees": "KR:RUS_european_russia_industry",
 "RUS_CW_allied_credits": "KR:generic_debt_negotiations",
 "RUS_CW_railway_troops": "KR:generic_seize_railway",
 "RUS_CW_evacuate_factories": "KR:generic_industry_reallocation",
 "RUS_CW_foreign_arms": "KR:generic_machine_guns",
 "RUS_CW_everything_for_front": "KX:RUS_The_Industry_Needs_Men",
 "RUS_CW_army_council": "KX:RUS_Retain_Supreme_Command",
 "RUS_CW_officer_mobilization": "KR:RUS_stabs_captain_movement",
 "RUS_CW_volunteer_regiments": "KR:RUS_soldier_with_flag",
 "RUS_CW_field_aviation": "KR:generic_air_fighter_obselete",
 "RUS_CW_armored_trains": "KR:generic_railway_gun",
 "RUS_CW_cavalry_corps": "KR:cavalry",
 "RUS_CW_supply_lines": "KR:generic_mobile_trucks",
 "RUS_CW_victory_doctrine": "KR:generic_army_grand_battleplan",
 # --- Республика: экономика ---
 "RUS_economic_program": "KX:RUS_Begin_Industrialization",
 "RUS_rebuild_railways": "KR:generic_railway_construction",
 "RUS_civilian_industry": "KR:generic_light_industry",
 "RUS_foreign_concessions": "KX:RUS_Foreign_Concessions",
 "RUS_trans_siberian": "KR:generic_railroad",
 "RUS_ural_industry": "KR:RUS_urals_industry",
 "RUS_donbass_coal": "KR:generic_coal_mining",
 "RUS_baku_oil": "KR:oil_derrick",
 "RUS_academy_of_sciences": "KR:great_science",
 "RUS_heavy_industry": "KR:generic_heavy_industry",
 "RUS_siberian_resources": "KR:RUS_siberia_mining",
 "RUS_scientific_institutes": "KR:generic_lightbulb",
 "RUS_development_plan": "KX:RUS_Moderate_Industrialization",
 "RUS_federal_development_fund": "KR:generic_cash_stimulus_plan",
 "RUS_turkestan_cotton": "KR:Cotton",
 "RUS_steppe_railway": "KR:RUS_central_asia",
 "RUS_caucasus_highway": "KR:RUS_caucasus",
 "RUS_belarus_melioration": "KR:generic_canal",
 "RUS_union_economy": "KX:RUS_Promote_Cooperation",
 "RUS_economic_miracle": "KX:RUS_A_Great_Leap_Forward",
 # --- Республика: армия ---
 "RUS_army_reform": "KR:RUS_army",
 "RUS_military_service_law": "KR:generic_drafted_army",
 "RUS_general_staff_academy": "KR:military_academy",
 "RUS_rearmament": "KX:RUS_Equipment_Modernisation",
 "RUS_federal_army": "KX:RUS_Army_Above_Politics",
 "RUS_general_staff": "KX:RUS_Court_General_Staff",
 "RUS_new_rifles": "KR:generic_army_soldier",
 "RUS_motorization": "KR:generic_truck_russian",
 "RUS_officer_corps": "KR:generic_officer",
 "RUS_artillery_school": "KR:generic_mobile_artillery_medium",
 "RUS_supply_service": "KR:generic_support_equipment",
 "RUS_land_doctrine": "KR:generic_army_command_power",
 "RUS_armored_corps": "KR:generic_heavy_armour_russian",
 "RUS_training_camps": "KR:RUS_training",
 "RUS_cossack_hosts": "KX:RUS_Utilize_Hosts_Troops",
 "RUS_mechanized_army": "KR:generic_mechanized_infantry",
 "RUS_army_of_the_republic": "KR:RUS_heroism",
 # --- авиация ---
 "RUS_air_force": "KR:RUS_airforce",
 "RUS_fighter_program": "KR:generic_air_fighter_new",
 "RUS_sikorsky_bombers": "KR:generic_air_strategic_bomber_new",
 "RUS_air_modernization": "KR:generic_air_command",
 "RUS_aviation_industry": "KR:generic_airports",
 "RUS_air_force_of_the_republic": "KR:generic_air_CAS_russian",
 # --- флот ---
 "RUS_naval_ministry": "KR:RUS_navy",
 "RUS_baltic_fleet": "KR:generic_baltic_sea",
 "RUS_black_sea_fleet": "KR:generic_black_sea",
 "RUS_pacific_fleet": "KR:generic_sea_of_japan",
 "RUS_nikolaev_shipyards": "KX:RUS_Modernise_Petrograd_Dockyards",
 "RUS_northern_fleet": "KX:RUS_Modernise_Murmansk",
 "RUS_destroyer_program": "KR:generic_naval_destroyer2",
 "RUS_cruiser_program": "KR:generic_naval_cruiser2",
 "RUS_submarine_program": "KX:RUS_Submarines_Kamchatka",
 "RUS_dreadnought_revival": "KR:generic_navy_battleship3",
 "RUS_naval_aviation": "KR:generic_air_naval_bomber_new",
 "RUS_makarov_legacy": "KR:generic_naval_academy",
 "RUS_ocean_navy": "KR:generic_naval_fleet_in_being",
 # --- Дальневосточная Россия (tools/fer.py) ---
 "FER_free_russia": "KX:TRM_Freedom_Blazes_In_The_East",
 "FER_amur_riflemen": "KR:FER_army",
 "FER_transbaikal_cossacks": "KX:focus_transbaikal_host",
 "FER_vladivostok_fortress": "KX:RUS_Repair_Vladivostok",
 "FER_army_of_free_russia": "KX:TRM_Restructure_Army",
 "FER_pacific_fleet": "KX:TRM_Pacific_Fleet",
 "FER_baikal_line": "KR:nested_fortifications",
 "FER_officer_school": "KX:TRM_Legacy_First_Middle_Siberian_Corps",
 "FER_siberian_army": "KX:BRY_Lessons_Of_Siberian_Army",
 "FER_trans_siberian": "KX:TRM_Control_Railways",
 "FER_amur_gold": "KX:gold_reserve",
 "FER_vladivostok_port": "KX:TRM_North_Pacific_Trade_Route",
 "FER_kolyma": "KR:RUS_siberia_mining",
 "FER_khabarovsk_works": "KX:TRM_Vladivostok_Arsenal",
 "FER_sakhalin_oil": "KR:RUS_siberia_industry",
 "FER_far_eastern_industry": "KX:TRM_Siberian_Industry",
 "FER_pacific_trade": "KX:NEE_Vanderbilt_Ports_Fish_Factories",
 "FER_provisional_duma": "KX:TRM_Siberian_Council",
 "FER_prepare_elections": "KX:TRM_Question_Peoples_Assembly",
 "FER_boldyrev_government": "KX:TRM_Victory_Of_Democracy",
 "FER_dalrevkom": "KX:TRM_Peoples_Revolutionary_Fleet",
 "FER_zemstvo": "KX:TRM_Far_Eastern_Zemstva",
 "FER_rule_of_law": "KX:TRM_Honest_Government",
 "FER_hope_of_russia": "KX:TRM_Freedom_Blazes_East",
 "FER_red_partisans": "KX:SWE_soc_partisan_hero",
 "FER_nationalize_ports": "KX:TRM_Nationalize_Large_Capital",
 "FER_peoples_army": "KX:TRM_peoples_army",
 "FER_pacific_window": "KX:TRM_The_Vladivostok_Conference",
 "FER_american_loans": "KX:American_Service",
 "FER_japanese_concessions": "KR:japanese_investment",
 "FER_armed_neutrality": "KX:TRM_Neither_Left_Nor_Right",
 "FER_russian_question": "KX:TRM_Protect_Russian_Interests",
 "FER_with_republic": "KX:TRM_Join_Big_Brother",
 "FER_return_to_russia": "KX:TRM_Unity_Russian_People",
 "FER_siberian_republic": "KX:TRM_For_Siberian_Freedom",
 "FER_liberate_siberia": "KX:BRY_Liberate_Far_East",
}
# выборы и поддержка партий (повторяются по годам)
for y in (1937, 1941, 1945):
    I[f"RUS_vote_{y}"] = "KR:generic_elections"
    I[f"RUS_support_kadets_{y}"] = "KX:RUS_Celebrate_Milyukov"
    I[f"RUS_support_esers_{y}"] = "KR:RUS_rebuild_eser_party"
    I[f"RUS_support_agrarians_{y}"] = "KX:RUS_Emergence_Of_Farmers"
    I[f"RUS_support_patriots_{y}"] = "KX:RUS_True_Patriot"

# --- вторая гражданская война: путь монархии и послевоенное строительство ---
I.update({
 "RUS_RS_autocracy_forever": "KR:RUS_monarchy", "RUS_RS_okhrana": "KR:RUS_okhrana",
 "RUS_RS_facade_democracy": "KX:RUS_Empower_Aristocratic_Senate", "RUS_RS_governing_senate": "KX:RUS_Reform_Senate",
 "RUS_RR_pw_restoration": "KR:RUS_european_russia_industry", "RUS_RR_pw_goelro": "KX:generic_electricity",
 "RUS_RR_pw_ural": "KR:RUS_urals_industry", "RUS_RR_pw_siberia": "KR:RUS_siberia_industry",
 "RUS_RR_pw_rkka": "KR:generic_army_training", "RUS_RR_pw_cadres": "KR:generic_army_high_command",
 "RUS_RR_pw_mechanization": "KR:generic_army_tanks2", "RUS_RR_pw_deep_battle": "KR:generic_army_mobile_warfare",
 "RUS_RR_pw_air_fleet": "KR:RUS_airforce_socialist", "RUS_RR_pw_tsagi": "KR:generic_air_fighter_new",
 "RUS_RR_pw_bombers": "KR:generic_air_strategic_bomber_new", "RUS_RR_pw_osoaviakhim": "KR:generic_airports",
 "RUS_RS_pw_reconstruction": "KR:generic_heavy_industry", "RUS_RS_pw_railways": "KR:OTT_Railroad",
 "RUS_RS_pw_donbass": "KR:RUS_european_russia_industry", "RUS_RS_pw_corporations": "KR:factory_complex",
 "RUS_RS_pw_national_army": "KR:RUS_army", "RUS_RS_pw_cossack_reform": "KR:RUS_ataman",
 "RUS_RS_pw_armor": "KR:generic_heavy_armour_russian", "RUS_RS_pw_staff_academy": "KR:RUS_training",
 "RUS_RS_pw_air_force": "KR:RUS_airforce", "RUS_RS_pw_sikorsky": "KR:generic_air_fighter2_new",
 "RUS_RS_pw_ilya_muromets": "KR:generic_air_bomber_new", "RUS_RS_pw_aero_clubs": "KR:generic_air_command",
})

# --- усиление красных ---
I.update({"RUS_RR_red_mobilization": "KR:RUS_army_socialist", "RUS_RR_ural_front": "KR:RUS_urals_industry",
 "RUS_RR_siberian_partisans": "KR:RUS_siberia_coa", "RUS_RR_military_specialists": "KR:RUS_training",
 "RUS_RR_labour_armies": "KR:RUS_union_of_peasants_and_workers", "RUS_RR_revolutionary_elan": "KR:RUS_heroism"})
# --- Грузия ---
I.update({
 "GEO_independence": "KR:Georgia_Flag_icon", "GEO_peoples_guard": "KX:GEO_power_to_the_guard",
 "GEO_mountain_riflemen": "KR:GEO_soldier", "GEO_tsarist_officers": "KX:GEO_Georgian_Knight",
 "GEO_pass_fortifications": "KX:GEO_Tower_of_Tbilisi", "GEO_batumi_artillery": "KR:GEO_Artillery_Tactics",
 "GEO_defend_motherland": "KX:GEO_Defending_the_Motherland", "GEO_georgian_army": "KR:georgian_army",
 "GEO_land_reform": "KX:GEO_Enforce_Wealth_Distribution", "GEO_chiatura": "KX:GEO_Expanding_the_States_Capabilities",
 "GEO_batumi_port": "KR:georgian_navy", "GEO_tiflis_workshops": "KX:GEO_Loyal_Workers_Make_Loyal_Soldiers",
 "GEO_baku_transit": "KX:GEO_Seize_Azerbaijani_Resources", "GEO_georgian_industry": "KX:GEO_Industrialize_the_Countryside",
 "GEO_wine_and_tea": "KR:GEO_wine", "GEO_coalition_leader": "KX:GEO_Caucasian_Strength",
 "GEO_entente_help": "KX:GEO_dawn_of_orient", "GEO_turkish_treaty": "KX:GEO_We_Kneel_To_No_Other_Nation",
 "GEO_emigre_volunteers": "KX:GEO_Uniting_the_People", "GEO_peace_with_republic": "KX:GEO_resist_russian_influence",
 "GEO_constituent_assembly": "KX:GEO_Mensheviks", "GEO_future_of_caucasus": "KR:GEO_road_to_national_democracy",
 "GEO_tiflis_conference": "KX:GEO_National_Coalition", "GEO_federal_treaty": "KX:GEO_Socialist_Federalists",
 "GEO_transcaucasian_federation": "KX:GEO_Transcaucasian_Union", "GEO_common_seim": "KX:GEO_Promoting_Georgian_Culture",
 "GEO_federal_army": "KX:GEO_Caucasian_Hegemon", "GEO_baku_oil": "KX:GEO_target_edp",
 "GEO_caucasian_shield": "KX:GEO_Blue_Horns", "GEO_north_caucasus": "KX:GEO_Strike_the_Don_Kuban_Union",
 "GEO_bolshevik_underground": "KX:GEO_communists", "GEO_return_of_koba": "KX:GEO_Jugashvili_is_Georgia",
 "GEO_koba_coup": "KX:GEO_class_warfare", "GEO_end_mensheviks": "KX:GEO_End_Menshevicks",
 "GEO_red_industrialization": "KX:GEO_Colectivize_the_farms", "GEO_peace_with_trotsky": "KX:GEO_Redefine_Georgian_Socialism",
 "GEO_red_caucasus": "KX:GEO_Expanding_the_Motherland", "GEO_man_of_steel": "KX:GEO_Loyalty_or_Fear",
 "GEO_road_to_moscow": "KX:GEO_Root_Out_Resistance_Military",
})

I.update({
 # --- подготовка к гражданской войне (tools/cwprep_focuses.json) ---
 "RUS_PREP_REP_officer_loyalty": "KX:RUS_Solemn_Oath_Russia",
 "RUS_PREP_REP_petrograd_garrison": "KR:generic_army_soldier_2",
 "RUS_PREP_REP_gold_reserve": "KR:generic_seize_money",
 "RUS_PREP_REP_cadet_schools": "KX:RUS_Junkers_Guards_School",
 "RUS_PREP_REP_emergency_powers": "KX:RUS_Emergency_Powers",
 "RUS_PREP_RED_underground_cells": "KX:RUS_Revolutionary_Front",
 "RUS_PREP_RED_red_guard": "KR:generic_red_guard",
 "RUS_PREP_RED_ural_workers": "KX:RUS_Complexes_Urals",
 "RUS_PREP_RED_arms_caches": "KX:RUS_Ingraining_Combat_Squads",
 "RUS_PREP_RED_revcom": "KX:RUS_Panic_In_Petrograd",
 "RUS_PREP_BLK_blackshirts": "KX:RUS_Revive_Blackhundredists",
 "RUS_PREP_BLK_cossack_atamans": "KX:RUS_Black_Horse",
 "RUS_PREP_BLK_officer_union": "KX:RUS_Deal_With_Conservative_Officers",
 "RUS_PREP_BLK_don_arsenal": "KX:RUS_Order_Workshops",
 "RUS_PREP_BLK_vozhd_order": "KX:RUS_True_Heir_Of_Vozhd",
})

def find(ref):
    src, stem = ref.split(":", 1)
    for ext in (".png", ".dds", ".tga"):
        p = os.path.join(SRC[src], stem + ext)
        if os.path.exists(p): return p
    hits = glob.glob(os.path.join(SRC[src], "**", stem + ".*"), recursive=True)
    return hits[0] if hits else None

OUT = f"{M}/gfx/interface/goals/rus_kr"
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(f"{OUT}/*.dds"): os.remove(f)
sprites, miss, used = {}, [], {}
for fid, ref in I.items():
    p = find(ref)
    if not p: miss.append(f"{fid} -> {ref}"); continue
    key = re.sub(r"\W", "_", ref.split(":", 1)[1]).lower()
    if key not in used:
        im = Image.open(p).convert("RGBA")
        if im.width > 100 or im.height > 92:   # к размеру ванильных иконок фокусов (~94x86)
            im.thumbnail((100, 92), Image.LANCZOS)
        im.save(f"{OUT}/{key}.dds")
        used[key] = True
    sprites[fid] = f"GFX_goal_rus_kr_{key}"

g = "spriteTypes = {\n"
for key in sorted(used):
    g += f'\tspriteType = {{\n\t\tname = "GFX_goal_rus_kr_{key}"\n\t\ttexturefile = "gfx/interface/goals/rus_kr/{key}.dds"\n\t}}\n'
g += "}\n"
os.makedirs(f"{M}/interface", exist_ok=True)
open(f"{M}/interface/RUS_kr_goals.gfx", "w", encoding="utf-8").write(g)

# Блеск доступного фокуса: без спрайта <имя>_shine доступный фокус показывается как «?»
def anim(tex, rot):
    return (f'\t\tanimation = {{\n\t\t\tanimationmaskfile = "{tex}"\n\t\t\tanimationtexturefile = "gfx/interface/goals/shine_overlay.dds"\n'
            f'\t\t\tanimationrotation = {rot}\n\t\t\tanimationlooping = no\n\t\t\tanimationtime = 0.75\n\t\t\tanimationdelay = 0\n'
            f'\t\t\tanimationblendmode = "add"\n\t\t\tanimationtype = "scrolling"\n\t\t\tanimationrotationoffset = {{ x = 0.0 y = 0.0 }}\n'
            f'\t\t\tanimationtexturescale = {{ x = 1.0 y = 1.0 }}\n\t\t}}\n')
g = "spriteTypes = {\n"
for key in sorted(used):
    tex = f"gfx/interface/goals/rus_kr/{key}.dds"
    g += (f'\tSpriteType = {{\n\t\tname = "GFX_goal_rus_kr_{key}_shine"\n\t\ttexturefile = "{tex}"\n\t\teffectFile = "gfx/FX/buttonstate.lua"\n'
          + anim(tex, "-90.0") + anim(tex, "90.0") + "\t\tlegacy_lazy_load = no\n\t}\n")
g += "}\n"
open(f"{M}/interface/RUS_kr_goals_shine.gfx", "w", encoding="utf-8").write(g)

n = 0
for f in glob.glob(f"{M}/common/national_focus/*.txt"):
    s = open(f, encoding="utf-8-sig").read()
    def rep(m):
        global n
        fid = m.group(1)
        if fid not in sprites: return m.group(0)
        n += 1
        return f"{m.group(0).split('icon =')[0]}icon = {sprites[fid]}"
    s2 = re.sub(r"id = (\w+)\n\t*icon = \w+", rep, s)
    if s2 != s: open(f, "w", encoding="utf-8").write(s2)
print(f"kr_icons: {len(used)} icons, {n} focuses patched, missing {len(miss)}")
for x in miss: print("  MISSING", x)
