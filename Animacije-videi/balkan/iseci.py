# Iseca proizvod sa slike (providna pozadina): postojeća providnost, bela pozadina (flood fill) ili GrabCut; snima PNG u video/assets/proizvodi
import sys, numpy as np, cv2
from PIL import Image
def iseci(src, dst, rect=None, white=None):
    im = Image.open(src); im = im.convert("RGBA"); a = np.asarray(im).copy()
    if a[..., 3].min() < 250 and rect is None:  # već providna
        al = a[..., 3]
    else:
        bgr = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR); h, w = al_shape = bgr.shape[:2]
        mask = np.full((h, w), cv2.GC_PR_FGD, np.uint8)
        if white is not None:  # svetla pozadina povezana sa ivicom = sigurna pozadina
            ff = bgr.copy(); m2 = np.zeros((h + 2, w + 2), np.uint8)
            for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
                cv2.floodFill(ff, m2, p, (255, 0, 255), (white,) * 3, (white,) * 3, cv2.FLOODFILL_FIXED_RANGE if False else 4)
            bgm = m2[1:-1, 1:-1] > 0; mask[bgm] = cv2.GC_BGD
            mask[cv2.erode((~bgm).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = cv2.GC_PR_FGD
        if rect:
            x0, y0, x1, y1 = rect; out = np.ones((h, w), bool); out[y0:y1, x0:x1] = False; mask[out] = cv2.GC_BGD
        bg_, fg_ = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(bgr, mask, None, bg_, fg_, 6, cv2.GC_INIT_WITH_MASK)
        al = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(al)
        if n > 1:
            keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.02 * st[1:, cv2.CC_STAT_AREA].max()]
            al = np.isin(lab, keep).astype(np.uint8) * 255
        al = cv2.GaussianBlur(al, (3, 3), 0)
    a[..., 3] = al; ys, xs = np.where(al > 20); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    o = Image.fromarray(a); 
    if o.height > 640: o = o.resize((round(o.width * 640 / o.height), 640), Image.LANCZOS)
    o.save(dst); print(dst, o.size)
if __name__ == "__main__":
    import json; iseci(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "-" else None, int(sys.argv[4]) if len(sys.argv) > 4 else None)
