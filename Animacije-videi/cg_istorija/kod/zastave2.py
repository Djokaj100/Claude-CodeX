# zastave za Crnu Goru (dodatak): crnogorski krstaš, kneževina/kraljevina, Transilvanija; moderne iz projekta Granice
import shutil
from PIL import Image, ImageDraw, ImageFont
from PIL import ImageOps
W, H = 480, 360; O = "data/fl/"; GF = "/root/Animacije-videi/granice/data/fl/"
im = Image.new("RGB", (W, H), "#b8141c"); d = ImageDraw.Draw(im); d.rectangle([205, 40, 275, 320], fill="#ffffff"); d.rectangle([110, 145, 370, 215], fill="#ffffff"); im.save(O + "cg.png")
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
for i, c in enumerate(("#c8102e", "#1c3f94", "#ffffff")): d.rectangle([0, i * H / 3, W, (i + 1) * H / 3], fill=c)
im.save(O + "cgk.png")
im = Image.new("RGB", (W, H), "#2a4f9c"); d = ImageDraw.Draw(im); d.rectangle([0, H / 2, W, H], fill="#c8102e"); d.ellipse([200, 140, 280, 220], fill="#e8b923"); im.save(O + "trn.png")
for src, dst in (("hbk", "au"), ("at", "at"), ("rs0", "srb"), ("rs", "rsm"), ("al", "al"), ("gr", "gr"), ("bg", "bgm"), ("ro", "ro"), ("yu1", "yu"), ("ba", "ba"), ("hr", "hr"), ("mk", "mk"), ("fr", "fr"), ("du", "du"), ("hu", "hun")):
    shutil.copy(GF + src + ".png", O + dst + ".png")
me = Image.open(GF + "me.png").convert("RGB"); w, h = me.size; b = int(w * 0.035); me = me.crop((b, b, w - b, h - b)).resize((W, H)); me.save(O + "me.png")
# žetoni vojske
EF = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch):
    im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=EF, embedded_color=True, anchor="mm"); return im
for k, ch in (("cg", "⚔️"), ("cgk", "⚔️"), ("au", "🛡️"), ("srb", "🛡️"), ("tr", "🏹"), ("fr", "🛡️"), ("ru", "🛡️")):
    N = 256; fl = Image.open(f"data/fl/{k if k != 'ru' else 'cg'}.png").convert("RGBA").resize((N + 120, N)).crop((60, 0, N + 60, N))
    m = Image.new("L", (N, N)); ImageDraw.Draw(m).ellipse([0, 0, N - 1, N - 1], fill=255)
    out = Image.new("RGBA", (N, N)); out.paste(fl, (0, 0), m); d = ImageDraw.Draw(out)
    d.ellipse([0, 0, N - 1, N - 1], outline="#ffd34d", width=10); d.ellipse([46, 46, N - 47, N - 47], fill="#f6efe0", outline="#ffffff", width=6)
    e = emoji(ch).resize((118, 118), Image.LANCZOS); out.paste(e, ((N - 118) // 2, (N - 118) // 2), e); out.save(f"data/fl/tok_{k}.png")
print("ok")
