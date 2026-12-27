# 5 potpuno različitih verzija tumbnejla "loza Nemanjića"
import os, math, random
exec(open("tumbnejl/napravi2.py").read().split("# A)")[0])
from PIL import ImageOps
P = "slike/foto/"; GOLD = (212, 165, 40)
def fp(f): return next(P + f + e for e in (".jpg", ".png") if os.path.exists(P + f + e))
def port(f, w, h, cy=0.15, gray=0.0):
    im = pop(cover(fp(f), w, h, 0.5, cy))
    if gray: g = ImageOps.colorize(ImageOps.grayscale(im), (8, 8, 12), (150, 150, 160)); im = Image.blend(im, g, gray)
    return im
def gold(d, b, c=GOLD, t=9): x0, y0, x1, y1 = b; d.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), fill=c); d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill=BK)
def shadow(im, b, r=16, a=190):
    s = Image.new("RGBA", im.size, 0); ImageDraw.Draw(s).rectangle((b[0] + 8, b[1] + 12, b[2] + 8, b[3] + 12), fill=(0, 0, 0, a)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(r)))
def mapbg(p=CAR, dark=150, cx=0.4, cy=0.45, z=1.1):
    im = pop(cover(p, W, H, cx, cy, z)).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, dark))); return im
LOZA = [("nemanja_0", "NEMANJA", 0.15), ("prvovencani_0", "STEFAN", 0.15), ("milutin_0", "MILUTIN", 0.12), ("dusan_0", "DUŠAN", 0.12), ("uros5_0", "UROŠ", 0.15)]

