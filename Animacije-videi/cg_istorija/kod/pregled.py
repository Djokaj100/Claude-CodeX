import json, math, sys, colorsys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
G = json.load(open("data/granice.json")); Z9 = json.load(open("sat/z9.json")); Z8 = G["Z8"]
im0 = Image.open("sat/z9.jpg")
def run(dates, bb, out, sc=1.0):
    a = ((bb[0]), (bb[1])); 
    def p9(X, Y):  # z8 px -> z9 crop px
        x = X * Z8["res"] + Z8["W"]; y = Z8["N"] - Y * Z8["res"]; return ((x - Z9["W"]) / Z9["res"], (Z9["N"] - y) / Z9["res"])
    R0 = 20037508.342789244
    def ll9(lo, la): x = lo * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(la) / 2)) * R0 / math.pi; return ((x - Z9["W"]) / Z9["res"], (Z9["N"] - y) / Z9["res"])
    A = ll9(bb[0], bb[3]); B = ll9(bb[2], bb[1]); cr = im0.crop((int(A[0]), int(A[1]), int(B[0]), int(B[1]))).convert("RGB")
    tiles = []
    for d in dates:
        c = cr.copy(); ov = Image.new("RGBA", c.size, 0); dr = ImageDraw.Draw(ov); dl = ImageDraw.Draw(c)
        al = [o for o in G["F"] if o["s"] <= d < o["e"] and o["fk"]]
        for o in al:
            h = (hash(o["L"]) % 360) / 360; col = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h, 0.8, 0.9))
            m = Image.new("L", c.size, 0); dm = ImageDraw.Draw(m)
            for r in o["R"]:
                pts = [tuple(q - s for q, s in zip(p9(*p), A)) for p in r]
                if len(pts) > 2:
                    mm = Image.new("L", c.size, 0); ImageDraw.Draw(mm).polygon(pts, fill=255)
                    from PIL import ImageChops; m = ImageChops.logical_xor(m.convert("1"), mm.convert("1")).convert("L")
            ov.paste(Image.new("RGBA", c.size, col + (120,)), (0, 0), m)
            for r in o["R"]:
                pts = [tuple(q - s for q, s in zip(p9(*p), A)) for p in r]
                if len(pts) > 2: dr.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=2)
        c.paste(ov, (0, 0), ov); dl = ImageDraw.Draw(c); f = ImageFont.load_default(16)
        for o in al:
            x, y = [q - s for q, s in zip(p9(*o["an"]), A)]
            if 0 < x < c.width and 0 < y < c.height: dl.text((x, y), o["lab"] or o["L"], fill="white", font=f, stroke_width=2, stroke_fill="black", anchor="mm")
        dl.text((10, 10), d, fill="yellow", font=ImageFont.load_default(28), stroke_width=3, stroke_fill="black")
        tiles.append(c.resize((int(c.width * sc), int(c.height * sc))))
    w, h = tiles[0].size; n = len(tiles); cols = 3; S_ = Image.new("RGB", (w * cols, h * ((n + cols - 1) // cols)))
    for i, t in enumerate(tiles): S_.paste(t, ((i % cols) * w, (i // cols) * h))
    S_.save(out)
if __name__ == "__main__":
    run(sys.argv[2].split(","), (17.9, 41.75, 20.9, 43.75), sys.argv[1], 0.6)
