# Popuni prazne (crne) delove mozaika iz drugih mozaika na istoj 3857/50 m mreži. Upotreba: popuni.py cilj izvor1 [izvor2...]
import json, sys, numpy as np
A = json.load(open(f"{sys.argv[1]}/sat/mozaik.json")); m = np.load(f"{sys.argv[1]}/sat/mozaik.npy")
h, w = m.shape[1:]
for src in sys.argv[2:]:
    S = json.load(open(f"{src}/sat/mozaik.json")); s = np.load(f"{src}/sat/mozaik.npy", mmap_mode="r")
    dc = round((A["W"] - S["W"]) / 50); dr = round((S["N"] - A["N"]) / 50)
    c0, r0 = max(0, -dc), max(0, -dr); c1, r1 = min(w, s.shape[2] - dc), min(h, s.shape[1] - dr)
    if c1 <= c0 or r1 <= r0: continue
    for a in range(r0, r1, 1024):
        b = min(r1, a + 1024); reg = m[:, a:b, c0:c1]; hole = reg.astype(np.uint16).sum(0) < 6
        if hole.any():
            sub = np.asarray(s[:, a + dr:b + dr, c0 + dc:c1 + dc])
            for k in range(3): reg[k][hole] = sub[k][hole]
    print("popunjeno iz", src)
np.save(f"{sys.argv[1]}/sat/mozaik.npy", m)
