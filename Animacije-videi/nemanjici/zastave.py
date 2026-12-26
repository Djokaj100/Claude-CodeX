# Srednjovekovne zastave 480x360 (pojednostavljeni grbovi, nacrtani ovde)
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 480, 360; O = "data/fl/"
FB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 92)
def new(c): im = Image.new("RGB", (W, H), c); return im, ImageDraw.Draw(im)
def cross(d, c, w=46, cx=240, cy=180): d.rectangle([cx - w / 2, 0, cx + w / 2, H], fill=c); d.rectangle([0, cy - w / 2, W, cy + w / 2], fill=c)
GOLD, RED, BLUE = "#e8b923", "#b5121b", "#1f3f8f"
im, d = new(RED); d.rectangle([0, H / 2, W, H], fill=BLUE); im.save(O + "rs.png")                    # Nemanjići: crveno-plavi barjak
im, d = new("#a3121b"); cross(d, GOLD, 40)                                                          # Vizantija: krst i četiri ognjila (B)
for (x, y, fl) in ((120, 90, 1), (360, 90, 0), (120, 270, 1), (360, 270, 0)):
    t = Image.new("RGBA", (120, 120)); ImageDraw.Draw(t).text((60, 60), "B", fill=GOLD, font=FB, anchor="mm"); t = t.transpose(Image.FLIP_LEFT_RIGHT) if fl else t; im.paste(t, (x - 60, y - 60), t)
im.save(O + "vz.png")
im, d = new("#8f1d21"); d.rectangle([222, 50, 258, 310], fill=GOLD); d.rectangle([150, 110, 330, 146], fill=GOLD); d.rectangle([180, 190, 300, 222], fill=GOLD); im.save(O + "bg.png")  # Bugarska
im, d = new("#ffffff")
for i in range(8): d.rectangle([0, i * H / 8, W, (i + 1) * H / 8], fill="#c8102e" if i % 2 == 0 else "#ffffff")
im.save(O + "hu.png")                                                                                # Arpadovići: crveno-bele pruge
im, d = new("#9e1b32"); d.ellipse([170, 80, 310, 220], outline=GOLD, width=14); d.rectangle([205, 200, 275, 290], fill=GOLD); d.line([240, 205, 240, 285], fill="#9e1b32", width=6); im.save(O + "ve.png")  # Venecija
im, d = new("#1c3f94"); d.polygon([(0, 40), (40, 0), (W, H - 40), (W - 40, H)], fill="#ffffff")       # Kotromanići: plavo, bela kosa traka, ljiljani
for (x, y) in ((330, 80), (400, 140), (80, 220), (150, 290), (420, 60), (60, 300)):
    d.polygon([(x, y - 22), (x + 14, y), (x, y + 22), (x - 14, y)], fill=GOLD)
im.save(O + "bs.png")
im, d = new("#ffffff"); cross(d, "#c8102e", 56); im.save(O + "lat.png")                              # krstaši (Latini, Solun, Ahaja, Atina)
im, d = new("#c4161c"); d.polygon([(0, H), (W, 0), (W, H)], fill=GOLD); im.save(O + "ep.png")          # Epir
im, d = new("#2a5aa8"); cross(d, GOLD, 40); im.save(O + "duk.png")                                    # Duklja
im, d = new(GOLD)
for i in range(3): d.rectangle([0, 50 + i * 100, W, 90 + i * 100], fill="#b5121b")
im.save(O + "hum.png")                                                                               # Hum
im, d = new("#c4161c"); d.line([0, 0, W, H], fill=GOLD, width=50); d.line([0, H, W, 0], fill=GOLD, width=50); im.save(O + "zet.png")  # Zeta
im, d = new("#1d4fa0"); d.ellipse([190, 130, 290, 230], fill=GOLD); d.rectangle([232, 40, 248, 320], fill=GOLD); im.save(O + "wal.png")  # Vlaška
im, d = new("#a3161c"); d.ellipse([175, 115, 305, 245], fill=GOLD); d.ellipse([215, 165, 265, 215], fill="#a3161c"); im.save(O + "mol.png")  # Moldavija
print("zastave ok")
