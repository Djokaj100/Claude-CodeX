# Brz pregled: granice za datu godinu preko satelita (PIL)
import json, math, sys
from PIL import Image, ImageDraw
from shapely.geometry import shape
Image.MAX_IMAGE_PIXELS = None
R0 = 20037508.342789244
M = json.load(open("sat/z8.json")); base = Image.open("sat/z8.jpg")
G = json.load(open("geo.json"))
def P(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - M["W"]) / M["res"] / 4, (M["N"] - y) / M["res"] / 4)
def alive(r, d):
    return r["start"] <= d and (r["end"] == "9999" or r["end"] > d)
for d in sys.argv[1:]:
    im = base.resize((base.size[0] // 4, base.size[1] // 4)).convert("RGBA"); ov = Image.new("RGBA", im.size); dr = ImageDraw.Draw(ov)
    L = [r for r in G if alive(r, d) and r["lvl"] == 2]
    names = []
    for i, r in enumerate(L):
        g = shape(r["geom"]); polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        h = (hash(r["name"]) % 360); col = tuple(int(c) for c in __import__("colorsys").hsv_to_rgb(h / 360, .7, .95) and [255 * v for v in __import__("colorsys").hsv_to_rgb(h / 360, .7, .95)])
        for p in polys:
            dr.polygon([P(*c) for c in p.exterior.coords], fill=col + (90,), outline=(255, 255, 255, 230))
        c = g.representative_point(); x, y = P(c.x, c.y); dr.text((x, y), r["name"][:22], fill=(255, 255, 255, 255))
        names.append(r["name"])
    Image.alpha_composite(im, ov).convert("RGB").save(f"/tmp/claude-0/s/797452739450/scratchpad/pv_{d}.jpg")
    print(d, sorted(names))
