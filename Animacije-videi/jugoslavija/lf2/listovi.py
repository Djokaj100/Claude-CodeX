# Kontakt listovi kandidata (sličice sa brojevima) za izbor slika
import json, os, ssl, time, urllib.request, sys
from PIL import Image, ImageDraw
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
K = json.load(open("kand2.json")); MAXN = 48
for k, files in K.items():
    if not files: continue
    d = f"foto_kand/{k.replace(' ', '')}"; os.makedirs(d, exist_ok=True); items = list(files.items())[:MAXN]; ims = []
    for i, (fn, th) in enumerate(items):
        f = f"{d}/{i:02d}.jpg"
        if not os.path.exists(f):
            try: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(th, headers=UA), context=CA, timeout=30).read()); time.sleep(0.4)
            except Exception: continue
        try: ims.append((i, Image.open(f).convert("RGB")))
        except Exception: pass
    W = 8; sh = Image.new("RGB", (W * 200, ((len(ims) + W - 1) // W) * 170), (30, 30, 30)); dr = ImageDraw.Draw(sh)
    for j, (i, im) in enumerate(ims):
        im.thumbnail((196, 146)); x, y = (j % W) * 200, (j // W) * 170; sh.paste(im, (x + 2, y + 2)); dr.text((x + 4, y + 150), f"{i} {items[i][0][:26]}", fill=(255, 255, 0))
    sh.save(f"/tmp/claude-0/s/797452739450/scratchpad/ks_{k.replace(' ', '')}.jpg", quality=85); print(k, len(ims), flush=True)
