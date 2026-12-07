"""Экран выбора страны: блок РДФР в закладках 1936 и 1939 (идеология, духи, главные фокуса путей) и текст предыстории.
Берёт ванильные файлы закладок и заменяет в них все блоки "SOV" одним своим.
Запуск: python3 -I tools/bookmarks.py democratic_russia <ванильная папка HoI4>"""
import sys, os, re
M, V = sys.argv[1], sys.argv[2]

IDEAS = ["rus_february_legacy", "rus_fragile_republic", "rus_civil_war_scars"]
# пути: демократия (Учредительное собрание), красные, чёрные
FOCUSES = ["RUS_constituent_assembly", "RUS_red_threat", "RUS_national_union_rises"]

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

HIST = (
 "Двадцать лет назад, в феврале 1917 года, петроградский гарнизон перешёл на сторону восставших, и самодержавие пало. "
 "Николай II отрёкся от престола, и Временное правительство выслало его с семьёй в Данию. §YВ этом мире Романовы пережили революцию§!: "
 "бывший император до сих пор живёт в Копенгагене, и монархисты не забыли о нём.\n\n"
 "В октябре большевики попытались захватить власть, но переворот провалился. В 1918 году Красную гвардию разгромили, "
 "финские добровольцы помогли освободить Петроград, а Учредительное собрание приняло Конституцию и провозгласило "
 "Российскую Демократическую Федеративную Республику. Польша, Финляндия и Прибалтика ушли, Ленин умер в эмиграции.\n\n"
 "Республика выстояла, но она слаба. Земельная реформа не завершена, министры сменяются каждые полгода, процветает коррупция, "
 "окраины требуют автономии. Президент Керенский держится на коалиции правых эсеров и Кадетов. В подполье ждут своего часа "
 "Коммунисты России Троцкого, на улицах маршируют чернорубашечники Национального Союза Родзаевского.\n\n"
 "§YПУТИ§!\n"
 "§GДемократия§! — «Верность Учредительному собранию»: выборы 1937, 1941 и 1945 годов (Кадеты, правые эсеры, аграрии или ВПС), "
 "реформы, федерация и автономии, «Союз Свободных Народов», ОДКБ или Союзники.\n"
 "§RКрасный путь§! — «Тени Октября» и «Последний конец»: гражданская война трёх сторон. Возглавьте Советскую Россию Троцкого, "
 "а после победы — съезд партии и выбор клики: Троцкий, Зиновьев или Бухарин.\n"
 "§OФашистский путь§! — возглавьте Российское государство Родзаевского. После победы — Национальное государство Таборицкого "
 "или Земский собор, который вернёт на трон Николая II."
)
def esc(v): return v.replace("\n", "\\n").replace('"', "'")
for lang in ("russian", "english"):
    p = f"{M}/localisation/{lang}/replace/rus_bookmarks_l_{lang}.yml"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8-sig").write(
        f'l_{lang}:\n SOV_GATHERING_STORM_DESC:0 "{esc(HIST)}"\n SOV_BLITZKRIEG_DESC:0 "{esc(HIST)}"\n')
print("bookmarks: ok")
