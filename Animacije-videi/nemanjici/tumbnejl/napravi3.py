# tumbnejli v3: fora "Šta se desilo sa Nemanjićima?" (pre = slava, posle = praznina)
import sys; sys.argv = ["x"]; exec(open("tumbnejl/napravi2.py").read().split("# A)")[0])
from PIL import ImageOps
P = "slike/foto/"
def port(p, w, h, cy=0.2, gray=False):
    im = pop(cover(p, w, h, 0.5, cy)); return ImageOps.colorize(ImageOps.grayscale(im), (8, 8, 12), (150, 150, 160)) if gray else im
def gold(d, b, c=(212, 165, 40)): x0, y0, x1, y1 = b; d.rectangle((x0 - 9, y0 - 9, x1 + 9, y1 + 9), fill=c); d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill=BK)

# 7) Dušan PRE u boji / POSLE izbledeo i pocepan + "?"
im = Image.new("RGBA", (W, H), BK); bg = pop(cover(CAR, W, H, 0.4, 0.45, 1.1)).convert("RGBA"); im.alpha_composite(bg)
dk = Image.new("RGBA", (W, H), (0, 0, 0, 120)); im.alpha_composite(dk)
gk = cover(KRAJ, W // 2, H, 0.42, 0.4, 1.2); gk = ImageOps.colorize(ImageOps.grayscale(gk), (5, 5, 8), (90, 95, 100)); im.paste(gk, (W // 2, 0))
d = ImageDraw.Draw(im); gold(d, (110, 150, 500, 640)); im.paste(port(P + "dusan_0.jpg", 390, 490, 0.12), (110, 150))
gold(d, (780, 150, 1170, 640), (110, 110, 115)); g = port(P + "dusan_0.jpg", 390, 490, 0.12, True); g = Image.blend(g, Image.new("RGB", g.size, (20, 20, 24)), 0.45); im.paste(g, (780, 150))
d = ImageDraw.Draw(im); d.rectangle((W // 2 - 6, 0, W // 2 + 6, H), fill=WH)
tag(d, 305, 24, "1350", RED, 62); tag(d, 975, 24, "1459", (70, 70, 76), 62)
txt(d, (975, 395), "?", F(330), YEL, 16, "mm"); txt(d, (W / 2, H - 22), "ŠTA SE DESILO?", F(74), WH, 11, "md")
im.convert("RGB").save(O + "tumbnejl_7_dusan_sta_se_desilo.jpg", quality=93)

# 8) loza Nemanjića: portreti u nizu, poslednji prazan sa "?"
im = pop(cover(CAR, W, H, 0.4, 0.45, 1.1)).convert("RGBA"); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150))); d = ImageDraw.Draw(im)
L = [("nemanja_0", "NEMANJA", 0.15), ("prvovencani_0", "STEFAN", 0.15), ("milutin_0", "MILUTIN", 0.12), ("dusan_0", "DUŠAN", 0.12), ("uros5_0", "UROŠ", 0.15)]
pw, ph, y0 = 200, 270, 250
for i, (f, n, cy) in enumerate(L + [(None, "", 0)]):
    x = 30 + i * 208; b = (x, y0, x + pw - 16, y0 + ph); gold(d, b, (212, 165, 40) if f else (220, 32, 48))
    if f: im.paste(port(next(P + f + e for e in (".jpg", ".png") if __import__("os").path.exists(P + f + e)), pw - 16, ph, cy, i == 4), (x, y0)); d = ImageDraw.Draw(im); txt(d, (x + (pw - 16) / 2, y0 + ph + 22), n, F(34), WH, 6, "ma")
    else: d.rectangle(b, fill=(18, 18, 22)); txt(d, (x + (pw - 16) / 2, y0 + ph / 2), "?", F(230), YEL, 12, "mm"); txt(d, (x + (pw - 16) / 2, y0 + ph + 22), "1459.", F(34), RED, 6, "ma")
txt(d, (W / 2, 40), "ŠTA SE DESILO SA", F(70), WH, 10, "ma"); txt(d, (W / 2, 120), "NEMANJIĆIMA?", F(100), YEL, 12, "ma")
im.convert("RGB").save(O + "tumbnejl_8_loza_nemanjica.jpg", quality=93)

# 9) carstvo pre / posle: crvena Srbija -> zelena mapa sa crvenom senkom "?" gde je bila Srbija
im = Image.new("RGBA", (W, H)); a = pop(cover(CAR, W // 2, H, 0.42, 0.45, 1.05)); b = pop(cover(KRAJ, W // 2, H, 0.42, 0.4, 1.2)); im.paste(a, (0, 0)); im.paste(b, (W // 2, 0))
d = ImageDraw.Draw(im); d.rectangle((W // 2 - 6, 0, W // 2 + 6, H), fill=WH)
tag(d, W * 0.25, 26, "PRE", RED, 60); tag(d, W * 0.75, 26, "POSLE", (30, 130, 60), 60)
q = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(q).text((W * 0.75, H * 0.52), "?", font=F(420), fill=(220, 32, 48, 235), stroke_width=16, stroke_fill=BK, anchor="mm"); im.alpha_composite(q)
d = ImageDraw.Draw(im); gold(d, (40, 430, 250, 690)); im.paste(port(P + "dusan_0.jpg", 210, 260, 0.12), (40, 430)); d = ImageDraw.Draw(im)
txt(d, (W * 0.25 + 70, H - 30), "CARSTVO", F(70), WH, 10, "md"); txt(d, (W * 0.75, H - 30), "NIČEG NEMA", F(70), YEL, 10, "md")
im.convert("RGB").save(O + "tumbnejl_9_pre_posle_mapa.jpg", quality=93)
print("ok")
