# v2: još jači tumbnejli — krupna lica sa fresaka, svetleće granice carstva, pukotina, velike brojke
import numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps, ImageChops
S = "/tmp/claude-0/s/797452739450/scratchpad/nth/"; FO = "/root/Animacije-videi/nemanjici2/slike/foto/"
O = "/home/user/Claude-CodeX/Animacije-videi/nemanjici/tumbnejl2/"; W, H = 1280, 720
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
BK, WH, YEL, RED, GRN = (0, 0, 0), (255, 255, 255), (255, 214, 0), (230, 25, 35), (30, 170, 80)
FACE = {"dusan": ("dusan_0.jpg", (0.17, 0.07, 0.83, 0.66)), "nemanja": ("nemanja_0.jpg", (0.13, 0.02, 0.62, 0.36)),
        "uros": ("uros5_0.jpg", (0.24, 0.03, 0.76, 0.52)), "milutin": ("milutin_0.jpg", (0.42, 0.01, 0.86, 0.36)),
        "sava": ("hilandar_1.jpg", (0.1, 0.05, 0.85, 0.72)), "prvo": ("prvovencani_0.png", (0.1, 0.1, 0.9, 0.78))}
def pop(im, c=1.3, k=1.15, b=1.0): return ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(k)).enhance(b)
def cover(im, w, h, cx=0.5, cy=0.5, z=1.0):
    s = max(w / im.width, h / im.height) * z; im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def face(k, w, h):
    f, (a, b, c, d) = FACE[k]; im = Image.open(FO + f).convert("RGB"); im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    return pop(cover(im, w, h), 1.25, 1.18).filter(ImageFilter.UnsharpMask(3, 120, 2))
def feather(w, h, inset=0.06, blur=40, shape="ell"):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); box = (w * inset, h * inset, w * (1 - inset), h * (1 - inset))
    (d.ellipse if shape == "ell" else d.rectangle)(box, fill=255); return m.filter(ImageFilter.GaussianBlur(blur))
def txt(d, xy, s, f, fill, sw=12, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=BK, anchor=anchor)
def fit(s, w, n0):
    n = n0
    while ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=F(n)) > w and n > 20: n -= 2
    return F(n)