# A) stepenice: rastu do Dušana pa padaju u prazno "?"
im = Image.new("RGBA", (W, H), (14, 10, 8)); g = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(g).ellipse((300, 150, 1000, 900), fill=(150, 90, 20, 120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
d = ImageDraw.Draw(im); hs = [220, 285, 350, 430, 300, 220]; base = 690; w_ = 180
for i, h in enumerate(hs):
    x = 25 + i * 207; b = (x, base - h, x + w_, base)
    shadow(im, b); d = ImageDraw.Draw(im)
    if i < 5: gold(d, b, GOLD if i < 4 else (120, 120, 125)); im.paste(port(LOZA[i][0], w_, h, LOZA[i][2], 0.85 if i == 4 else 0), (x, base - h)); d = ImageDraw.Draw(im); txt(d, (x + w_ / 2, base - h - 50), LOZA[i][1], F(32), WH, 6, "ma")
    else: gold(d, b, RED); d.rectangle(b, fill=(10, 10, 12)); txt(d, (x + w_ / 2, base - h / 2), "?", F(200), YEL, 12, "mm")
txt(d, (40, 30), "ŠTA SE DESILO SA", F(62), WH, 9); txt(d, (40, 100), "NEMANJIĆIMA?", F(96), YEL, 12)
im.convert("RGB").save(O + "loza_A_stepenice.jpg", quality=93)

# B) porodično stablo: kruna gore, zlatne grane, poslednja grana slomljena
im = mapbg(dark=175); d = ImageDraw.Draw(im)
pos = [(640, 150), (640, 330), (380, 470), (900, 470), (640, 600)]; sz = [(150, 150), (130, 130), (130, 130), (150, 150), (110, 110)]
order = [0, 1, 2, 3, 4]; names = ["NEMANJA", "STEFAN", "MILUTIN", "DUŠAN", "UROŠ"]
for a, b in [(0, 1), (1, 2), (1, 3)]: d.line((pos[a], pos[b]), fill=BK, width=20); d.line((pos[a], pos[b]), fill=GOLD, width=10)
d.line((pos[3], (760, 560)), fill=GOLD, width=10); d.line(((720, 575), pos[4]), fill=(120, 120, 120), width=8)
for i in order:
    (cx, cy), (w_, h_) = pos[i], sz[i]; b = (cx - w_ // 2, cy - h_ // 2, cx + w_ // 2, cy + h_ // 2); m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).ellipse((0, 0, w_, h_), fill=255)
    d.ellipse((b[0] - 10, b[1] - 10, b[2] + 10, b[3] + 10), fill=GOLD if i < 4 else (120, 120, 125)); im.paste(port(LOZA[i][0], w_, h_, LOZA[i][2], 0.85 if i == 4 else 0), b[:2], m); d = ImageDraw.Draw(im)
    txt(d, (cx, b[3] + 14), names[i], F(28), WH, 6, "ma")
txt(d, (1080, 600), "?", F(260), RED, 14, "mm"); txt(d, (40, 30), "LOZA", F(60), YEL, 9); txt(d, (40, 95), "NESTAJE", F(60), WH, 9)
txt(d, (W - 40, 30), "ŠTA SE", F(64), WH, 9, "ra"); txt(d, (W - 40, 100), "DESILO?", F(64), YEL, 9, "ra")
im.convert("RGB").save(O + "loza_B_stablo.jpg", quality=93)

# C) Dušan ogroman u sredini mape, ostali mali sa strane, ogroman crveni "?" desno
im = mapbg(dark=90, z=1.2); d = ImageDraw.Draw(im)
b = (430, 120, 850, 680); shadow(im, b, 24); d = ImageDraw.Draw(im); gold(d, b, GOLD, 12); im.paste(port("dusan_0", 420, 560, 0.1), b[:2])
for i, k in enumerate([0, 1, 2]):
    bb = (40, 150 + i * 180, 190, 300 + i * 180); shadow(im, bb); d = ImageDraw.Draw(im); gold(d, bb); im.paste(port(LOZA[k][0], 150, 150, 0.12), bb[:2])
d = ImageDraw.Draw(im); txt(d, (1080, 420), "?", F(480), RED, 18, "mm"); txt(d, (640, 30), "ŠTA SE DESILO?", F(82), WH, 12, "ma")
d.rounded_rectangle((520, 630, 760, 700), 12, fill=RED, outline=BK, width=6); d.text((640, 666), "CAR DUŠAN", font=F(40), fill=WH, anchor="mm")
im.convert("RGB").save(O + "loza_C_dusan_centar.jpg", quality=93)

# D) filmska traka: boje blede s leva na desno, poslednji okvir pocepan
im = Image.new("RGBA", (W, H), (20, 20, 22)); d = ImageDraw.Draw(im); d.rectangle((0, 190, W, 590), fill=(8, 8, 10))
for x in range(10, W, 46): d.rounded_rectangle((x, 205, x + 26, 225), 4, fill=(60, 60, 64)); d.rounded_rectangle((x, 555, x + 26, 575), 4, fill=(60, 60, 64))
for i in range(6):
    x = 22 + i * 210; b = (x, 245, x + 196, 535)
    if i < 5: im.paste(port(LOZA[i][0], 196, 290, LOZA[i][2], i / 4.5), (x, 245))
    else:
        d = ImageDraw.Draw(im); random.seed(3); pts = [(x + random.randint(0, 25), 245)] + [(x + 196 - random.randint(0, 30), 245 + j * 29) for j in range(11)] + [(x + random.randint(0, 30), 535)] + [(x + random.randint(5, 40), 535 - j * 29) for j in range(11)]
        d.polygon(pts, fill=(205, 30, 45)); txt(d, (x + 98, 390), "?", F(210), WH, 12, "mm")
d = ImageDraw.Draw(im); txt(d, (W / 2, 40), "ŠTA SE DESILO SA NEMANJIĆIMA?", F(64), YEL, 10, "ma")
for i, n in enumerate(["1166", "1196", "1282", "1331", "1371", "1459"]): txt(d, (22 + i * 210 + 98, 610), n, F(46), WH if i < 5 else RED, 8, "ma")
im.convert("RGB").save(O + "loza_D_filmska_traka.jpg", quality=93)

# E) Dušanovo lice, pola u boji pola sivo i ispucalo, ostali u uglu
im = Image.new("RGBA", (W, H), BK); face = port("dusan_0", 760, H, 0.1); gray = ImageOps.colorize(ImageOps.grayscale(face), (5, 5, 8), (120, 120, 128))
m = Image.new("L", face.size, 0); ImageDraw.Draw(m).polygon([(390, 0), (760, 0), (760, H), (360, H)], fill=255); face = Image.composite(gray, face, m)
d2 = ImageDraw.Draw(face); random.seed(7); x, y = 380, 0
while y < H: nx, ny = 380 + random.randint(-35, 35), y + random.randint(30, 70); d2.line((x, y, nx, ny), fill=BK, width=7); x, y = nx, ny
im.paste(face, (0, 0)); fade = Image.new("RGBA", (W, H), 0); fd = ImageDraw.Draw(fade)
for i in range(200): fd.line((560 + i, 0, 560 + i, H), fill=(0, 0, 0, int(255 * i / 200)))
im.alpha_composite(fade); d = ImageDraw.Draw(im)
txt(d, (800, 80), "ŠTA SE", F(100), WH, 11); txt(d, (800, 200), "DESILO", F(100), WH, 11); txt(d, (800, 320), "SA", F(100), WH, 11); txt(d, (800, 440), "NEMANJIĆIMA?", F(58), YEL, 9)
for i in range(4): bb = (800 + i * 112, 560, 896 + i * 112, 680); gold(d, bb, GOLD, 5); im.paste(port(LOZA[i][0], 96, 120, LOZA[i][2], i / 3), bb[:2])
im.convert("RGB").save(O + "loza_E_napuklo_lice.jpg", quality=93)
print("ok")
