# 5 verzija "loza" sa mapom koja se jasno vidi iza
import os, random
exec(open("tumbnejl/napravi4.py").read().split("# A) stepenice")[0])
CAR = S + "c/frame-01-at-15.2s.png"
def topgrad(im, h=230, a=200):
    g = Image.new("RGBA", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(h): gd.line((0, y, W, y), fill=(0, 0, 0, int(a * (1 - y / h))))
    im.alpha_composite(g)
def botgrad(im, h=200, a=170):
    g = Image.new("RGBA", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(h): gd.line((0, H - y, W, H - y), fill=(0, 0, 0, int(a * (1 - y / h))))
    im.alpha_composite(g)

# M1) stepenice preko jarke mape
im = mapbg(CAR, dark=0, z=1.15); topgrad(im); d = ImageDraw.Draw(im); hs = [200, 260, 320, 400, 280, 210]; base = 700; w_ = 175
for i, h in enumerate(hs):
    x = 30 + i * 207; b = (x, base - h, x + w_, base); shadow(im, b); d = ImageDraw.Draw(im)
    if i < 5: gold(d, b, GOLD if i < 4 else (120, 120, 125)); im.paste(port(LOZA[i][0], w_, h, LOZA[i][2], 0.85 if i == 4 else 0), (x, base - h)); d = ImageDraw.Draw(im); txt(d, (x + w_ / 2, base - h - 46), LOZA[i][1], F(30), WH, 6, "ma")
    else: gold(d, b, RED); d.rectangle(b, fill=(10, 10, 12)); txt(d, (x + w_ / 2, base - h / 2), "?", F(190), YEL, 12, "mm")
txt(d, (40, 26), "ŠTA SE DESILO SA", F(58), WH, 9); txt(d, (40, 92), "NEMANJIĆIMA?", F(92), YEL, 12)
im.convert("RGB").save(O + "mapa_1_stepenice.jpg", quality=93)

# M2) pukotina deli celu sliku: levo 1350 mapa + Dušan u boji, desno 1459 mapa + Dušan sivo
L_ = pop(cover(CAR, W, H, 0.45, 0.5, 1.15)).convert("RGBA"); R_ = pop(cover(KRAJ, W, H, 0.45, 0.4, 1.15)).convert("RGBA")
fb = (420, 150, 860, 690); face = port("dusan_0", fb[2] - fb[0], fb[3] - fb[1], 0.1)
L_.paste(face, fb[:2]); R_.paste(ImageOps.colorize(ImageOps.grayscale(face), (5, 5, 8), (130, 130, 138)), fb[:2])
random.seed(11); pts = [(650, -5)]; y = -5
while y < H: y += random.randint(35, 70); pts.append((640 + random.randint(-40, 40), y))
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts + [(W, H + 5), (W, -5)], fill=255); im = Image.composite(R_, L_, m)
d = ImageDraw.Draw(im)
for (x0, y0), (x1, y1) in zip(pts, pts[1:]): d.line((x0, y0, x1, y1), fill=BK, width=14); d.line((x0, y0, x1, y1), fill=WH, width=4)
tag(d, 210, 30, "1350", RED, 62); tag(d, 1070, 30, "1459", (30, 130, 60), 62)
txt(d, (210, H - 40), "CARSTVO", F(70), WH, 10, "md"); txt(d, (1070, H - 40), "NESTALO?", F(70), YEL, 10, "md")
im.convert("RGB").save(O + "mapa_2_pukotina.jpg", quality=93)

# M3) filmska traka preko mape
im = mapbg(CAR, dark=0, z=1.15); topgrad(im, 160, 200); d = ImageDraw.Draw(im)
band = Image.new("RGBA", (W, H), 0); bd = ImageDraw.Draw(band); bd.rectangle((0, 250, W, 600), fill=(8, 8, 10, 215))
for x in range(10, W, 46): bd.rounded_rectangle((x, 262, x + 26, 280), 4, fill=(70, 70, 74, 255)); bd.rounded_rectangle((x, 570, x + 26, 588), 4, fill=(70, 70, 74, 255))
im.alpha_composite(band)
for i in range(6):
    x = 22 + i * 210
    if i < 5: im.paste(port(LOZA[i][0], 196, 270, LOZA[i][2], i / 4.5), (x, 293))
    else:
        d = ImageDraw.Draw(im); random.seed(3); p = [(x + random.randint(0, 25), 293)] + [(x + 196 - random.randint(0, 30), 293 + j * 27) for j in range(11)] + [(x + random.randint(0, 30), 563)] + [(x + random.randint(5, 40), 563 - j * 27) for j in range(11)]
        d.polygon(p, fill=(205, 30, 45)); txt(d, (x + 98, 428), "?", F(200), WH, 12, "mm")
d = ImageDraw.Draw(im); txt(d, (W / 2, 30), "ŠTA SE DESILO SA NEMANJIĆIMA?", F(64), YEL, 10, "ma")
for i, n in enumerate(["1166", "1196", "1282", "1331", "1371", "1459"]): txt(d, (22 + i * 210 + 98, 625), n, F(48), WH if i < 5 else RED, 9, "ma")
im.convert("RGB").save(O + "mapa_3_filmska_traka.jpg", quality=93)

# M4) porodično stablo preko jarke mape
im = mapbg(CAR, dark=40, z=1.15); topgrad(im, 200, 190); d = ImageDraw.Draw(im)
pos = [(640, 175), (640, 345), (390, 485), (890, 485), (640, 610)]; sz = [(150, 150), (135, 135), (135, 135), (160, 160), (110, 110)]
for a, b in [(0, 1), (1, 2), (1, 3)]: d.line((pos[a], pos[b]), fill=BK, width=22); d.line((pos[a], pos[b]), fill=GOLD, width=11)
d.line((pos[3], (770, 565)), fill=BK, width=20); d.line((pos[3], (770, 565)), fill=GOLD, width=10)
for i in range(5):
    (cx, cy), (w_, h_) = pos[i], sz[i]; b = (cx - w_ // 2, cy - h_ // 2, cx + w_ // 2, cy + h_ // 2); mk = Image.new("L", (w_, h_), 0); ImageDraw.Draw(mk).ellipse((0, 0, w_, h_), fill=255)
    d.ellipse((b[0] - 12, b[1] - 12, b[2] + 12, b[3] + 12), fill=BK); d.ellipse((b[0] - 9, b[1] - 9, b[2] + 9, b[3] + 9), fill=GOLD if i < 4 else (120, 120, 125))
    im.paste(port(LOZA[i][0], w_, h_, LOZA[i][2], 0.85 if i == 4 else 0), b[:2], mk); d = ImageDraw.Draw(im); txt(d, (cx, b[3] + 14), LOZA[i][1], F(30), WH, 7, "ma")
txt(d, (1090, 560), "?", F(280), RED, 15, "mm"); txt(d, (40, 26), "ŠTA SE DESILO SA", F(52), WH, 8); txt(d, (40, 84), "NEMANJIĆIMA?", F(74), YEL, 10)
im.convert("RGB").save(O + "mapa_4_stablo.jpg", quality=93)

# M5) cela mapa carstva, veliki "?" preko Srbije, niz portreta dole
im = mapbg(CAR, dark=0, cx=0.42, cy=0.4, z=1.0); topgrad(im, 170, 190); botgrad(im, 250, 200); d = ImageDraw.Draw(im)
q = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(q).text((640, 330), "?", font=F(400), fill=(255, 210, 31, 240), stroke_width=16, stroke_fill=BK, anchor="mm"); im.alpha_composite(q); d = ImageDraw.Draw(im)
for i in range(6):
    x = 135 + i * 175; b = (x, 545, x + 140, 695); shadow(im, b); d = ImageDraw.Draw(im)
    if i < 5: gold(d, b, GOLD if i < 4 else (120, 120, 125), 7); im.paste(port(LOZA[i][0], 140, 150, LOZA[i][2], 0.85 if i == 4 else 0), (x, 545))
    else: gold(d, b, RED, 7); d.rectangle(b, fill=(10, 10, 12)); txt(d, (x + 70, 620), "?", F(110), RED, 8, "mm")
d = ImageDraw.Draw(im); txt(d, (W / 2, 28), "ŠTA SE DESILO SA NEMANJIĆIMA?", F(64), WH, 10, "ma")
im.convert("RGB").save(O + "mapa_5_veliki_upitnik.jpg", quality=93)
print("ok")
