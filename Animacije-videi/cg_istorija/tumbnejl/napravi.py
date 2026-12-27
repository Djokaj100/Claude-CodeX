# 3 tumbnejla za "Kako je Crna Gora preživela 500 godina" (1280x720)
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps
S = "/tmp/claude-0/s/797452739450/scratchpad/th/"; O = "tumbnejl/"; W, H = 1280, 720
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
BK, WH, YEL, RED, GOLD = (0, 0, 0), (255, 255, 255), (255, 210, 31), (215, 30, 40), (212, 165, 40)
def cover(p, cx=0.5, cy=0.5, z=1.0):
    im = Image.open(p).convert("RGB"); s = max(W / im.width, H / im.height) * z; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy); return im.crop((x, y, x + W, y + H))
def pop(im, c=1.35): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(1.12)
def txt(d, xy, s, f, fill, sw=10, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=BK, anchor=anchor)
def grad(im, top=True, h=260, a=210):
    g = Image.new("RGBA", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(h): yy = y if top else H - 1 - y; gd.line((0, yy, W, yy), fill=(0, 0, 0, int(a * (1 - y / h))))
    im.alpha_composite(g)
def arrow(im, x0, y0, x1, y1, col=RED, w=30):
    d = ImageDraw.Draw(im); a = math.atan2(y1 - y0, x1 - x0); bx, by = x1 - math.cos(a) * w * 1.6, y1 - math.sin(a) * w * 1.6; nx, ny = -math.sin(a), math.cos(a)
    for c, k in ((BK, 1.35), (col, 1.0)):
        d.line((x0, y0, bx, by), fill=c, width=int(w * k)); hw = w * 1.35 * k
        d.polygon([(x1 + math.cos(a) * (k - 1) * 20, y1 + math.sin(a) * (k - 1) * 20), (bx + nx * hw, by + ny * hw), (bx - nx * hw, by - ny * hw)], fill=c)
def glow(im, cx, cy, r, col=(255, 230, 120)):
    g = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=14); g = g.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(g)
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), outline=YEL, width=7)
def portrait(p, w, h, cy=0.15):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * cy); return pop(im.crop((x, y, x + w, y + h)), 1.1)

# 1) OKRUŽENA: Kneževina u zelenom moru, strelice sa svih strana
im = pop(cover(S + "g3/frame-00-at-3.6s.png", 0.28, 0.62, 1.55)).convert("RGBA"); d = ImageDraw.Draw(im)
cx, cy = 512, 470; glow(im, cx, cy, 190)
for (x0, y0) in [(1180, 300), (1120, 640), (760, 140), (180, 160), (1000, 90)]:
    a = math.atan2(cy - y0, cx - x0); arrow(im, x0, y0, cx - math.cos(a) * 215, cy - math.sin(a) * 215)
grad(im, True, 230, 215); d = ImageDraw.Draw(im)
txt(d, (W / 2, 22), "400 GODINA OKRUŽENA", F(84), WH, 11, "ma"); txt(d, (W / 2, 118), "A NIKAD POKORENA?", F(64), YEL, 10, "ma")
im.convert("RGB").save(O + "tumb_1_okruzena.jpg", quality=93)

