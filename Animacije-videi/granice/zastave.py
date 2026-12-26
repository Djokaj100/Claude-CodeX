# Zastave 480x360: današnje iz paketa flag-icons (MIT), istorijske nacrtane ovde (pojednostavljene)
import sys, os, math
from PIL import Image, ImageDraw, ImageFont
W, H = 480, 360; SRC = sys.argv[1]; OUT = "data/fl"; os.makedirs(OUT, exist_ok=True)
for k in "rs hr ba me mk al bg ro gr hu md tr si it fr ru ua at".split():
    Image.open(f"{SRC}/{k}.png").convert("RGB").resize((W, H), Image.LANCZOS).save(f"{OUT}/{k}.png")
def new(): return Image.new("RGB", (W, H), "white")
def hz(cols):
    im = new(); d = ImageDraw.Draw(im); n = len(cols)
    for i, c in enumerate(cols): d.rectangle([0, round(i * H / n), W, round((i + 1) * H / n)], fill=c)
    return im, d
def star(d, cx, cy, r, fill, outline=None, w=0):
    pts = [(cx + (r if i % 2 == 0 else r * 0.4) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * 0.4) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=fill, outline=outline, width=w)
RED, BLUE, WHITE, YEL = "#c6363c", "#0c4076", "#ffffff", "#f2c400"
_b = Image.open("izvori/habsburg_banner.png").convert("RGB"); _cw = int(_b.height * 4 / 3); _x = (_b.width - _cw) // 2
_b.crop((_x, 0, _x + _cw, _b.height)).resize((W, H), Image.LANCZOS).save(f"{OUT}/hbk.png")          # Habzburzi: žuti barjak sa crnim orlom (Commons, CC BY-SA 3.0)
im, d = hz([RED, BLUE, WHITE]); im.save(f"{OUT}/rs0.png")                              # Srbija 1804-1918
im, d = hz([RED, BLUE, WHITE]); d.ellipse([200, 140, 280, 220], fill="#d4a017", outline="#7a5a00", width=4); pass  # Crna Gora 1878-1918
im = Image.new("RGB", (W, H), RED); d = ImageDraw.Draw(im); d.rectangle([205, 50, 275, 310], fill=WHITE); d.rectangle([120, 135, 360, 205], fill=WHITE); pass
im, d = hz([BLUE, WHITE, RED]); im.save(f"{OUT}/yu1.png")                              # Kraljevina SHS / Jugoslavija
im.save(f"{OUT}/srj.png")                                                              # SRJ / SCG
im, d = hz([BLUE, WHITE, RED]); star(d, 240, 180, 118, "#c6363c", "#f2c400", 6); im.save(f"{OUT}/yu2.png")  # SFRJ
im, d = hz(["#1f4fa3", "#f2c400", "#c8102e"]); im.save(f"{OUT}/wal.png")                # Vlaška (1848)
im, d = hz(["#c8102e", "#1f4fa3"]); im.save(f"{OUT}/mol.png")                          # Moldavija (kneževina)
im, d = hz(["#2b4fa0", WHITE, "#c8102e"]); im.save(f"{OUT}/er.png")                    # Istočna Rumelija
im = new(); d = ImageDraw.Draw(im); F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 84)
d.text((240, 180), "LIBERTAS", fill="#b0122a", font=F, anchor="mm"); im.save(f"{OUT}/du.png")  # Dubrovnik
im = Image.new("RGB", (W, H), "#1d3f8f"); d = ImageDraw.Draw(im); d.ellipse([170, 110, 310, 250], fill="#e0b020"); im.save(f"{OUT}/jo.png")  # Jonska ostrva
im, d = hz(["#1f5fbf", WHITE] * 2 + ["#1f5fbf"]); d.rectangle([0, 0, 200, 216], fill="#c8102e"); star(d, 100, 108, 62, WHITE); im.save(f"{OUT}/kr.png")  # Krit
im, d = hz([RED, WHITE, BLUE])                                                         # NDH (bez simbola, samo šahovnica)
for i in range(5):
    for j in range(5): d.rectangle([180 + i * 24, 100 + j * 28, 204 + i * 24, 128 + j * 28], fill=RED if (i + j) % 2 == 0 else WHITE)
d.rectangle([180, 100, 300, 240], outline="#222", width=3); im.save(f"{OUT}/ndh.png")
im = Image.new("RGB", (W, H), "#c8102e"); d = ImageDraw.Draw(im); star(d, 70, 70, 46, "#f2c400"); im.save(f"{OUT}/su.png")  # SSSR
im, d = hz(["#8a1538", "#f2c400", "#1f4fa3"]); im.save(f"{OUT}/fiu.png")              # Rijeka
im = Image.new("RGB", (W, H), "#c8102e"); d = ImageDraw.Draw(im); d.polygon([(240, 70), (290, 180), (240, 290), (190, 180)], fill=WHITE); im.save(f"{OUT}/tst.png")  # Trst
im = new(); d = ImageDraw.Draw(im); d.rectangle([0, 180, W, H], fill="#d7141a"); d.polygon([(0, 0), (240, 180), (0, H)], fill="#11457e"); im.save(f"{OUT}/cz.png")  # Čehoslovačka
im = new(); d = ImageDraw.Draw(im); d.rectangle([0, 180, W, H], fill="#dc143c"); im.save(f"{OUT}/pl.png")  # Poljska
im, d = hz([WHITE, "#0b4ea2", "#ee1c25"]); im.save(f"{OUT}/sk.png")                    # Slovačka
print(len(os.listdir(OUT)))

for k in ("me0", "me1"): Image.open(f"{OUT}/me.png").save(f"{OUT}/{k}.png")
