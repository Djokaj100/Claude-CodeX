# zastave za alternativni Balkan (480x360) + žetoni vojske
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
W, H = 480, 360; O = "data/fl/"
def star(d, x, y, r, c):
    d.polygon([(x + (r if k % 2 == 0 else r * 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5), y + (r if k % 2 == 0 else r * 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)], fill=c)
def new(c): im = Image.new("RGB", (W, H), c); return im, ImageDraw.Draw(im)
GOLD = "#e8b923"
# carski orao (iz srpskog barjaka) na drugoj podlozi
rs = np.array(Image.open(O + "rs.png").convert("RGB")).astype(int); bg = rs[3, 3]
mask = np.abs(rs - bg).sum(2) > 90
def eagle(col, scale=1.0):
    out = np.zeros_like(rs); out[:] = Image.new("RGB", (1, 1), col).getpixel((0, 0)); out[mask] = rs[mask]
    im = Image.fromarray(out.astype(np.uint8))
    if scale != 1.0:
        e = Image.fromarray(np.where(mask[..., None], rs, 0).astype(np.uint8)); m = Image.fromarray((mask * 255).astype(np.uint8))
        w, h = int(W * scale), int(H * scale); e, m = e.resize((w, h)), m.resize((w, h)); im = Image.new("RGB", (W, H), col); im.paste(e, ((W - w) // 2, (H - h) // 2), m)
    return im
eagle("#9c1424").save(O + "csr.png")                          # Carstvo Srba i Romeja: srpska crvena + zlatni orao
im = eagle("#173a7a", 0.8); d = ImageDraw.Draw(im)            # Balkanska unija: plavo, orao, venac zvezda
for k in range(12):
    a = k / 12 * 2 * math.pi; x, y = 240 + 160 * math.cos(a), 180 + 150 * math.sin(a)
    star(d, x, y, 17, GOLD)
im.save(O + "uni.png")
def crescent(d, cx, cy, r, bgc, c="#ffffff", star=False):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c); d.ellipse([cx - r * 0.55, cy - r * 0.82, cx + r * 1.05, cy + r * 0.82], fill=bgc)
    if star: globals()['star'](d, cx + r * 0.98, cy, r * 0.36, c)
im, d = new("#2f6f73"); crescent(d, 220, 180, 95, "#2f6f73"); im.save(O + "bey.png")                 # anadolski begovi
im, d = new("#d01c24"); crescent(d, 200, 180, 100, "#d01c24", star=True); im.save(O + "ana.png")     # Anadolijska republika
im, d = new("#000000"); d.rectangle([0, 120, W, 240], fill="#ffffff"); d.rectangle([0, 240, W, H], fill="#d00000"); im.save(O + "ger.png")  # Nemačko carstvo
im, d = new("#3b8fd0"); d.ellipse([180, 110, 300, 230], outline=GOLD, width=16); d.rectangle([232, 60, 248, 300], fill=GOLD); d.rectangle([180, 280, 300, 296], fill=GOLD); im.save(O + "hor.png")  # Zlatna horda / Krimski kanat
im, d = new("#111111")
for (x, y) in ((240, 120), (180, 225), (300, 225)): d.ellipse([x - 42, y - 42, x + 42, y + 42], outline=GOLD, width=14)
im.save(O + "tim.png")                                                                                # Timur: tri kruga

# Dubrovnik: crveno-bele pruge iz grba (bez natpisa)
im, d = new("#ffffff")
for k in range(4): d.rectangle([0, 45 + k * 80, W, 85 + k * 80], fill="#c8102e")
im.save(O + "du.png")
im, d = new("#c60b1e"); d.rectangle([0, 90, W, 270], fill="#ffc400"); im.save(O + "es.png")          # Španija
im, d = new("#ffffff"); d.rectangle([205, 0, 275, H], fill="#ce1124"); d.rectangle([0, 145, W, 215], fill="#ce1124"); im.save(O + "en.png")  # Engleska
# anadolske begovine: svaka svoja boja + polumesec
for k, c in (("b_osm", "#2e7d4f"), ("b_kre", "#7a5c2e"), ("b_ayd", "#b5651d"), ("b_sar", "#c9a227"), ("b_ger", "#5b7fa3"), ("b_isf", "#6b4c8a"), ("b_ank", "#8a3b3b"),
             ("b_krm", "#2f6f73"), ("b_tek", "#a0522d"), ("b_mnt", "#3d6b2e"), ("b_ere", "#4a5d7a")):
    im, d = new(c); crescent(d, 220, 180, 80, c); im.save(O + k + ".png")
# žetoni
EF = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch):
    im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=EF, embedded_color=True, anchor="mm"); return im
for k, ch in (("rs", "⚔️"), ("csr", "⚔️"), ("uni", "⚔️"), ("tr", "🏹"), ("tim", "🏹"), ("hu", "🛡️"), ("fr", "🛡️"), ("ger", "🛡️"), ("bs", "🐎"), ("ve", "⛵"), ("du", "⛵"), ("hor", "🏹"), ("de", "🛡️")):
    N = 256; src = "au" if k == "de" else k
    fl = Image.open(f"{O}{src}.png").convert("RGBA").resize((N + 120, N)).crop((60, 0, N + 60, N))
    m = Image.new("L", (N, N)); ImageDraw.Draw(m).ellipse([0, 0, N - 1, N - 1], fill=255)
    out = Image.new("RGBA", (N, N)); out.paste(fl, (0, 0), m); d = ImageDraw.Draw(out)
    d.ellipse([0, 0, N - 1, N - 1], outline="#ffd34d", width=10); d.ellipse([46, 46, N - 47, N - 47], fill="#f6efe0", outline="#ffffff", width=6)
    e = emoji(ch).resize((118, 118), Image.LANCZOS); out.paste(e, ((N - 118) // 2, (N - 118) // 2), e); out.save(f"{O}tok_{k}.png")
print("ok")