# 2) PRE / POSLE: 1697 mala Crna Gora | 1913 Kraljevina
L = pop(cover(S + "g1/frame-00-at-31.5s.png", 0.5, 0.55, 1.3)).convert("RGBA"); R = pop(cover(S + "f3/frame-00-at-72s.png", 0.25, 0.75, 1.2)).convert("RGBA")
im = Image.new("RGBA", (W, H)); im.paste(L.crop((W // 4, 0, W // 4 + W // 2, H)), (0, 0)); im.paste(R.crop((150, 0, 150 + W // 2, H)), (W // 2, 0))
d = ImageDraw.Draw(im); random.seed(5); pts = [(640, -5)]; y = -5
while y < H: y += random.randint(40, 75); pts.append((640 + random.randint(-28, 28), y))
for (x0, y0), (x1, y1) in zip(pts, pts[1:]): d.line((x0, y0, x1, y1), fill=BK, width=16); d.line((x0, y0, x1, y1), fill=WH, width=5)
d = ImageDraw.Draw(im)
for cx_, s_, c_ in ((320, "1697", (40, 40, 44)), (960, "1913", RED)):
    b = d.textbbox((0, 0), s_, font=F(78)); w_ = b[2] - b[0] + 60; d.rounded_rectangle((cx_ - w_ / 2, 28, cx_ + w_ / 2, 130), 18, fill=c_, outline=WH, width=5); txt(d, (cx_, 79), s_, F(78), WH, 0, "mm")
grad(im, False, 230, 220); d = ImageDraw.Draw(im); txt(d, (W / 2, H - 28), "KAKO JE PREŽIVELA?", F(92), YEL, 12, "md")
im.convert("RGB").save(O + "tumb_2_pre_posle.jpg", quality=93)

# 3) NJEGOŠ protiv carstva: portret desno, mala Crna Gora u zelenom
im = pop(cover(S + "g3/frame-00-at-3.6s.png", 0.2, 0.62, 1.4)).convert("RGBA"); d = ImageDraw.Draw(im)
pw, ph = 430, 560; px, py = W - pw - 40, 120
sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).rectangle((px - 6, py + 6, px + pw + 26, py + ph + 26), fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(im); d.rectangle((px - 12, py - 12, px + pw + 12, py + ph + 12), fill=GOLD); d.rectangle((px - 4, py - 4, px + pw + 4, py + ph + 4), fill=BK)
im.paste(portrait("slike/foto/njegos_0.jpg", pw, ph, 0.12), (px, py)); d = ImageDraw.Draw(im)
glow(im, 600, 470, 185); d = ImageDraw.Draw(im)
grad(im, True, 200, 200); d = ImageDraw.Draw(im)
txt(d, (40, 24), "MALA ZEMLJA", F(80), WH, 11); txt(d, (40, 112), "PROTIV CARSTVA", F(80), YEL, 11)
txt(d, (600, 705), "CRNA GORA", F(58), WH, 9, "md")
im.convert("RGB").save(O + "tumb_3_njegos.jpg", quality=93)
print("ok")

# 3b) poboljšana: reflektor na Crnu Goru, carstvo u mraku, Njegoš preko cele visine
im = pop(cover(S + "g3/frame-00-at-3.6s.png", 0.55, 0.6, 1.4), 1.25).convert("RGBA")
cx, cy = 400, 480
dk = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(dk)
for r in range(560, 0, -8): dd.ellipse((cx - r, cy - r * 0.85, cx + r, cy + r * 0.85), fill=int(235 * min(1, max(0, (r - 190) / 260))))
im = Image.composite(Image.new("RGBA", (W, H), (6, 8, 12, 255)), im, dk.filter(ImageFilter.GaussianBlur(20)))
for (x0, y0, x1, y1) in [(60, 330, 185, 420), (90, 680, 215, 590), (640, 640, 575, 585), (660, 330, 610, 400)]: arrow(im, x0, y0, x1, y1, RED, 24)
glow(im, cx, cy, 185)
# Njegoš: visok portret uz desnu ivicu, zlatni okvir, senka
pw, ph = 470, 640; px, py = W - pw - 26, 56
sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).rectangle((px - 30, py, px + pw, py + ph + 20), fill=(0, 0, 0, 230)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
d = ImageDraw.Draw(im); d.rectangle((px - 14, py - 14, px + pw + 14, py + ph + 14), fill=GOLD); d.rectangle((px - 5, py - 5, px + pw + 5, py + ph + 5), fill=BK)
pr = portrait("slike/foto/njegos_0.jpg", pw, ph, 0.08); pr = ImageEnhance.Brightness(pr).enhance(1.08); im.paste(pr, (px, py))
g = Image.new("RGBA", (pw, 170), 0); gd = ImageDraw.Draw(g)
for y in range(170): gd.line((0, y, pw, y), fill=(0, 0, 0, int(230 * y / 170)))
im.alpha_composite(g, (px, py + ph - 170)); d = ImageDraw.Draw(im)
txt(d, (px + pw / 2, py + ph - 18), "NJEGOŠ", F(64), YEL, 8, "md")
grad(im, True, 250, 235); d = ImageDraw.Draw(im); txt(d, (34, 22), "MALA ZEMLJA", F(86), WH, 12); txt(d, (34, 116), "PROTIV CARSTVA", F(86), YEL, 12)
d.text((cx, cy), "", font=F(10))
im.convert("RGB").save(O + "tumb_3_njegos_v2.jpg", quality=93)
