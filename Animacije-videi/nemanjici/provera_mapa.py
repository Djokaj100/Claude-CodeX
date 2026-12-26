import json, sys
from PIL import Image, ImageDraw, ImageFont
G = json.load(open("data/granice.json")); im0 = Image.open("sat/z8.jpg").convert("RGB")
C = {"rs": "#c8102e", "duk": "#7a4fbf", "hum": "#4f8fbf", "bs": "#2a5bd7", "vz": "#8e2a8e", "hu": "#3c8d3c", "ve": "#e0a030", "bg": "#2fb36b", "lat": "#999999", "ep": "#d9d040",
     "tr": "#6b0f1a", "du": "#ffffff", "alb": "#222222", "zet": "#e07070", "wal": "#2050a0", "mol": "#4060c0", None: "#555555"}
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34); out = []
for y in sys.argv[1:]:
    im = im0.copy(); d = ImageDraw.Draw(im, "RGBA")
    for o in G["F"]:
        if o["s"] <= y < o["e"]:
            c = C.get(o["fk"], "#555")
            for r in o["R"]: d.polygon([tuple(p) for p in r], fill=c + "b0", outline="#000000")
    for o in G["F"]:
        if o["s"] <= y < o["e"] and o["lab"]: d.text(tuple(o["an"]), o["lab"], fill="white", font=F, anchor="mm", stroke_width=3, stroke_fill="black")
    d.text((60, 60), y[:4], fill="yellow", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120), stroke_width=4, stroke_fill="black")
    out.append(im.crop((1000, 800, 4400, 3600)).resize((850, 700)))
S = Image.new("RGB", (850 * 4, 700 * ((len(out) + 3) // 4)))
for i, o in enumerate(out): S.paste(o, ((i % 4) * 850, (i // 4) * 700))
S.save("/tmp/claude-0/s/797452739450/scratchpad/mape.jpg", quality=80)
