# 5 novih tumbnejla za "Šta se desilo sa Nemanjićima?" (1280x720): prave freske/fotografije + mapa iz videa
import math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps
S = "/tmp/claude-0/s/797452739450/scratchpad/nth/"; FO = "/root/Animacije-videi/nemanjici2/slike/foto/"
O = "/home/user/Claude-CodeX/Animacije-videi/nemanjici/tumbnejl2/"; W, H = 1280, 720
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
BK, WH, YEL, RED, GOLD, GRN = (0, 0, 0), (255, 255, 255), (255, 210, 31), (215, 30, 40), (212, 165, 40), (40, 160, 70)
def cover(p, cx=0.5, cy=0.5, z=1.0, w=W, h=H):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height) * z; im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def pop(im, c=1.3, k=1.12): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(k)
def dark(im, f=0.55): return ImageEnhance.Brightness(im).enhance(f)
def txt(d, xy, s, f, fill, sw=10, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=BK, anchor=anchor)
def fit(d, s, w, n0):
    n = n0
    while d.textlength(s, font=F(n)) > w and n > 20: n -= 2
    return F(n)
def grad(im, top=True, h=260, a=210):
    g = Image.new("RGBA", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(h): yy = y if top else H - 1 - y; gd.line((0, yy, W, yy), fill=(0, 0, 0, int(a * (1 - y / h))))
    im.alpha_composite(g)
def vign(im, a=170):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255); m = ImageOps.invert(m.filter(ImageFilter.GaussianBlur(120)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, m.point(lambda v: v * a // 255))))
def card(im, p, px, py, pw, ph, cy=0.1, rot=0, cap=None, capc=GOLD):
    ph_ = Image.open(FO + p).convert("RGB"); s = max(pw / ph_.width, ph_ and ph / ph_.height); ph_ = ph_.resize((int(ph_.width * s) + 1, int(ph_.height * s) + 1), Image.LANCZOS)
    x = (ph_.width - pw) // 2; y = int((ph_.height - ph) * cy); ph_ = pop(ph_.crop((x, y, x + pw, y + ph)), 1.15, 1.08)
    bw = 10; fr = Image.new("RGBA", (pw + 2 * bw + 8, ph + 2 * bw + 8 + (54 if cap else 0)), 0); fd = ImageDraw.Draw(fr)
    fd.rectangle((0, 0, fr.width - 1, fr.height - 1), fill=BK); fd.rectangle((4, 4, fr.width - 5, fr.height - 5), fill=capc); fr.paste(ph_, (bw + 4, bw + 4))
    if cap: f_ = fit(fd, cap, pw - 10, 34); fd.text((fr.width / 2, ph + 2 * bw + 4 + 27), cap, font=f_, fill=BK, anchor="mm")
    if rot: fr = fr.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (W, H), 0); sm = fr.split()[3].point(lambda v: 190 if v else 0); sh.paste(Image.new("RGBA", fr.size, (0, 0, 0, 255)), (px + 12, py + 14), sm)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(fr, (px, py))
def glow_ring(im, cx, cy, r, col=YEL, w=8):
    g = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=w + 10); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=w)
def mapbg(p, cx, cy, z, f=0.8): return pop(dark(cover(S + p, cx, cy, z), f)).convert("RGBA")

# 1) GALERIJA VLADARA: pet fresaka u nizu preko carske mape
im = mapbg("mc.png", 0.5, 0.7, 1.45, 0.62)
L = [("nemanja_0.jpg", "NEMANJA", 0.05), ("hilandar_1.jpg", "SVETI SAVA", 0.05), ("milutin_0.jpg", "MILUTIN", 0.02), ("dusan_0.jpg", "DUŠAN", 0.06), ("uros5_0.jpg", "UROŠ V", 0.06)]
pw, ph = 200, 270
for i, (p, n, cy) in enumerate(L):
    x = 40 + i * 244; y = 230 + int(abs(i - 2) * 22); card(im, p, x, y, pw, ph, cy, rot=(i - 2) * -2.5, cap=n)
grad(im, True, 230, 230); d = ImageDraw.Draw(im)
txt(d, (W / 2, 20), "ŠTA SE DESILO SA", F(70), WH, 11, "ma"); txt(d, (W / 2, 100), "NEMANJIĆIMA?", F(100), YEL, 13, "ma")
im.convert("RGB").save(O + "n1_galerija_vladara.jpg", quality=93)

# 2) CAR DUŠAN + NAJVEĆA SRBIJA: velika freska levo, carstvo desno
im = mapbg("mc.png", 0.45, 0.65, 1.35, 0.85)
glow_ring(im, 860, 420, 200, YEL, 9)
card(im, "dusan_0.jpg", 36, 110, 430, 560, 0.04)
grad(im, True, 200, 220); d = ImageDraw.Draw(im)
txt(d, (W - 36, 18), "NAJVEĆA SRBIJA", fit(d, "NAJVEĆA SRBIJA", 760, 92), WH, 12, "ra")
txt(d, (W - 36, 118), "U ISTORIJI", F(78), YEL, 11, "ra")
b = d.textbbox((0, 0), "1350.", font=F(64)); d.rounded_rectangle((870 - 20, 600, 870 + (b[2] - b[0]) + 20, 690), 16, fill=RED, outline=WH, width=5); txt(d, (870, 645), "1350.", F(64), WH, 0, "lm")
im.convert("RGB").save(O + "n2_dusan_najveca_srbija.jpg", quality=93)

