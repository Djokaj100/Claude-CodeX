# 2 tumbnejla za "Šta da Turci nikad nisu došli na Balkan?" (1280x720)
import math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
S = "/tmp/claude-0/s/797452739450/scratchpad/th2/"; O = "/home/user/Claude-CodeX/Animacije-videi/alt_balkan/tumbnejl/"; W, H = 1280, 720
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
def portrait(p, w, h, cy=0.15):
    im = Image.open(p).convert("RGB"); s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * cy); return pop(im.crop((x, y, x + w, y + h)), 1.1)
def card(im, p, px, py, pw, ph, cy=0.12):
    sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).rectangle((px - 6, py + 6, px + pw + 26, py + ph + 26), fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rectangle((px - 12, py - 12, px + pw + 12, py + ph + 12), fill=GOLD); d.rectangle((px - 4, py - 4, px + pw + 4, py + ph + 4), fill=BK)
    im.paste(portrait(p, pw, ph, cy), (px, py))
def nobig(im, cx, cy, r):  # precrtan polumesec: crveni krug sa crtom
    d = ImageDraw.Draw(im)
    for c, w in ((BK, 30), (RED, 20)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=w); a = math.radians(45)
        d.line((cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a)), fill=c, width=w)

def band(im, y0, a=235):
    g = Image.new("RGBA", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(y0, H): gd.line((0, y, W, y), fill=(0, 0, 0, int(a * min(1, (y - y0) / 70))))
    im.alpha_composite(g)
def crescent(im, cx, cy, r):
    d = ImageDraw.Draw(im); d.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=BK); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(22, 128, 60))
    q = r * 0.62; d.ellipse((cx - q - r * 0.12, cy - q, cx + q - r * 0.12, cy + q), fill=WH); q2 = r * 0.52; d.ellipse((cx - q2 + r * 0.02, cy - q2, cx + q2 + r * 0.02, cy + q2), fill=(22, 128, 60))
    st = [(cx + r * 0.42 + math.cos(math.radians(-90 + i * 36)) * (r * 0.2 if i % 2 == 0 else r * 0.08), cy + math.sin(math.radians(-90 + i * 36)) * (r * 0.2 if i % 2 == 0 else r * 0.08)) for i in range(10)]
    d.polygon(st, fill=WH)

# 1) Dušan + precrtani polumesec + "BALKAN BEZ TURAKA?"
im = pop(cover(S + "f20.png", 0.75, 0.35, 1.35)).convert("RGBA")
card(im, "slike/foto/dusan_0.jpg", 50, 170, 340, 430, 0.08)
crescent(im, 1000, 400, 150); nobig(im, 1000, 400, 165)
grad(im, True, 210, 230); band(im, 560); d = ImageDraw.Draw(im)
txt(d, (W / 2, 22), "BALKAN BEZ TURAKA?", F(92), WH, 12, "ma")
txt(d, (W / 2, 700), "1355 → 2026", F(70), YEL, 11, "md")
im.convert("RGB").save(O + "tumb_1_bez_turaka.jpg", quality=93)

# 2) Carstvo Srba i Romeja: Carigrad je srpski
im = pop(cover(S + "f62.png", 0.8, 0.35, 1.35)).convert("RGBA")
grad(im, True, 250, 235); band(im, 540, 245); d = ImageDraw.Draw(im)
txt(d, (W / 2, 20), "ŠTA DA DUŠAN", F(86), WH, 12, "ma"); txt(d, (W / 2, 112), "NIJE UMRO?", F(86), YEL, 12, "ma")
txt(d, (W / 2, 700), "CARIGRAD 1356.", F(70), WH, 11, "md")
im.convert("RGB").save(O + "tumb_2_dusan_carigrad.jpg", quality=93)
print("ok")
