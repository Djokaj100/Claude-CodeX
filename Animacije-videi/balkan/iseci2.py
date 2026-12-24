# Bela pozadina -> providna: flood fill od ivica sa malom tolerancijom (unutrašnje bele površine ostaju), ili "kartica" (fotografija sa okvirom)
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert("RGB"); a = np.asarray(im)
if mode == "kartica":
    crop = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    if crop: im = im.crop(crop)
    w, h = im.size; s = 600 / w; im = im.resize((600, round(h * s)), Image.LANCZOS); w, h = im.size; b = 10
    o = Image.new("RGBA", (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); m = Image.new("L", o.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, o.width - 1, o.height - 1], 26, fill=255)
    fr = Image.new("RGBA", o.size, (255, 255, 255, 255)); o.paste(fr, (0, 0), m)
    m2 = Image.new("L", im.size, 0); ImageDraw.Draw(m2).rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=255); o.paste(im, (b, b), m2)
else:
    tol = int(mode); bgr = cv2.cvtColor(a, cv2.COLOR_RGB2BGR); h, w = bgr.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
    for x in range(0, w, 7):
        for y in (0, h - 1): cv2.floodFill(bgr.copy(), m, (x, y), 0, (tol,) * 3, (tol,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    for y in range(0, h, 7):
        for x in (0, w - 1): cv2.floodFill(bgr.copy(), m, (x, y), 0, (tol,) * 3, (tol,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    al = 255 - m[1:-1, 1:-1]; al = cv2.morphologyEx(al, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); al = cv2.GaussianBlur(al, (3, 3), 0)
    o = Image.fromarray(np.dstack([a, al])); ys, xs = np.where(al > 20); o = o.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
if o.height > 640: o = o.resize((round(o.width * 640 / o.height), 640), Image.LANCZOS)
o.save(dst); print(dst, o.size)
