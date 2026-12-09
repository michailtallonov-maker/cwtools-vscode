"""Экран выбора страны: блок РДФР в закладках 1936 и 1939 (идеология, духи, главные фокуса путей) и текст предыстории.
Берёт ванильные файлы закладок и заменяет в них все блоки "SOV" одним своим.
Запуск: python3 -I tools/bookmarks.py democratic_russia <ванильная папка HoI4>"""
import sys, os, re
M, V = sys.argv[1], sys.argv[2]

IDEAS = ["rus_february_legacy", "rus_fragile_republic", "rus_civil_war_scars"]
# пути: демократия (Учредительное собрание), красные, чёрные
FOCUSES = ["RUS_constituent_assembly", "RUS_shadows_of_october", "RUS_PREP_RED_underground_cells"]

def block(hist):
    return (f'\t\t"SOV"={{\n\t\t\thistory = "{hist}"\n\t\t\tideology = democratic\n'
            "\t\t\tideas = {\n" + "".join(f"\t\t\t\t{i}\n" for i in IDEAS) + "\t\t\t}\n"
            "\t\t\tfocuses = {\n" + "".join(f"\t\t\t\t{f}\n" for f in FOCUSES) + "\t\t\t}\n\t\t}\n")

def strip_sov(s):
    """убрать все блоки "SOV"={...}; вернуть текст и позицию первого"""
    first = None
    while True:
        m = re.search(r'\n\t*"SOV"\s*=\s*\{', s)
        if not m: return s, first
        d, i = 0, s.index("{", m.start())
        while True:
            if s[i] == "{": d += 1
            elif s[i] == "}":
                d -= 1
                if d == 0: break
            i += 1
        if first is None: first = m.start() + 1
        s = s[:m.start() + 1] + s[i + 1:].lstrip(" \t").lstrip("\n")

os.makedirs(f"{M}/common/bookmarks", exist_ok=True)
for fn, hist in (("the_gathering_storm.txt", "SOV_GATHERING_STORM_DESC"), ("blitzkrieg.txt", "SOV_BLITZKRIEG_DESC")):
    s = open(f"{V}/common/bookmarks/{fn}", encoding="utf-8-sig").read()
    s, pos = strip_sov(s)
    if not pos:   # СССР не выделен в этой закладке — файл не переопределяем
        if os.path.exists(f"{M}/common/bookmarks/{fn}"): os.remove(f"{M}/common/bookmarks/{fn}")
        continue
    s = s[:pos] + block(hist) + s[pos:]
    open(f"{M}/common/bookmarks/{fn}", "w", encoding="utf-8").write(s)

HIST = (   # не длиннее ванильного (~550 знаков), иначе текст вылезает за рамку окна выбора страны
 "В 1917 году самодержавие пало, а октябрьский переворот большевиков провалился. Учредительное собрание провозгласило "
 "Российскую Демократическую Федеративную Республику, а Николай II доживает век в Копенгагене.\n\n"
 "Республика выстояла, но она слаба: реформы не завершены, окраины требуют автономии, в подполье ждут своего часа "
 "Коммунисты Троцкого, а на улицах маршируют чернорубашечники Родзаевского.\n\n"
 "§GДемократия§!, §Rкрасный§! или §Oфашистский§! путь — выбор за вами."
)
def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    p = f"{M}/localisation/{lang}/replace/rus_bookmarks_l_{lang}.yml"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig").write(
        f'l_{lang}:\n SOV_GATHERING_STORM_DESC:0 "{esc(HIST)}"\n SOV_BLITZKRIEG_DESC:0 "{esc(HIST)}"\n')
print("bookmarks: ok")
