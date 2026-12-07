import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
M = sys.argv[1]
S = 4; N = 64*S
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TRI = [(255,255,255),(0,57,166),(213,43,30)]
I = {
 "rus_february_legacy": ("tri", "★", (255,215,0)),
 "rus_fragile_republic": ("tri", "⚠", (255,220,60)),
 "rus_civil_war_scars": (((110,90,70),(50,40,30)), "⚔", (220,210,190)),
 "rus_free_press_idea": (((70,90,140),(30,40,70)), "✒", (240,240,230)),
 "rus_kadet_reforms": (((50,80,160),(20,30,80)), "⚖", (255,215,0)),
 "rus_eser_reforms": (((60,130,70),(20,60,30)), "☘", (240,240,200)),
 "rus_federal_state": (((40,70,150),(15,25,70)), "✪", (255,255,255)),
 "rus_red_agitation": (((190,30,30),(80,10,10)), "☭", (255,215,0)),
 "rus_national_union_marches": (((40,40,40),(10,10,10)), "✠", (255,200,0)),
 "rus_second_civil_war_idea": (((140,30,25),(40,10,10)), "⚔", (240,230,210)),
 "rus_defenders_of_the_republic": ("tri", "♜", (40,40,40)),
 "rus_denikin_regime": (((100,105,80),(35,38,28)), "⚑", (255,255,255)),
 "rus_red_guard_idea": (((200,30,30),(90,10,10)), "★", (255,215,0)),
 "rus_black_legion_idea": (((25,25,25),(0,0,0)), "✠", (220,220,220)),
 "rus_foreign_concessions": (((60,120,80),(20,50,30)), "$", (255,215,0)),
 "rus_baku_oil_fields": (((50,50,60),(10,10,15)), "♨", (230,180,60)),
 "rus_economic_miracle_idea": (((170,130,40),(80,55,10)), "⚙", (255,255,240)),
 "rus_general_staff_idea": (((90,95,70),(35,38,25)), "✪", (255,215,0)),
 "rus_army_of_the_republic": ("tri", "⚔", (30,30,30)),
 "rus_army_disarray": (((95,85,70),(35,30,22)), "⚔", (230,60,40)),
 "rus_cw_war_economy": (((120,60,40),(45,20,15)), "⚙", (255,215,0)),
 "rus_cw_victory_doctrine": ("tri", "⚔", (140,20,20)),
 "rus_air_obsolete": (((90,100,120),(30,35,45)), "✈", (230,60,40)),
 "rus_air_force_of_the_republic": ("tri", "✈", (30,30,30)),
 "rus_makarov_legacy": (((30,50,100),(10,15,40)), "⚓", (255,215,0)),
 "rus_ocean_navy": ("tri", "⚓", (30,30,30)),
}
if len(sys.argv) > 3:
    import json
    for k, (bg, g, gc) in json.load(open(sys.argv[3])).items():
        I[k] = ("tri" if bg == "tri" else tuple(tuple(c) for c in bg), g, tuple(gc))
os.makedirs(f"{M}/gfx/interface/ideas", exist_ok=True)
gfx = ["spriteTypes = {"]
prev = Image.new("RGBA", (70*len(I), 70), (60,60,60,255))
for n,(k,(bg,glyph,gc)) in enumerate(I.items()):
    im = Image.new("RGBA", (N,N), (0,0,0,0))
    base = Image.new("RGBA", (N,N))
    d = ImageDraw.Draw(base)
    if bg == "tri":
        for i,c in enumerate(TRI):
            d.rectangle([0, N*i//3, N, N*(i+1)//3], fill=c+(255,))
    else:
        for y in range(N):
            t=y/N; d.line([(0,y),(N,y)], fill=tuple(int(bg[0][j]*(1-t)+bg[1][j]*t) for j in range(3))+(255,))
    # лёгкий блик
    hl = Image.new("RGBA",(N,N),(0,0,0,0)); dh = ImageDraw.Draw(hl)
    dh.ellipse([-N*0.3,-N*0.6,N*1.3,N*0.45], fill=(255,255,255,40))
    base = Image.alpha_composite(base, hl)
    mask = Image.new("L",(N,N),0); ImageDraw.Draw(mask).rounded_rectangle([5*S,5*S,N-5*S,N-5*S], radius=8*S, fill=255)
    im.paste(base, (0,0), mask)
    d = ImageDraw.Draw(im)
    # тень и символ
    font = ImageFont.truetype(F, 34*S)
    bb = d.textbbox((0,0), glyph, font=font)
    x = (N-(bb[2]-bb[0]))/2 - bb[0]; y = (N-(bb[3]-bb[1]))/2 - bb[1]
    sh = Image.new("RGBA",(N,N),(0,0,0,0)); ImageDraw.Draw(sh).text((x+2*S,y+2*S), glyph, font=font, fill=(0,0,0,170))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(2*S)))
    d = ImageDraw.Draw(im)
    d.text((x,y), glyph, font=font, fill=gc+(255,), stroke_width=S, stroke_fill=(0,0,0,200))
    # рамка
    d.rounded_rectangle([5*S,5*S,N-5*S,N-5*S], radius=8*S, outline=(200,170,90,255), width=2*S)
    d.rounded_rectangle([3*S,3*S,N-3*S,N-3*S], radius=10*S, outline=(30,25,15,230), width=2*S)
    out = im.resize((64,64), Image.LANCZOS)
    out.save(f"{M}/gfx/interface/ideas/{k}.dds")
    prev.paste(out, (n*70+3,3), out)
    gfx.append(f'\tspriteType = {{\n\t\tname = "GFX_idea_{k}"\n\t\ttexturefile = "gfx/interface/ideas/{k}.dds"\n\t}}')
gfx.append("}")
os.makedirs(f"{M}/interface", exist_ok=True)
open(f"{M}/interface/rus_ideas.gfx","w").write("\n".join(gfx)+"\n")
prev.save(sys.argv[2])