# 3) PRE / POSLE sa Kosovskim bojem u sredini
Lm = pop(cover(S + "mc.png", 0.5, 0.7, 1.5)).convert("RGBA"); Rm = pop(cover(S + "me.png", 0.62, 0.75, 1.4)).convert("RGBA")
im = Lm.copy(); mk = Image.new("L", (W, H), 0); ImageDraw.Draw(mk).polygon([(W * 0.56, 0), (W, 0), (W, H), (W * 0.44, H)], fill=255); im.paste(Rm, (0, 0), mk)
d = ImageDraw.Draw(im); d.line((W * 0.56, 0, W * 0.44, H), fill=BK, width=22); d.line((W * 0.56, 0, W * 0.44, H), fill=WH, width=8)
kb = pop(cover(FO + "kosovo_0.jpg", 0.5, 0.4, 1.0, 420, 420)); cm = Image.new("L", (420, 420), 0); ImageDraw.Draw(cm).ellipse((0, 0, 419, 419), fill=255)
cx, cy, r = W // 2, 350, 190; sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).ellipse((cx - r + 8, cy - r + 12, cx + r + 8, cy + r + 12), fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(im); d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=BK); d.ellipse((cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9), fill=GOLD); im.paste(kb, (cx - r, cy - r), cm)
d = ImageDraw.Draw(im)
for x_, s_, c_ in ((190, "1350", RED), (1090, "1459", GRN)):
    b = d.textbbox((0, 0), s_, font=F(80)); w_ = b[2] - b[0] + 60; d.rounded_rectangle((x_ - w_ / 2, 30, x_ + w_ / 2, 136), 18, fill=c_, outline=WH, width=5); txt(d, (x_, 83), s_, F(80), WH, 0, "mm")
b = d.textbbox((0, 0), "1389", font=F(56)); d.rounded_rectangle((cx - 90, cy + r - 26, cx + 90, cy + r + 50), 14, fill=BK, outline=YEL, width=4); txt(d, (cx, cy + r + 12), "1389", F(56), YEL, 0, "mm")
grad(im, False, 170, 230); d = ImageDraw.Draw(im); txt(d, (W / 2, H - 14), "KAKO JE NESTALA?", F(84), WH, 12, "md")
im.convert("RGB").save(O + "n3_pre_posle_kosovo.jpg", quality=93)

# 4) STUDENICA + MAPA: manastir gore, mapa se pretapa dole, Nemanja na kartici
top = pop(cover(FO + "nemanja_1.jpg", 0.5, 0.55, 1.05), 1.2).convert("RGBA"); im = mapbg("mc.png", 0.5, 0.8, 1.4, 0.8)
m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
for y in range(H): md.line((0, y, W, y), fill=int(255 * max(0, min(1, (470 - y) / 200))))
im.paste(top, (0, 0), m)
card(im, "nemanja_0.jpg", 900, 150, 300, 400, 0.04, rot=4, cap="STEFAN NEMANJA")
grad(im, True, 180, 200); grad(im, False, 240, 235); d = ImageDraw.Draw(im)
txt(d, (40, 22), "SRBIJA NEMANJIĆA", fit(d, "SRBIJA NEMANJIĆA", 820, 84), WH, 12)
txt(d, (40, H - 20), "293 GODINE", F(120), YEL, 14, "ld"); txt(d, (40, H - 150), "1166 – 1459", F(46), WH, 8, "ld")
im.convert("RGB").save(O + "n4_studenica_293_godine.jpg", quality=93)

# 5) PRVI vs POSLEDNJI: Nemanja levo, Uroš V desno, mapa između
im = mapbg("mc.png", 0.5, 0.65, 1.5, 0.75)
glow_ring(im, W // 2, 380, 150, YEL, 8)
card(im, "nemanja_0.jpg", 30, 130, 330, 470, 0.03, rot=-3)
card(im, "uros5_0.jpg", W - 30 - 350, 130, 330, 470, 0.05, rot=3)
grad(im, True, 150, 220); grad(im, False, 160, 230); d = ImageDraw.Draw(im)
txt(d, (205, 30), "PRVI", F(78), WH, 11, "ma"); txt(d, (W - 205, 30), "POSLEDNJI", F(70), RED, 11, "ma")
txt(d, (W / 2, 40), "VS", F(90), YEL, 12, "ma")
txt(d, (W / 2, H - 16), "ŠTA SE DESILO?", F(86), YEL, 12, "md")
im.convert("RGB").save(O + "n5_prvi_vs_poslednji.jpg", quality=93)
print("ok")