def vign(im, a=200, r=0.25):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-W * r, -H * r * 1.3, W * (1 + r), H * (1 + r * 1.3)), fill=255)
    m = ImageOps.invert(m.filter(ImageFilter.GaussianBlur(140))).point(lambda v: v * a // 255); im.paste((0, 0, 0), (0, 0), m)
def map_and_glow(p, cx, cy, z, dark=0.75, col=YEL):
    m = cover(Image.open(S + p).convert("RGB"), W, H, cx, cy, z); a = np.asarray(m).astype(int)
    red = ((a[..., 0] > 110) & (a[..., 1] < 80) & (a[..., 2] < 80) & (a[..., 0] > 2 * a[..., 1]))
    mk = Image.fromarray((red * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(31)).filter(ImageFilter.MaxFilter(7))
    edge = ImageChops.subtract(mk.filter(ImageFilter.MaxFilter(5)), mk.filter(ImageFilter.MinFilter(3)))
    base = pop(m, 1.35, 1.12, dark).convert("RGBA")
    out = Image.composite(pop(m, 1.4, 1.12, 1.0).convert("RGBA"), base, mk.filter(ImageFilter.GaussianBlur(3)))  # carstvo jače od okoline
    for b, a_ in ((22, 170), (8, 220), (0, 255)):
        e = edge.filter(ImageFilter.GaussianBlur(b)) if b else edge; e = e.point(lambda v: min(255, v * (2 if b else 1)))
        layer = Image.new("RGBA", (W, H), col + (0,)); layer.putalpha(e.point(lambda v: v * a_ // 255)); out.alpha_composite(layer)
    return out
def ring(im, cx, cy, r, col, w=12):
    g = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=w + 16); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=BK, width=w + 8); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=w)
def circ_face(im, k, cx, cy, r, col=YEL, gray=False):
    f = face(k, 2 * r, 2 * r)
    if gray: f = ImageEnhance.Color(f).enhance(0.15)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).ellipse((cx - r + 10, cy - r + 14, cx + r + 10, cy + r + 14), fill=(0, 0, 0, 220)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    im.paste(f, (cx - r, cy - r), m); ring(im, cx, cy, r, col, 10)
def arrow(d, pts, col, w=26):
    for c, ww in ((BK, w + 16), (col, w)): d.line(pts, fill=c, width=ww, joint="curve")
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; v = np.array([x2 - x1, y2 - y1], float); v /= np.linalg.norm(v); n = np.array([-v[1], v[0]])
    tip = np.array([x2, y2]) + v * 50; L = np.array([x2, y2]) + n * 55; R = np.array([x2, y2]) - n * 55
    d.polygon([tuple(tip + v * 10), tuple(L + n * 10 - v * 6), tuple(R - n * 10 - v * 6)], fill=BK); d.polygon([tuple(tip), tuple(L), tuple(R)], fill=col)
def crack(seed, x0, y0, x1, y1, n=14, amp=40):
    random.seed(seed); pts = [(x0, y0)]
    for i in range(1, n): t = i / n; pts.append((x0 + (x1 - x0) * t + random.uniform(-amp, amp), y0 + (y1 - y0) * t + random.uniform(-amp / 3, amp / 3)))
    return pts + [(x1, y1)]
def badge(d, x, y, s, f, bg, anchor="mm", pad=24):
    b = d.textbbox((x, y), s, font=f, anchor=anchor); d.rounded_rectangle((b[0] - pad - 5, b[1] - pad / 1.4 - 5, b[2] + pad + 5, b[3] + pad / 1.4 + 5), 20, fill=BK)
    d.rounded_rectangle((b[0] - pad, b[1] - pad / 1.4, b[2] + pad, b[3] + pad / 1.4), 16, fill=bg); d.text((x, y), s, font=f, fill=WH, anchor=anchor)

# A) CAR DUŠAN — ogromno lice desno, svetleće carstvo levo
im = map_and_glow("mc.png", 0.62, 0.62, 1.55, 0.6)
fw, fh = 700, 720; f = face("dusan", fw, fh); im.paste(f, (W - fw + 60, 0), feather(fw, fh, 0.0, 60, "rect").point(lambda v: v) )
m2 = Image.new("L", (fw, fh), 0); ImageDraw.Draw(m2).polygon([(120, 0), (fw, 0), (fw, fh), (0, fh)], fill=255); m2 = m2.filter(ImageFilter.GaussianBlur(50))
im2 = map_and_glow("mc.png", 0.62, 0.62, 1.55, 0.6); im2.paste(f, (W - fw + 60, 0), m2); im = im2; vign(im, 190)
d = ImageDraw.Draw(im)
txt(d, (40, 30), "OD CARSTVA", F(104), WH, 13); txt(d, (40, 150), "DO NIČEGA", F(120), RED, 14)
badge(d, 200, 620, "1346 – 1459", F(54), (0, 0, 0))
im.convert("RGB").save(O + "v2_A_od_carstva_do_nicega.jpg", quality=94)

# B) NAPUKLO CARSTVO — mapa 1350 levo, 1459 desno, pukotina, Dušan i Uroš u krugovima
L = map_and_glow("mc.png", 0.5, 0.7, 1.5, 0.78); R = pop(cover(Image.open(S + "me.png").convert("RGB"), W, H, 0.62, 0.75, 1.4), 1.3, 1.15, 0.62).convert("RGBA")
pts = crack(7, 690, -10, 590, H + 10, 12, 55); mk = Image.new("L", (W, H), 0); ImageDraw.Draw(mk).polygon(pts + [(W, H), (W, 0)], fill=255)
im = L.copy(); im.paste(R, (0, 0), mk); d = ImageDraw.Draw(im)
d.line(pts, fill=BK, width=30, joint="curve"); d.line(pts, fill=(255, 245, 210), width=9, joint="curve")
for i in range(2, len(pts) - 2, 3): x, y = pts[i]; d.line([(x, y), (x + random.choice((-1, 1)) * 70, y + 40)], fill=BK, width=10); d.line([(x, y), (x + (70 if i % 2 else -70), y + 40)], fill=(255, 245, 210), width=3)
g = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(g).line(pts, fill=(255, 200, 80, 255), width=40); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
circ_face(im, "dusan", 250, 330, 165, YEL); circ_face(im, "uros", 1030, 330, 165, RED, gray=True)
vign(im, 170); d = ImageDraw.Draw(im)
badge(d, 250, 572, "1350", F(64), RED); badge(d, 1030, 572, "1459", F(64), GRN)
txt(d, (W / 2, H - 18), "ŠTA SE DESILO?", F(96), YEL, 14, "md")
im.convert("RGB").save(O + "v2_B_napuklo_carstvo.jpg", quality=94)

# C) LOZA — 5 lica u krugovima, strelica uspona i pada, poslednji precrtan
im = map_and_glow("mc.png", 0.5, 0.65, 1.45, 0.55); vign(im, 200); d = ImageDraw.Draw(im)
P = [("nemanja", 130, 520, 95), ("sava", 370, 380, 100), ("milutin", 630, 270, 108), ("dusan", 900, 215, 128), ("uros", 1155, 470, 100)]
arrow(d, [(130, 520), (370, 380), (630, 270), (900, 215)], YEL, 22)
arrow(d, [(900, 215), (1080, 330), (1150, 395)], RED, 22)
for k, x, y, r in P: circ_face(im, k, x, y, r, RED if k == "uros" else YEL, gray=(k == "uros"))
d = ImageDraw.Draw(im); x, y, r = 1155, 470, 100
for c, w in ((BK, 34), (RED, 18)): d.line((x - r * 0.75, y - r * 0.75, x + r * 0.75, y + r * 0.75), fill=c, width=w); d.line((x - r * 0.75, y + r * 0.75, x + r * 0.75, y - r * 0.75), fill=c, width=w)
txt(d, (40, 26), "USPON I PAD", F(100), WH, 13); txt(d, (44, 140), "NEMANJIĆA", F(76), YEL, 11)
txt(d, (W - 40, H - 20), "293 GODINE", F(70), WH, 11, "rd")
im.convert("RGB").save(O + "v2_C_uspon_i_pad.jpg", quality=94)

# D) PRE / POSLE — velike godine, crvena strelica, Kosovski boj
L = map_and_glow("mc.png", 0.5, 0.72, 1.7, 0.85); R = pop(cover(Image.open(S + "me.png").convert("RGB"), W, H, 0.62, 0.78, 1.55), 1.3, 1.15, 0.75).convert("RGBA")
im = Image.new("RGBA", (W, H)); im.paste(L.crop((0, 0, 640, H)), (0, 0)); im.paste(R.crop((640, 0, W, H)), (640, 0)); d = ImageDraw.Draw(im)
d.rectangle((628, 0, 652, H), fill=BK); d.rectangle((636, 0, 644, H), fill=WH)
kb = pop(cover(Image.open(FO + "kosovo_0.jpg").convert("RGB"), 340, 340, 0.5, 0.4)); vign(im, 150)
circm = Image.new("L", (340, 340), 0); ImageDraw.Draw(circm).ellipse((0, 0, 339, 339), fill=255)
cx, cy = 640, 430; sh = Image.new("RGBA", (W, H), 0); ImageDraw.Draw(sh).ellipse((cx - 170 + 10, cy - 170 + 14, cx + 180, cy + 184), fill=(0, 0, 0, 220)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
im.paste(kb, (cx - 170, cy - 170), circm); ring(im, cx, cy, 170, RED, 12); d = ImageDraw.Draw(im)
txt(d, (320, 20), "1350", F(150), YEL, 15, "ma"); txt(d, (960, 20), "1459", F(150), (90, 230, 120), 15, "ma")
badge(d, cx, cy - 205, "KOSOVO 1389", F(40), RED)
txt(d, (W / 2, H - 18), "KAKO JE NESTALA?", F(84), WH, 13, "md")
im.convert("RGB").save(O + "v2_D_1350_1459.jpg", quality=94)

# E) PRVI | POSLEDNJI — dva lica stopljena po sredini, mapa u pozadini
im = map_and_glow("mc.png", 0.5, 0.65, 1.5, 0.5)
a = face("nemanja", 640, 720); b = ImageEnhance.Color(face("uros", 640, 720)).enhance(0.55)
ma = Image.new("L", (640, 720), 0); ImageDraw.Draw(ma).rectangle((0, 0, 560, 720), fill=255); ma = ma.filter(ImageFilter.GaussianBlur(45))
mb = ImageOps.mirror(ma); im.paste(a, (0, 0), ma); im.paste(b, (640, 0), mb)
d = ImageDraw.Draw(im); pts = crack(3, 650, -10, 630, H + 10, 10, 30); d.line(pts, fill=BK, width=26, joint="curve"); d.line(pts, fill=YEL, width=8, joint="curve")
vign(im, 160); d = ImageDraw.Draw(im)
txt(d, (40, 26), "PRVI", F(110), YEL, 13); txt(d, (W - 40, 26), "POSLEDNJI", F(100), RED, 13, "ra")
badge(d, 200, 600, "1166", F(64), (0, 0, 0)); badge(d, W - 200, 600, "1371", F(64), RED)
txt(d, (W / 2, H - 16), "ŠTA SE DESILO?", F(72), WH, 12, "md")
im.convert("RGB").save(O + "v2_E_prvi_poslednji.jpg", quality=94)
print("ok")
