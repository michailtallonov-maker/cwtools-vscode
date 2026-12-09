#!/usr/bin/env python3
"""Оптимизация скриптов мода против фризов (запускается последним в цепочке).

1. Решения с целями (target_trigger / state_target) без target_root_trigger игра каждый день
   перебирает по всем странам или всем штатам мира — даже когда решение скрыто. Каждому такому
   решению добавляется target_root_trigger с условием видимости (visible самого решения или его
   категории): пока оно ложно, цели не перебираются вовсе.
2. Стратегии ИИ (common/ai_strategy) проверяются у всех стран: в enable дешёвая проверка
   глобального флага ставится первой.

Запуск:  python3 -I tools/optimize.py democratic_russia
"""
import sys, os, re, glob

M = sys.argv[1]

def block_end(s, i):
    """индекс закрывающей скобки блока, открытого первой '{' начиная с i"""
    i = s.index("{", i); d = 0
    while True:
        c = s[i]
        if c == "{": d += 1
        elif c == "}":
            d -= 1
            if d == 0: return i
        i += 1

def children(s, a, z, indent):
    """блоки `name = {` с данным отступом внутри s[a:z]: [(name, start, end)]"""
    out = []
    for m in re.finditer(r"^" + indent + r"(\w+) = \{", s[a:z], re.M):
        st = a + m.start()
        out.append((m.group(1), st, block_end(s, st)))
    # вложенные совпадения с тем же отступом невозможны: отступ задаёт глубину
    return out

def inner(s, name, a, z, indent):
    m = re.search(r"^" + indent + name + r" = \{", s[a:z], re.M)
    if not m: return None
    st = a + m.start(); e = block_end(s, st)
    return s[s.index("{", st) + 1:e].strip()

# visible категорий
CAT_VIS = {}
for f in glob.glob(f"{M}/common/decisions/categories/*.txt"):
    s = open(f, encoding="utf-8-sig").read()
    for name, a, z in children(s, 0, len(s), ""):
        v = inner(s, "visible", a, z, "\t")
        if v: CAT_VIS[name] = v

n_root = 0
for f in sorted(glob.glob(f"{M}/common/decisions/*.txt")):
    s = open(f, encoding="utf-8-sig").read()
    edits = []
    for cat, ca, cz in children(s, 0, len(s), ""):
        for dec, da, dz in children(s, ca, cz, "\t"):
            body = s[da:dz]
            if "target_root_trigger" in body: continue
            if not re.search(r"^\t\t(target_trigger|state_target) = ", body, re.M): continue
            vis = inner(s, "visible", da, dz, "\t\t")
            if not vis or "FROM" in vis: vis = CAT_VIS.get(cat)   # visible решения может смотреть на цель
            if not vis or "FROM" in vis: continue
            m = re.search(r"^\t\t(state_target|target_trigger) = ", body, re.M)
            pos = da + m.start()
            ls_ = vis.split("\n")
            ind = min((len(l) - len(l.lstrip("\t")) for l in ls_[1:] if l.strip()), default=0)
            vis = "\n".join("\t\t\t" + (l.strip() if k == 0 else l[ind:].rstrip()) for k, l in enumerate(ls_) if l.strip())
            edits.append((pos, f"\t\t# перебор целей только когда решение видимо (tools/optimize.py)\n"
                               f"\t\ttarget_root_trigger = {{\n{vis}\n\t\t}}\n"))
    for pos, txt in sorted(edits, reverse=True):
        s = s[:pos] + txt + s[pos:]
    if edits:
        open(f, "w", encoding="utf-8").write(s); n_root += len(edits)

# стратегии ИИ: глобальный флаг — первым
n_ai = 0
for f in glob.glob(f"{M}/common/ai_strategy/RUS_*.txt"):
    s = open(f, encoding="utf-8-sig").read()
    def reorder(m):
        global n_ai
        lines = [l for l in m.group(2).split("\n") if l.strip()]
        flags = [l for l in lines if "has_global_flag" in l]
        rest = [l for l in lines if "has_global_flag" not in l]
        if flags and lines[0] not in flags: n_ai += 1
        return m.group(1) + "\n".join(flags + rest) + "\n\t}"
    s2 = re.sub(r"(\tenable = \{\n)(.*?)\n\t\}", reorder, s, flags=re.S)
    if s2 != s: open(f, "w", encoding="utf-8").write(s2)

print(f"optimize: target_root_trigger +{n_root}, ai_strategy reordered {n_ai}")
