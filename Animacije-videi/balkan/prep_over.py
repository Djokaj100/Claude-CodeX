# Široka pozadinska mapa (200 m): ceo kadar pokriven, susedi vidljivi ali prigušeni, 6 zemalja osvetljeno. Piše video/assets/tiles/over.jpg + OV u geo.json
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt
O = json.load(open("sat_siri/mozaik.json")); w, h = O["w"], O["h"]; nx, ny = -O["ox"] // 4, -O["oy"] // 4
big = np.moveaxis(np.load("sat_siri/mozaik.npy"), 0, -1).astype(np.float32) / 255.0
M = json.load(open("sat/mozaik.json")); main = np.load("sat/mozaik.npy", mmap_mode="r")
hh, ww = M["h"] // 4, M["w"] // 4
sm = np.zeros((hh, ww, 3), np.float32)
for r in range(0, hh, 256):
    r1 = min(hh, r + 256); blk = np.asarray(main[:, r * 4:r1 * 4, :ww * 4]).astype(np.float32) / 255.0
    sm[r:r1] = np.moveaxis(blk.reshape(3, r1 - r, 4, ww, 4).mean((2, 4)), 0, -1)
v = sm.sum(2) > 0.05; wt = np.clip(distance_transform_edt(v) / 40.0, 0, 1)[..., None]
reg = big[ny:ny + hh, nx:nx + ww]; big[ny:ny + hh, nx:nx + ww] = reg * (1 - wt) + sm * wt
del sm, reg, main
valid = big.sum(2, keepdims=True) > 0.02; img = np.where(valid, big, np.array([0.07, 0.11, 0.17], np.float32))
img = np.power(np.clip(img * 1.08, 0, 1), 0.82); g = img.mean(2, keepdims=True); img = np.clip(g + (img - g) * 1.32, 0, 1)
G = json.load(open("video/assets/geo.json"))
mask = Image.new("L", (w, h), 0); dr = ImageDraw.Draw(mask)
for r in G["country"]: dr.polygon([(x / 4 + nx, y / 4 + ny) for x, y in r], fill=255)
mk = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.5)))[..., None].astype(np.float32) / 255.0
g = img.mean(2, keepdims=True); o = img * mk + (g * 0.4 + img * 0.6) * 0.55 * (1 - mk)
Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save("video/assets/tiles/over.jpg", quality=88)
G["OV"] = {"x": -nx * 4, "y": -ny * 4, "k": 4}; json.dump(G, open("video/assets/geo.json", "w")); print("ok", w, h, G["OV"])
