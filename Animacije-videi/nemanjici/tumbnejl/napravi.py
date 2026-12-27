# 3 tumbnejla 1280x720 iz čistih kadrova mape (bez titla) + portreti sa Commonsa
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = "/tmp/claude-0/s/797452739450/scratchpad/th/"; O = "tumbnejl/"; W, H = 1280, 720
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
YEL, RED = (255, 210, 31), (215, 30, 45)
def cover(p, w, h, cx=0.5, cy=0.5, z=1.0):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height) * z; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def pop(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.12)
def txt(d, xy, s, f, fill, sw=10, anchor="la"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(10, 10, 14), anchor=anchor)
def shadow(base, box, r=18):
    sh = Image.new("RGBA", base.size, 0); ImageDraw.Draw(sh).rectangle(box, fill=(0, 0, 0, 170)); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(r)))
def frame(base, p, box, crop=(0.5, 0.25)):
    x0, y0, x1, y1 = box; shadow(base, (x0 + 6, y0 + 10, x1 + 6, y1 + 10))
    d = ImageDraw.Draw(base); d.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), fill=(212, 165, 40)); d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), fill=(40, 26, 8))
    base.paste(pop(cover(p, x1 - x0, y1 - y0, *crop)), (x0, y0))
def vin(im, a=0.55):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255); m = m.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", im.size, (0, 0, 0, int(255 * a))); out = im.copy(); out.paste(dark, (0, 0), Image.eval(m, lambda v: 255 - v)); return out

# 1) PRE / POSLE: mala Raška 1166 -> carstvo 1350
a = pop(cover(S + "a/frame-00-at-2s.png", W // 2, H, 0.45, 0.5, 1.35)); b = pop(cover(S + "a/frame-01-at-12.8s.png", W // 2, H, 0.42, 0.45, 1.0))
im = Image.new("RGBA", (W, H)); im.paste(a, (0, 0)); im.paste(b, (W // 2, 0)); im = vin(im, 0.45)
d = ImageDraw.Draw(im); d.polygon([(W // 2 - 8, 0), (W // 2 + 8, 0), (W // 2 + 8, H), (W // 2 - 8, H)], fill=(10, 10, 14))
txt(d, (W * 0.25, 70), "1166", F(120), YEL, 12, "ma"); txt(d, (W * 0.75, 70), "1350", F(120), YEL, 12, "ma")
txt(d, (W * 0.25, H - 40), "MALA RAŠKA", F(62), (255, 255, 255), 9, "md"); txt(d, (W * 0.75, H - 40), "CARSTVO", F(78), (255, 255, 255), 10, "md")
c = Image.new("RGBA", (W, H), 0); dc = ImageDraw.Draw(c); dc.ellipse((W // 2 - 70, H // 2 - 70, W // 2 + 70, H // 2 + 70), fill=RED, outline=(10, 10, 14), width=8)
txt(dc, (W // 2 + 4, H // 2 + 6), "?", F(120), (255, 255, 255), 0, "mm"); im.alpha_composite(c); im.convert("RGB").save(O + "tumbnejl_1_pre_posle.jpg", quality=93)

# 2) DUŠAN + najveća Srbija
im = vin(Image.alpha_composite(Image.new("RGBA", (W, H)), pop(cover(S + "a/frame-01-at-12.8s.png", W, H, 0.3, 0.45, 1.15)).convert("RGBA")), 0.5)
frame(im, "slike/foto/dusan_0.jpg", (800, 90, 1180, 600), (0.5, 0.15)); d = ImageDraw.Draw(im)
txt(d, (50, 60), "NAJVEĆA", F(112), (255, 255, 255), 12); txt(d, (50, 180), "SRBIJA", F(150), YEL, 13)
txt(d, (50, 370), "U ISTORIJI", F(70), (255, 255, 255), 9)
d.rounded_rectangle((812, 560, 1168, 640), 14, fill=RED, outline=(10, 10, 14), width=6); txt(d, (990, 601), "CAR DUŠAN", F(46), (255, 255, 255), 0, "mm")
im.convert("RGB").save(O + "tumbnejl_2_dusan.jpg", quality=93)

# 3) 1459: Srbija nestaje (osmanska mapa + Lazar)
im = vin(pop(cover(S + "b/frame-00-at-5s.png", W, H, 0.4, 0.35, 1.25)).convert("RGBA"), 0.5)
gr = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(gr).rectangle((0, 0, W, H), fill=(120, 0, 0, 60)); im.alpha_composite(gr)
frame(im, "slike/foto/smederevo_0.jpg", (50, 170, 430, 560), (0.5, 0.5)); d = ImageDraw.Draw(im)
txt(d, (470, 120), "1459.", F(150), YEL, 13); txt(d, (470, 300), "SRBIJA", F(128), (255, 255, 255), 12); txt(d, (470, 450), "NESTAJE", F(128), RED, 12)
im.convert("RGB").save(O + "tumbnejl_3_kraj.jpg", quality=93)
print("ok")
