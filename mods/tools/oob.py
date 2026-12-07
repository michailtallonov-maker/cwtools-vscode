# Сухопутный ОВБ РДФР: копии ванильных SOV_1936 / SOV_1936_nsb без шаблона и дивизий НКВД.
# Запуск: python3 tools/oob.py democratic_russia <папка с ванильными файлами игры>
import sys, re, os
M, VAN = sys.argv[1], sys.argv[2]

def blocks(text, start_re):
    """Найти блоки «ключ = { ... }» с учётом вложенности (без учёта скобок в комментариях)."""
    for m in re.finditer(start_re, text):
        i = text.index("{", m.start()); d = 0; j = i
        while j < len(text):
            c = text[j]
            if c == "#":
                j = text.find("\n", j); j = len(text) if j < 0 else j; continue
            if c == "{": d += 1
            elif c == "}":
                d -= 1
                if d == 0: break
            j += 1
        yield m.start(), j + 1

def strip_nkvd(text):
    cut = []
    for a, b in blocks(text, r"(?m)^\s*division_template\s*=\s*\{"):
        if re.search(r'name\s*=\s*"[^"]*NKVD', text[a:b]): cut.append((a, b))
    for a, b in blocks(text, r"(?m)^\s*division\s*=\s*\{"):
        if re.search(r'division_template\s*=\s*"[^"]*NKVD', text[a:b]): cut.append((a, b))
    for a, b in sorted(cut, reverse=True):
        # вместе с комментарием-хвостом на той же строке
        e = text.find("\n", b); e = len(text) if e < 0 else e
        text = text[:a] + text[e:]
    text = re.sub(r"(?m)^[ \t]*#[^\n]*NKVD[^\n]*\n", "", text)
    return text, len(cut)

for src, dst in (("SOV_1936", "RUS_1936"), ("SOV_1936_nsb", "RUS_1936_nsb")):
    t = open(f"{VAN}/history/units/{src}.txt", encoding="utf-8-sig").read()
    t, n = strip_nkvd(t)
    assert "NKVD" not in t, src
    hdr = f"# Сухопутный ОВБ РДФР: ванильный {src} без пограничных дивизий НКВД (генерируется tools/oob.py)\n"
    open(f"{M}/history/units/{dst}.txt", "w", encoding="utf-8").write(hdr + t)
    print(dst, "removed blocks:", n)

hf = f"{M}/history/countries/SOV - Soviet union.txt"
h = open(hf, encoding="utf-8").read()
h = h.replace('set_oob = "SOV_1936"\n', 'set_oob = "RUS_1936"\n').replace('set_oob = "SOV_1936_nsb"', 'set_oob = "RUS_1936_nsb"')
open(hf, "w", encoding="utf-8").write(h)
