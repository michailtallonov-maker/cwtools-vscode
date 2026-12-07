"""Союзники РДФР: Монголия и Тува (история, партии, названия, флаги) и дружба с Финляндией.
Всё задаётся в файлах истории, а не стартовым эффектом, чтобы точно сработало с первого дня.
Запуск: python3 -I tools/allies.py democratic_russia <ванильная папка HoI4>"""
import sys, os, re
from PIL import Image, ImageDraw
M, V = sys.argv[1], sys.argv[2]

def w(path, text, bom=False):
    p = f"{M}/{path}"; os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig" if bom else "utf-8").write(text)

def drop_blocks(s, pred):
    """Удаляет блоки верхнего уровня `ключ = { ... }`, для которых pred(текст) истинно."""
    out, i, n = [], 0, len(s)
    while i < n:
        m = re.compile(r"^[ \t]*([\w.]+)[ \t]*=[ \t]*\{", re.M).search(s, i)
        if not m:
            out.append(s[i:]); break
        depth, j = 0, m.end() - 1
        while j < n:
            if s[j] == "{": depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0: break
            j += 1
        blk = s[m.start():j + 1]
        out.append(s[i:m.start()])
        if not pred(m.group(1), blk): out.append(blk)
        i = j + 1
    return "".join(out)

L = {}
ALLY = {
 "MON": dict(file="MON - Mongolia.txt",
    name="Монгольская Республика", adj="монгольский",
    parties={"democratic": ("Монгольская народная партия", "МНП"),
             "neutrality": ("Партия буддийского духовенства", "Ламы"),
             "communism": ("Монгольская народно-революционная партия", "МНРП"),
             "fascism": ("Панмонгольская партия", "Панмонголисты")},
    pop="democratic = 62 neutrality = 23 communism = 15",
    leaders=["MON_RUS_peljidiin_genden", "MON_RUS_tseren_ochiryn_dambadorj"]),
 "TAN": dict(file="TAN - Tannu Tuva.txt",
    name="Тувинская Республика", adj="тувинский",
    parties={"democratic": ("Тувинская народная партия", "ТНП"),
             "neutrality": ("Ламы и нойоны", "Нойоны"),
             "communism": ("Тувинская народно-революционная партия", "ТНРП"),
             "fascism": ("Союз урянхайских нойонов", "Нойоны-националисты")},
    pop="democratic = 70 neutrality = 20 communism = 10",
    leaders=["TAN_RUS_donggak_kuular", "TAN_RUS_buyan_badyrgy"]),
}
for tag, a in ALLY.items():
    s = open(f"{V}/history/countries/{a['file']}", encoding="utf-8-sig").read()
    # убираем ванильную политику (коммунизм, Чойбалсан и т. п.)
    s = drop_blocks(s, lambda k, b: k in ("set_politics", "set_popularities"))
    s = drop_blocks(s, lambda k, b: re.match(r"\d+\.\d+\.\d+$", k) and ("add_country_leader_role" in b or "retire_character" in b))
    s = s.rstrip() + "\n\n# --- РДФР: демократический союзник ---\n"
    for c in a["leaders"]: s += f"recruit_character = {c}\n"
    s += f"""set_politics = {{
	ruling_party = democratic
	last_election = "1935.6.1"
	election_frequency = 48
	elections_allowed = yes
}}
set_popularities = {{
	{a['pop']}
}}
"""
    w(f"history/countries/{a['file']}", s)
    for ide, (ln, sn) in a["parties"].items():
        L[f"{tag}_{ide}_party"] = sn
        L[f"{tag}_{ide}_party_long"] = ln
    for ide in ("", "_democratic", "_neutrality"):
        L[f"{tag}{ide}"] = a["name"]
        L[f"{tag}{ide}_DEF"] = a["name"]
        L[f"{tag}{ide}_ADJ"] = a["adj"]

