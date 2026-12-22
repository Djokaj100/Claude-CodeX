# Veliki mozaik regiona (3857, 50 m) od manjih mozaika: usklađivanje boja + meki prelaz na spojevima
import json, os, numpy as np
from rasterio.warp import transform_bounds
from scipy.ndimage import distance_transform_edt, zoom
A = os.path.expanduser("~/Animacije-videi/")
W0, S0, E0, N0 = 13.1, 40.8, 23.5, 47.0
W, S, E, N = transform_bounds("EPSG:4326", "EPSG:3857", W0, S0, E0, N0); res = 50.0
w, h = int((E - W) / res), int((N - S) / res); print(w, h)
json.dump({"W": W, "S": S, "E": E, "N": N, "res": res, "w": w, "h": h}, open("mozaik.json", "w"))
M = np.lib.format.open_memmap("mozaik.npy", mode="w+", dtype=np.uint8, shape=(3, h, w)); M[:] = 0
K = 8; V = np.zeros((h // K + 1, w // K + 1), bool)  # umanjena maska popunjenog
RAMP = 300.0
for src in ["srbija", "bih", "zapad"]:
    J = json.load(open(A + src + "/sat/mozaik.json")); s = np.load(A + src + "/sat/mozaik.npy", mmap_mode="r")
    dc = round((W - J["W"]) / res); dr = round((J["N"] - N) / res)
    c0, r0 = max(0, -dc), max(0, -dr); c1, r1 = min(w, s.shape[2] - dc), min(h, s.shape[1] - dr)
    # boje: odnos medijana na preklapanju (umanjeno)
    sub = np.asarray(s[:, r0 + dr:r1 + dr:K, c0 + dc:c1 + dc:K]).astype(np.float32); cur = np.asarray(M[:, r0:r1:K, c0:c1:K]).astype(np.float32)
    ov = (sub.sum(0) > 6) & (cur.sum(0) > 6)
    g = np.array([np.median(cur[k][ov]) / max(1, np.median(sub[k][ov])) for k in range(3)]) if ov.sum() > 1000 else np.ones(3)
    g = np.clip(g, 0.75, 1.33); print(src, "gain", g.round(3), int(ov.sum()))
    dist = distance_transform_edt(V) if V.any() else np.zeros_like(V, float)  # px (umanjeno) od ivice popunjenog
    for a in range(r0, r1, 512):
        b = min(r1, a + 512)
        ss = np.asarray(s[:, a + dr:b + dr, c0 + dc:c1 + dc]).astype(np.float32) * g[:, None, None]
        mm = np.asarray(M[:, a:b, c0:c1]).astype(np.float32)
        sv = ss.sum(0) > 6; mv = mm.sum(0) > 6
        dd = dist[a // K:(b - 1) // K + 1, c0 // K:(c1 - 1) // K + 1]
        dd = np.repeat(np.repeat(dd, K, 0), K, 1)[(a % K):(a % K) + (b - a), (c0 % K):(c0 % K) + (c1 - c0)] * K
        wS = np.where(mv, np.clip(1 - dd / RAMP, 0, 1), 1.0) * sv
        out = mm * (1 - wS) + ss * wS
        M[:, a:b, c0:c1] = np.clip(out, 0, 255).astype(np.uint8)
    V = np.zeros_like(V); 
    for a in range(0, h, 2048):
        b = min(h, a + 2048); V[a // K:(b - 1) // K + 1] |= (np.asarray(M[:, a:b:K, ::K]).astype(np.uint16).sum(0) > 6)[: (b - 1) // K - a // K + 1, :V.shape[1]]
M.flush()
from PIL import Image; Image.fromarray(np.moveaxis(np.asarray(M[:, ::12, ::12]), 0, -1)).save("prev.jpg"); print("ok")
