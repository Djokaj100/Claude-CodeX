# Kontakt listovi kandidata (sličice, numerisane) za izbor
import json, os, io, ssl, time, urllib.request, re
from PIL import Image, ImageDraw, ImageFont
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
K = json.load(open("kand.json")); os.makedirs("th", exist_ok=True); os.makedirs("listovi", exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(15 * (i + 1))
        except Exception: time.sleep(5)
    return None
for k, d in K.items():
    if os.path.exists(f"listovi/{k}.jpg"): continue
    items = list(d.items())[:20]; W = Image.new("RGB", (5 * 300, 4 * 260), "#222"); dr = ImageDraw.Draw(W)
    for i, (fn, th) in enumerate(items):
        p = f"th/{k}_{i}.jpg"
        if not os.path.exists(p):
            b = get(th); time.sleep(0.4)
            if not b: continue
            try: Image.open(io.BytesIO(b)).convert("RGB").save(p)
            except Exception: continue
        im = Image.open(p); im.thumbnail((290, 220)); W.paste(im, ((i % 5) * 300 + 5, (i // 5) * 260 + 5))
        dr.text(((i % 5) * 300 + 8, (i // 5) * 260 + 228), f"{i} {im.size[0]}x{im.size[1]}", fill="yellow", font=F)
    W.save(f"listovi/{k}.jpg"); print(k, flush=True)
