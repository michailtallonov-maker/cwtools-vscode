import sys, os, random, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
OUT = sys.argv[1]
S = 3
W, H = 156*S, 210*S

def grad_bg(top, bot):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y/H
        d.line([(0,y),(W,y)], fill=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3)))
    # виньетка
    v = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(v)
    dv.ellipse([-W*0.3, -H*0.2, W*1.3, H*1.1], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(60))
    return Image.composite(im, Image.new("RGB",(W,H),(8,8,10)), v)

def shade(c, k):
    return tuple(max(0,min(255,int(x*k))) for x in c)

def ellipse_grad(d, box, col, light=1.25, steps=18):
    x0,y0,x1,y1 = box
    for i in range(steps):
        t = i/steps
        k = 0.85 + (light-0.85)*t
        dx = (x1-x0)*t*0.35; dy = (y1-y0)*t*0.30
        d.ellipse([x0+dx*0.8, y0+dy*0.6, x1-dx*1.2, y1-dy*1.4], fill=shade(col,k))

def portrait(spec):
    rnd = random.Random(spec["seed"])
    im = grad_bg(spec["bg"][0], spec["bg"][1]).convert("RGBA")
    d = ImageDraw.Draw(im)
    skin = spec.get("skin", (226,190,160))
    cx = W//2
    hy = int(H*0.37)       # центр головы
    hw, hh = int(W*0.25), int(H*0.21)
    # --- туловище ---
    body = spec["body"]
    bc = spec["body_col"]
    d.polygon([(cx-W*0.48,H),(cx-W*0.40,H*0.70),(cx-W*0.14,H*0.60),(cx+W*0.14,H*0.60),(cx+W*0.40,H*0.70),(cx+W*0.48,H)], fill=bc)
    # свет на плечах
    d.polygon([(cx-W*0.40,H*0.70),(cx-W*0.14,H*0.60),(cx-W*0.10,H*0.66),(cx-W*0.34,H*0.76)], fill=shade(bc,1.25))
    # шея
    d.rectangle([cx-W*0.075, hy+hh*0.6, cx+W*0.075, H*0.64], fill=shade(skin,0.85))
    if body == "suit":
        d.polygon([(cx-W*0.12,H*0.60),(cx,H*0.80),(cx+W*0.12,H*0.60)], fill=(240,238,230))
        d.polygon([(cx-W*0.03,H*0.63),(cx+W*0.03,H*0.63),(cx+W*0.02,H*0.80),(cx,H*0.84),(cx-W*0.02,H*0.80)], fill=spec.get("tie",(120,20,30)))
        d.polygon([(cx-W*0.14,H*0.60),(cx-W*0.02,H*0.86),(cx-W*0.20,H*0.72)], fill=shade(bc,0.7))
        d.polygon([(cx+W*0.14,H*0.60),(cx+W*0.02,H*0.86),(cx+W*0.20,H*0.72)], fill=shade(bc,0.7))
    elif body in ("uniform","navy","cossack"):
        d.rectangle([cx-W*0.10, H*0.59, cx+W*0.10, H*0.64], fill=shade(bc,0.8))  # стоячий воротник
        if body == "navy":
            d.polygon([(cx-W*0.12,H*0.60),(cx,H*0.78),(cx+W*0.12,H*0.60)], fill=(240,238,230))
            d.polygon([(cx-W*0.03,H*0.63),(cx+W*0.03,H*0.63),(cx,H*0.80)], fill=(20,20,25))
        for i in range(4):
            yb = H*(0.70+0.07*i)
            d.ellipse([cx-W*0.015, yb, cx+W*0.015, yb+W*0.03], fill=(212,175,55))
        ep = spec.get("epaulette",(212,175,55))
        for sgn in (-1,1):
            x = cx+sgn*W*0.30
            d.polygon([(x-W*0.09,H*0.67),(x+W*0.09,H*0.64),(x+W*0.10,H*0.68),(x-W*0.08,H*0.71)], fill=ep)
        if spec.get("medals"):
            for i in range(3):
                d.rectangle([cx-W*0.30+i*W*0.05, H*0.76, cx-W*0.26+i*W*0.05, H*0.80], fill=[(200,30,30),(30,90,180),(230,200,60)][i])
                d.ellipse([cx-W*0.30+i*W*0.05, H*0.80, cx-W*0.26+i*W*0.05, H*0.84], fill=(212,175,55))
        if body == "cossack":
            for sgn in (-1,1):
                for i in range(4):
                    x = cx+sgn*W*(0.18+0.04*i)
                    d.rectangle([x-W*0.012,H*0.74,x+W*0.012,H*0.86], fill=(200,190,170))
    elif body == "dress":
        d.polygon([(cx-W*0.14,H*0.60),(cx,H*0.70),(cx+W*0.14,H*0.60),(cx+W*0.10,H*0.66),(cx,H*0.74),(cx-W*0.10,H*0.66)], fill=(235,232,225))
        for i in range(7):
            x = cx-W*0.12+i*W*0.04
            d.ellipse([x-W*0.02,H*0.645,x+W*0.02,H*0.685], fill=(240,238,232))
        d.ellipse([cx-W*0.025,H*0.70,cx+W*0.025,H*0.74], fill=(160,140,90))
    elif body == "blackshirt":
        d.polygon([(cx-W*0.12,H*0.60),(cx,H*0.72),(cx+W*0.12,H*0.60)], fill=(30,30,30))
        d.line([(cx,H*0.72),(cx,H)], fill=(10,10,10), width=4)
        d.ellipse([cx+W*0.18,H*0.74,cx+W*0.26,H*0.80], fill=(220,180,40))
    elif body == "leather":
        d.polygon([(cx-W*0.12,H*0.60),(cx,H*0.76),(cx+W*0.12,H*0.60)], fill=(70,40,30))
        d.line([(cx-W*0.02,H*0.76),(cx-W*0.02,H)], fill=(25,15,10), width=5)
        d.polygon([(cx+W*0.20,H*0.72),(cx+W*0.25,H*0.80),(cx+W*0.15,H*0.80)], fill=(200,20,20))

    # --- уши ---
    for sgn in (-1,1):
        d.ellipse([cx+sgn*hw-W*0.035, hy-hh*0.12, cx+sgn*hw+W*0.035, hy+hh*0.30], fill=shade(skin,0.9))
    # --- голова ---
    ellipse_grad(d, [cx-hw, hy-hh, cx+hw, hy+hh], skin)
    # подбородок/челюсть
    d.ellipse([cx-hw*0.8, hy+hh*0.2, cx+hw*0.8, hy+hh*1.05], fill=shade(skin,0.97))
    # --- волосы ---
    hc = spec.get("hair_col",(60,45,35))
    hs = spec.get("hair","short")
    if hs == "short":
        d.chord([cx-hw*1.02, hy-hh*1.08, cx+hw*1.02, hy+hh*0.25], 180, 360, fill=hc)
        d.ellipse([cx-hw*0.85, hy-hh*0.80, cx+hw*0.85, hy-hh*0.30], fill=skin)
        d.rectangle([cx-hw*0.85, hy-hh*0.55, cx+hw*0.85, hy-hh*0.05], fill=None)
    elif hs == "receding":
        d.chord([cx-hw*1.02, hy-hh*1.0, cx+hw*1.02, hy+hh*0.3], 200, 340, fill=hc)
        d.ellipse([cx-hw*0.7, hy-hh*0.98, cx+hw*0.7, hy-hh*0.25], fill=skin)
        for sgn in (-1,1):
            d.ellipse([cx+sgn*hw*0.92-hw*0.15, hy-hh*0.45, cx+sgn*hw*0.92+hw*0.15, hy+hh*0.1], fill=hc)
    elif hs == "bald":
        for sgn in (-1,1):
            d.ellipse([cx+sgn*hw*0.92-hw*0.14, hy-hh*0.35, cx+sgn*hw*0.92+hw*0.14, hy+hh*0.12], fill=hc)
    elif hs == "bushy":
        d.ellipse([cx-hw*1.25, hy-hh*1.30, cx+hw*1.25, hy-hh*0.05], fill=hc)
        d.ellipse([cx-hw*0.80, hy-hh*0.70, cx+hw*0.80, hy-hh*0.05], fill=skin)
    elif hs == "bun":
        d.ellipse([cx-hw*0.55, hy-hh*1.45, cx+hw*0.55, hy-hh*0.80], fill=hc)
        d.chord([cx-hw*1.08, hy-hh*1.10, cx+hw*1.08, hy+hh*0.35], 180, 360, fill=hc)
        for sgn in (-1,1):
            d.ellipse([cx+sgn*hw*0.85-hw*0.25, hy-hh*0.6, cx+sgn*hw*0.85+hw*0.25, hy+hh*0.25], fill=hc)
        d.ellipse([cx-hw*0.80, hy-hh*0.75, cx+hw*0.80, hy-hh*0.20], fill=skin)
    elif hs == "crew":
        d.chord([cx-hw*1.0, hy-hh*1.06, cx+hw*1.0, hy+hh*0.1], 180, 360, fill=hc)
        d.rectangle([cx-hw*0.82, hy-hh*0.62, cx+hw*0.82, hy-hh*0.47], fill=hc)
    elif hs == "swept":
        d.chord([cx-hw*1.05, hy-hh*1.12, cx+hw*1.05, hy+hh*0.2], 180, 360, fill=hc)
        d.polygon([(cx-hw*0.9,hy-hh*0.55),(cx+hw*0.6,hy-hh*0.95),(cx+hw*0.95,hy-hh*0.45)], fill=hc)
    # фуражка / папаха
    cap = spec.get("cap")
    if cap == "peaked":
        cc = spec.get("cap_col",(70,80,60))
        d.ellipse([cx-hw*1.15, hy-hh*1.30, cx+hw*1.15, hy-hh*0.65], fill=cc)
        d.rectangle([cx-hw*1.0, hy-hh*0.95, cx+hw*1.0, hy-hh*0.62], fill=shade(cc,0.85))
        d.rectangle([cx-hw*1.0, hy-hh*0.80, cx+hw*1.0, hy-hh*0.70], fill=spec.get("band",(160,30,30)))
        d.chord([cx-hw*0.85, hy-hh*0.80, cx+hw*0.85, hy-hh*0.45], 0, 180, fill=(20,20,20))
        d.ellipse([cx-W*0.025, hy-hh*0.90, cx+W*0.025, hy-hh*0.72], fill=(212,175,55))
    elif cap == "papakha":
        d.rounded_rectangle([cx-hw*1.08, hy-hh*1.40, cx+hw*1.08, hy-hh*0.60], radius=int(hw*0.35), fill=(50,45,40))
        for i in range(260):
            x = rnd.uniform(cx-hw*1.0, cx+hw*1.0); y = rnd.uniform(hy-hh*1.32, hy-hh*0.66)
            d.ellipse([x-4,y-4,x+4,y+4], fill=shade((50,45,40), rnd.uniform(0.7,1.4)))
    # --- брови, глаза ---
    bcol = spec.get("brow_col", shade(hc,0.9))
    ey = hy - hh*0.10
    for sgn in (-1,1):
        ex = cx + sgn*hw*0.42
        d.line([(ex-hw*0.22, ey-hh*0.16+sgn*0), (ex+hw*0.22, ey-hh*0.19)], fill=bcol, width=int(S*(2 if spec.get("female") else 3)))
        d.ellipse([ex-hw*0.16, ey-hh*0.06, ex+hw*0.16, ey+hh*0.07], fill=(245,240,235))
        d.ellipse([ex-hw*0.07, ey-hh*0.05, ex+hw*0.07, ey+hh*0.06], fill=spec.get("eye",(70,90,110)))
        d.ellipse([ex-hw*0.03, ey-hh*0.02, ex+hw*0.03, ey+hh*0.03], fill=(10,10,10))
        d.line([(ex-hw*0.17, ey-hh*0.06),(ex+hw*0.17, ey-hh*0.06)], fill=shade(skin,0.6), width=S*2)
    # нос
    d.line([(cx+hw*0.02, ey), (cx+hw*0.08, hy+hh*0.25), (cx-hw*0.06, hy+hh*0.30)], fill=shade(skin,0.70), width=S*2)
    d.ellipse([cx-hw*0.14, hy+hh*0.22, cx+hw*0.14, hy+hh*0.34], fill=shade(skin,0.92))
    # рот
    my = hy + hh*0.52
    d.line([(cx-hw*0.24, my), (cx+hw*0.24, my)], fill=(170,80,80) if spec.get("female") else (140,70,65), width=S*(3 if spec.get("female") else 2))
    # морщины
    if spec.get("old"):
        for sgn in (-1,1):
            d.arc([cx+sgn*hw*0.30-hw*0.18, hy+hh*0.15, cx+sgn*hw*0.30+hw*0.18, hy+hh*0.65], 90 if sgn>0 else 0, 180 if sgn>0 else 90, fill=shade(skin,0.75), width=S)
        d.line([(cx-hw*0.4, hy-hh*0.55),(cx+hw*0.4, hy-hh*0.55)], fill=shade(skin,0.82), width=S)
    # --- усы / борода ---
    fc = spec.get("facial_col", hc)
    fh = spec.get("facial", [])
    if "full_beard" in fh:
        d.chord([cx-hw*0.95, hy+hh*0.05, cx+hw*0.95, hy+hh*1.30], 0, 180, fill=fc)
        d.ellipse([cx-hw*0.30, my-hh*0.10, cx+hw*0.30, my+hh*0.10], fill=(140,70,65))
    if "goatee" in fh:
        d.polygon([(cx-hw*0.32, my+hh*0.05),(cx+hw*0.32, my+hh*0.05),(cx+hw*0.12, hy+hh*1.25),(cx,hy+hh*1.35),(cx-hw*0.12, hy+hh*1.25)], fill=fc)
    if "short_beard" in fh:
        d.chord([cx-hw*0.80, hy+hh*0.30, cx+hw*0.80, hy+hh*1.12], 0, 180, fill=fc)
    if "mustache" in fh:
        d.polygon([(cx-hw*0.45, my+hh*0.02),(cx-hw*0.05, my-hh*0.14),(cx+hw*0.05, my-hh*0.14),(cx+hw*0.45, my+hh*0.02),(cx, my-hh*0.04)], fill=fc)
    if "big_mustache" in fh:
        d.polygon([(cx-hw*0.65, my+hh*0.10),(cx-hw*0.05, my-hh*0.16),(cx+hw*0.05, my-hh*0.16),(cx+hw*0.65, my+hh*0.10),(cx, my-hh*0.02)], fill=fc)
    if "small_mustache" in fh:
        d.rectangle([cx-hw*0.20, my-hh*0.12, cx+hw*0.20, my-hh*0.03], fill=fc)
    # --- очки ---
    gl = spec.get("glasses")
    if gl:
        for sgn in (-1,1):
            ex = cx + sgn*hw*0.42
            r = hw*0.21
            d.ellipse([ex-r, ey-r*0.85, ex+r, ey+r*0.85], outline=(30,30,30) if gl=="round" else (190,170,90), width=S*2)
        d.line([(cx-hw*0.21, ey),(cx+hw*0.21, ey)], fill=(30,30,30), width=S*2)
    # --- финальная обработка: мазки, зерно, тон ---
    im = im.convert("RGB").filter(ImageFilter.GaussianBlur(1.4))
    noise = Image.effect_noise((W,H), 18).convert("RGB")
    im = ImageChops.blend(im, ImageChops.multiply(im, noise.point(lambda v: 200+v//4)), 0.35)
    tone = Image.new("RGB",(W,H), spec.get("tone",(200,170,120)))
    im = ImageChops.blend(im, ImageChops.multiply(im, tone), 0.25)
    # рамка
    d2 = ImageDraw.Draw(im)
    d2.rectangle([0,0,W-1,H-1], outline=(25,22,18), width=S*3)
    large = im.resize((156,210), Image.LANCZOS)
    return large

DEM = ((70,90,130),(25,30,45)); NEU = ((110,105,95),(35,33,30)); FAS = ((60,55,40),(15,12,10)); COM = ((140,40,35),(40,12,10)); MIL = ((95,100,85),(30,32,25)); SEA = ((50,70,100),(15,20,35))
P = {
 "RUS_pavel_milyukov":   dict(seed=1, bg=DEM, body="suit", body_col=(45,45,55), hair="bald", hair_col=(230,230,225), facial=["big_mustache"], facial_col=(235,235,230), glasses="pince", old=True, eye=(90,90,90)),
 "RUS_alexander_kerensky": dict(seed=2, bg=DEM, body="suit", body_col=(60,55,50), hair="crew", hair_col=(120,120,115), old=True, tie=(30,30,30)),
 "RUS_sergey_maslov":    dict(seed=3, bg=NEU, body="suit", body_col=(70,60,45), hair="swept", hair_col=(80,65,50), facial=["mustache","short_beard"], facial_col=(95,80,65), tie=(40,80,40)),
 "RUS_vasily_shulgin":   dict(seed=4, bg=NEU, body="suit", body_col=(35,35,40), hair="receding", hair_col=(150,150,145), facial=["big_mustache"], facial_col=(170,170,165), old=True),
 "RUS_konstantin_rodzaevsky": dict(seed=5, bg=FAS, body="blackshirt", body_col=(25,25,25), hair="swept", hair_col=(40,30,25), tone=(190,175,140)),
 "RUS_leon_trotsky":     dict(seed=6, bg=COM, body="leather", body_col=(55,35,25), hair="bushy", hair_col=(55,50,50), facial=["mustache","goatee"], facial_col=(50,45,45), glasses="round", tone=(210,160,130)),
 "RUS_anton_denikin":    dict(seed=7, bg=MIL, body="uniform", body_col=(105,105,80), hair="bald", hair_col=(170,170,165), facial=["mustache","goatee"], facial_col=(200,200,195), medals=True, old=True),
 "RUS_mikhail_tukhachevsky": dict(seed=8, bg=MIL, body="uniform", body_col=(95,100,75), hair="swept", hair_col=(45,35,30), cap="peaked", medals=True),
 "RUS_pyotr_krasnov":    dict(seed=9, bg=MIL, body="cossack", body_col=(60,70,90), hair="short", hair_col=(170,170,170), facial=["big_mustache"], facial_col=(200,200,200), cap="papakha", old=True),
 "RUS_nikolai_golovin":  dict(seed=10, bg=MIL, body="uniform", body_col=(90,95,75), hair="receding", hair_col=(110,100,90), facial=["small_mustache"], facial_col=(100,90,80), glasses="pince", medals=True),
 "RUS_alexander_nemitts": dict(seed=12, bg=SEA, body="navy", body_col=(28,32,55), hair="receding", hair_col=(150,140,130), facial=["mustache","short_beard"], facial_col=(160,150,140), medals=True, old=True, tone=(170,180,200)),
 "RUS_alexander_kolchak": dict(seed=11, bg=SEA, body="navy", body_col=(25,30,50), hair="short", hair_col=(35,30,30), cap="peaked", cap_col=(20,22,35), band=(20,20,25), medals=True, tone=(170,180,200)),
}
if len(sys.argv) > 3:
    import json
    def tup(v):
        if isinstance(v, list) and v and isinstance(v[0], (int, float)): return tuple(v)
        if isinstance(v, list): return [tup(x) if isinstance(x, list) and x and isinstance(x[0], list) else (tuple(x) if isinstance(x, list) and x and isinstance(x[0], (int,float)) else x) for x in v]
        return v
    for k, sp in [kv for f in sys.argv[3:] for kv in json.load(open(f)).items()]:
        sp = {kk: (tuple(tuple(c) for c in vv) if kk == "bg" else tup(vv)) for kk, vv in sp.items()}
        P[k] = sp
lg = os.path.join(OUT, "gfx/leaders/RUS"); sm = os.path.join(lg, "small")
os.makedirs(sm, exist_ok=True)
prev = []
for k, spec in P.items():
    im = portrait(spec)
    im.convert("RGBA").save(os.path.join(lg, f"{k}.dds"))
    # маленький (советники / генералы): 65x67, по голове
    crop = im.crop((18, 20, 138, 144)).resize((65,67), Image.LANCZOS)
    crop.convert("RGBA").save(os.path.join(sm, f"{k}.dds"))
    prev.append(im)
rows = (len(prev)+7)//8
sheet = Image.new("RGB", (156*8, 210*rows), (0,0,0))
for i, im in enumerate(prev): sheet.paste(im, ((i%8)*156, (i//8)*210))
sheet.save(sys.argv[2])
