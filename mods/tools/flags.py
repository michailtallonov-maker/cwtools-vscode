import sys, os
from PIL import Image, ImageDraw
out = sys.argv[1]
W, B, R = (255,255,255), (0,57,166), (213,43,30)
BLK, YEL = (20,20,20), (255,204,0)
RED, GOLD = (204,0,0), (255,215,0)
def tricolor(c, w, h):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for i, col in enumerate(c):
        d.rectangle([0, h*i//3, w, h*(i+1)//3], fill=col+(255,))
    return im
def red_star(w, h):
    im = Image.new("RGBA", (w, h), RED+(255,)); d = ImageDraw.Draw(im)
    import math
    cx, cy, r = w*0.22, h*0.32, h*0.2
    pts=[]
    for k in range(10):
        a = -math.pi/2 + k*math.pi/5
        rr = r if k%2==0 else r*0.4
        pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    d.polygon(pts, fill=GOLD+(255,))
    return im
flags = {
 "SOV": lambda w,h: tricolor([W,B,R],w,h),
 "SOV_democratic": lambda w,h: tricolor([W,B,R],w,h),
 "SOV_neutrality": lambda w,h: tricolor([W,B,R],w,h),
 "SOV_communism": red_star,
 "SOV_fascism": lambda w,h: tricolor([BLK,YEL,W],w,h),
 "RUS_DENIKIN": lambda w,h: tricolor([W,B,R],w,h),
 "RUS_DENIKIN_neutrality": lambda w,h: tricolor([W,B,R],w,h),
}
for sub, (w,h) in {"": (82,52), "medium": (41,26), "small": (10,7)}.items():
    d = os.path.join(out, sub); os.makedirs(d, exist_ok=True)
    for name, f in flags.items():
        im = f(w,h) if sub=="" else f(82,52).resize((w,h), Image.LANCZOS)
        im.save(os.path.join(d, name+".tga"))