# ---------------- флаги ----------------
GOLD, BLUE, RED, WHITE = (255, 205, 0), (0, 102, 178), (196, 30, 58), (255, 255, 255)
def mon_flag(w, h):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for i, c in enumerate((RED, BLUE, RED)):
        d.rectangle([w * i // 3, 0, w * (i + 1) // 3, h], fill=c + (255,))
    cx, u = w / 6, h / 16                     # упрощённый соёмбо в левой полосе
    d.polygon([(cx, 2 * u), (cx - 1.3 * u, 4.5 * u), (cx + 1.3 * u, 4.5 * u)], fill=GOLD + (255,))
    d.ellipse([cx - 1.6 * u, 5 * u, cx + 1.6 * u, 8.2 * u], fill=GOLD + (255,))
    d.rectangle([cx - 2.2 * u, 8.8 * u, cx + 2.2 * u, 9.6 * u], fill=GOLD + (255,))
    d.ellipse([cx - 1.4 * u, 10 * u, cx + 1.4 * u, 12.8 * u], outline=GOLD + (255,), width=max(1, int(u * 0.6)))
    d.rectangle([cx - 2.2 * u, 13.2 * u, cx + 2.2 * u, 14 * u], fill=GOLD + (255,))
    return im
def tan_flag(w, h):
    im = Image.new("RGBA", (w, h), BLUE + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, h * 0.62, w, h], fill=GOLD + (255,))
    d.polygon([(0, 0), (w * 0.42, h * 0.5), (0, h)], fill=WHITE + (255,))
    d.polygon([(0, h * 0.18), (w * 0.28, h * 0.5), (0, h * 0.82)], fill=BLUE + (255,))
    return im
FL = {"MON": mon_flag, "MON_democratic": mon_flag, "MON_neutrality": mon_flag,
      "TAN": tan_flag, "TAN_democratic": tan_flag, "TAN_neutrality": tan_flag}
for sub, (fw, fh) in {"": (82, 52), "medium": (41, 26), "small": (10, 7)}.items():
    d = os.path.join(M, "gfx/flags", sub); os.makedirs(d, exist_ok=True)
    for name, f in FL.items():
        (f(82, 52).resize((fw, fh), Image.LANCZOS) if sub else f(fw, fh)).save(os.path.join(d, name + ".tga"))

# ---------------- Финляндия и союз в истории РДФР ----------------
w("common/opinion_modifiers/RUS_opinion_modifiers.txt", """opinion_modifiers = {
	rus_finland_friendship = {
		value = 80
	}
	rus_petrograd_friendship = {
		value = 25
		trade = yes
	}
	rus_csto_partner = {
		value = 30
	}
}
""")
HF = f"{M}/history/countries/SOV - Soviet union.txt"
h = open(HF, encoding="utf-8").read()
h = re.sub(r"\n# --- РДФР: союзники \(генерируется\) ---.*?# --- конец союзников ---\n", "\n", h, flags=re.S)
h = re.sub(r"\nadd_to_faction = (MON|TAN)\n", "\n", h)
blk = """
# --- РДФР: союзники (генерируется) ---
set_autonomy = {
	target = TAN
	autonomous_state = autonomy_puppet
}
add_to_faction = MON
add_to_faction = TAN
# Финляндия помогла освободить Петроград: дружба, пакт о ненападении и гарантия независимости
add_opinion_modifier = { target = FIN modifier = rus_finland_friendship }
FIN = {
	add_opinion_modifier = { target = SOV modifier = rus_finland_friendship }
}
diplomatic_relation = { country = FIN relation = non_aggression_pact active = yes }
give_guarantee = FIN
# Местные эффекты автономий действуют с первого дня
"""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from autonomies import REG, core_or
for r in REG:
    blk += f"every_state = {{\n\tlimit = {{ {core_or(r)} is_owned_by = SOV NOT = {{ has_dynamic_modifier = {{ modifier = rus_autonomy_{r} }} }} }}\n\tadd_dynamic_modifier = {{ modifier = rus_autonomy_{r} }}\n}}\n"
blk += "# --- конец союзников ---\n"
assert "create_faction_from_template = faction_template_rus_free_peoples\n" in h
h = h.replace("create_faction_from_template = faction_template_rus_free_peoples\n",
              "create_faction_from_template = faction_template_rus_free_peoples\n" + blk, 1)
open(HF, "w", encoding="utf-8").write(h)

for lang in ("russian", "english"):
    w(f"localisation/{lang}/replace/rus_allies_l_{lang}.yml", f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in L.items()), bom=True)
print("allies ok", len(L))
