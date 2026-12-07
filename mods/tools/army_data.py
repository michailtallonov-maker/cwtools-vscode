# Общие данные армейского дебаффа «Военная дезорганизация» и устаревшей авиации
# var: (модификатор, старт, подпись)
AD = {
 "rus_ad_org":    ("army_org_factor", -0.15, "организация армии"),
 "rus_ad_atk":    ("army_attack_factor", -0.10, "атака"),
 "rus_ad_def":    ("army_defence_factor", -0.10, "оборона"),
 "rus_ad_train":  ("training_time_factor", 0.25, "время обучения"),
 "rus_ad_xp":     ("experience_gain_army_factor", -0.20, "получение армейского опыта"),
 "rus_ad_cmd":    ("command_power_gain_mult", -0.25, "получение командования"),
 "rus_ad_supply": ("supply_consumption_factor", 0.10, "потребление снабжения"),
 "rus_ad_mp":     ("conscription_factor", -0.10, "призыв"),
 "rus_ad_fas":    ("fascism_drift", 0.02, "рост популярности фашизма"),
 "rus_ad_pp":     ("political_power_factor", -0.05, "политическая власть (военные долги)"),
 "rus_ad_cg":     ("consumer_goods_factor", 0.05, "потребительские товары (военные долги)"),
}
AO = {
 "rus_ao_atk": ("air_attack_factor", -0.15, "атака авиации"),
 "rus_ao_def": ("air_defence_factor", -0.10, "защита авиации"),
 "rus_ao_acc": ("air_accidents_factor", 0.20, "аварийность"),
}
# фокус: [(переменная, изменение)] — каждое изменение улучшает показатель
STEPS = {
 "RUS_army_reform":           [("rus_ad_org", 0.03), ("rus_ad_cmd", 0.05)],
 "RUS_general_staff_academy": [("rus_ad_xp", 0.10), ("rus_ad_fas", -0.01)],
 "RUS_general_staff":         [("rus_ad_org", 0.03), ("rus_ad_cmd", 0.10)],
 "RUS_rearmament":            [("rus_ad_atk", 0.03)],
 "RUS_federal_army":          [("rus_ad_mp", 0.10), ("rus_ad_def", 0.05)],
 "RUS_officer_corps":         [("rus_ad_org", 0.04), ("rus_ad_xp", 0.10), ("rus_ad_fas", -0.01)],
 "RUS_artillery_school":      [("rus_ad_atk", 0.04)],
 "RUS_land_doctrine":         [("rus_ad_org", 0.05), ("rus_ad_def", 0.05)],
 "RUS_motorization":          [("rus_ad_supply", -0.05)],
 "RUS_supply_service":        [("rus_ad_supply", -0.05), ("rus_ad_train", -0.10)],
 "RUS_training_camps":        [("rus_ad_train", -0.15), ("rus_ad_cmd", 0.10)],
 "RUS_mechanized_army":       [("rus_ad_atk", 0.03)],
 # гражданская война (частично снимают дезорганизацию; лишнее обрезается до нуля)
 "RUS_CW_army_council":       [("rus_ad_cmd", 0.05)],
 "RUS_CW_officer_mobilization": [("rus_ad_org", 0.03), ("rus_ad_fas", -0.01)],
 "RUS_CW_railway_troops":     [("rus_ad_supply", -0.03)],
 "RUS_CW_supply_lines":       [("rus_ad_supply", -0.02), ("rus_ad_train", -0.05)],
 "RUS_CW_victory_doctrine":   [("rus_ad_atk", 0.03), ("rus_ad_def", 0.03)],
 "RUS_CW_field_aviation":     [("rus_ao_atk", 0.05)],
 # авиация
 "RUS_air_force":             [("rus_ao_atk", 0.05)],
 "RUS_fighter_program":       [("rus_ao_def", 0.05)],
 "RUS_sikorsky_bombers":      [("rus_ao_atk", 0.05)],
 "RUS_air_modernization":     [("rus_ao_atk", 0.05), ("rus_ao_def", 0.05), ("rus_ao_acc", -0.20)],
}
def step(fid): return f"rus_ad_step_{fid} = yes"
