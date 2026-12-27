# tumbnejli v2: fazon PRE / POSLE
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
S = "/tmp/claude-0/s/797452739450/scratchpad/th/"; O = "tumbnejl/"; W, H = 1280, 720
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
YEL, RED, GRN, WH, BK = (255, 210, 31), (220, 32, 48), (40, 200, 90), (255, 255, 255), (10, 10, 14)
RAS, CAR, KRAJ = S + "a/frame-00-at-2s.png", S + "a/frame-01-at-12.8s.png", S + "b/frame-00-at-5s.png"
def cover(p, w, h, cx=0.5, cy=0.5, z=1.0):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height) * z; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def pop(im, c=1.4): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(1.12)
def dull(im): return ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.45)).enhance(0.62)
def txt(d, xy, s, f, fill, sw=10, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=BK, anchor=anchor)
def tag(d, cx, y, s, bg, n=54):
    f = F(n); w = d.textlength(s, font=f); d.rounded_rectangle((cx - w / 2 - 26, y, cx + w / 2 + 26, y + n + 34), 14, fill=bg, outline=BK, width=6); d.text((cx, y + (n + 34) / 2 + 2), s, font=f, fill=WH if bg != YEL else BK, anchor="mm")
def arrow(im, x0, y0, x1, y1, col=YEL, w=34):
    L = Image.new("RGBA", im.size, 0); d = ImageDraw.Draw(L); import math
    a = math.atan2(y1 - y0, x1 - x0); hx, hy = x1 - math.cos(a) * 60, y1 - math.sin(a) * 60
    for c, ww in ((BK, w + 16), (col, w)):
        d.line((x0, y0, hx, hy), fill=c, width=ww)
        e = ww * 1.6 + 30; p = [(x1 + math.cos(a) * (8 if c == BK else 0), y1 + math.sin(a) * (8 if c == BK else 0)), (hx - math.sin(a) * e / 1.4, hy + math.cos(a) * e / 1.4), (hx + math.sin(a) * e / 1.4, hy - math.cos(a) * e / 1.4)]
        d.polygon(p, fill=c)
    im.alpha_composite(L)

# A) kosa podela: PRE (siva mala Raška) / POSLE (jarko carstvo)
L_ = ImageEnhance.Color(cover(RAS, W, H, 1.0, 0.45, 1.3)).enhance(0.7); R0 = pop(cover(CAR, int(W * 0.62), H, 0.36, 0.45, 1.25)); R_ = Image.new("RGB", (W, H)); R_.paste(R0, (int(W * 0.40), 0))
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(W * 0.56, 0), (W, 0), (W, H), (W * 0.44, H)], fill=255)
im = Image.composite(R_, L_, m).convert("RGBA"); d = ImageDraw.Draw(im); d.line([(W * 0.56, -10), (W * 0.44, H + 10)], fill=WH, width=12)
tag(d, 250, 30, "PRE", (60, 60, 66), 60); tag(d, 1030, 30, "POSLE", RED, 60)
txt(d, (250, 150), "1166", F(130), WH, 12, "ma"); txt(d, (1030, 150), "1350", F(130), YEL, 12, "ma")
arrow(im, 470, 430, 820, 400); d = ImageDraw.Draw(im)
txt(d, (250, H - 40), "MALA RAŠKA", F(58), WH, 9, "md"); txt(d, (1030, H - 40), "CARSTVO", F(84), WH, 11, "md")
im.convert("RGB").save(O + "tumbnejl_4_pre_posle_kosa.jpg", quality=93)

# B) USPON I PAD: 1166 -> 1350 -> 1459 tri panela
im = Image.new("RGBA", (W, H), BK); pw = 400; gap = 40
for i, (p, z, cx, cy, yr, col) in enumerate([(RAS, 1.6, 0.35, 0.5, "1166", WH), (CAR, 1.1, 0.45, 0.45, "1350", YEL), (KRAJ, 1.2, 0.4, 0.4, "1459", RED)]):
    x = 20 + i * (pw + gap); pn = cover(p, pw, 470, cx, cy, z); pn = dull(pn) if i != 1 else pop(pn); im.paste(pn, (x, 190))
    dd = ImageDraw.Draw(im); dd.rectangle((x - 4, 186, x + pw + 4, 664), outline=WH if i != 1 else YEL, width=8); txt(dd, (x + pw / 2, 600), yr, F(92), col, 10, "mm")
d = ImageDraw.Draw(im); txt(d, (W / 2, 26), "USPON", F(112), YEL, 12, "ma"); txt(d, (W / 2 + 4, 140), "", F(10), WH, 0, "ma")
arrow(im, 395, 420, 470, 420, YEL, 22); arrow(im, 835, 420, 910, 420, RED, 22); d = ImageDraw.Draw(im)
d.text((W / 2, 26), "USPON", font=F(112), fill=YEL, stroke_width=12, stroke_fill=BK, anchor="ma")
ww = d.textlength("USPON ", font=F(112)); im2 = Image.new("RGBA", (W, H), BK); im2.paste(im, (0, 0))
d = ImageDraw.Draw(im2); d.rectangle((0, 0, W, 180), fill=BK); txt(d, (W / 2 - 150, 30), "USPON", F(118), YEL, 0, "ma"); txt(d, (W / 2 + 140, 30), "I", F(118), WH, 0, "ma"); txt(d, (W / 2 + 320, 30), "PAD", F(118), RED, 0, "ma")
im2.convert("RGB").save(O + "tumbnejl_5_uspon_i_pad.jpg", quality=93)

# C) CARSTVO -> NESTALO: 1350 crveno / 1459 zeleno
L_ = pop(cover(CAR, W // 2, H, 0.42, 0.45, 1.05)); R_ = pop(cover(KRAJ, W // 2, H, 0.42, 0.4, 1.2))
im = Image.new("RGBA", (W, H)); im.paste(L_, (0, 0)); im.paste(R_, (W // 2, 0)); d = ImageDraw.Draw(im); d.rectangle((W // 2 - 7, 0, W // 2 + 7, H), fill=WH)
tag(d, W * 0.25, 28, "1350", RED, 66); tag(d, W * 0.75, 28, "1459", (30, 130, 60), 66)
X = Image.new("RGBA", (W, H), 0); dx = ImageDraw.Draw(X); cx, cy = W * 0.75, H * 0.52
for c, w in ((BK, 70), (RED, 46)): dx.line((cx - 150, cy - 150, cx + 150, cy + 150), fill=c, width=w); dx.line((cx - 150, cy + 150, cx + 150, cy - 150), fill=c, width=w)
im.alpha_composite(X); d = ImageDraw.Draw(im)
txt(d, (W * 0.25, H - 40), "NAJVEĆA", F(80), WH, 11, "md"); txt(d, (W * 0.75, H - 40), "NESTALA?!", F(80), YEL, 11, "md")
im.convert("RGB").save(O + "tumbnejl_6_carstvo_nestalo.jpg", quality=93)
print("ok")
