import json, sys, colorsys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
G = json.load(open("data/granice.json")); K = 0.25
base = Image.open("sat/z8.jpg").convert("RGB"); base = base.resize((int(base.width * K), int(base.height * K)))
COL = {}
def run(dates, out):
    tiles = []
    for d in dates:
        c = base.copy(); ov = Image.new("RGBA", c.size, 0); dr = ImageDraw.Draw(ov)
        al = [o for o in G["F"] if o["s"] <= d < o["e"] and o["fk"]]
        for o in al:
            h = (sum(map(ord, o["L"])) * 37 % 360) / 360; col = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h, 0.75, 0.95))
            for r in o["R"]:
                pts = [(x * K, y * K) for x, y in r]
                if len(pts) > 2: dr.polygon(pts, fill=col + (150,), outline=(255, 255, 255, 255))
        c.paste(ov, (0, 0), ov); dl = ImageDraw.Draw(c); f = ImageFont.load_default(14)
        for o in al: dl.text((o["an"][0] * K, o["an"][1] * K), o["lab"] or o["L"], fill="white", font=f, stroke_width=2, stroke_fill="black", anchor="mm")
        dl.text((10, 10), d, fill="yellow", font=ImageFont.load_default(28), stroke_width=3, stroke_fill="black"); tiles.append(c)
    w, h = tiles[0].size; cols = 3; S_ = Image.new("RGB", (w * cols, h * ((len(tiles) + cols - 1) // cols)))
    for i, t in enumerate(tiles): S_.paste(t, ((i % cols) * w, (i // cols) * h))
    S_.save(out, quality=85)
run(sys.argv[2].split(","), sys.argv[1])
