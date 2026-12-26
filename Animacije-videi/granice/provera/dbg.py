import json, math, re, sys
sys.argv = ["x"]; src = open("build.py").read().split("# ---------- vremenska linija")[0]
__file__ = "/root/Animacije-videi/granice/build.py"; exec(src)
Z = Z8; inv = lambda x, y: (round((x * Z["res"] + Z["W"]) * 180 / R0, 2), round(math.degrees(2 * math.atan(math.exp((Z["N"] - y * Z["res"]) * math.pi / R0)) - math.pi / 2), 2))
for t, nm, X, Y in LOS:
    c = camAt(t); print(t, nm, (X, Y), "kamera", inv(c[0], c[1]), round(c[2] / PXD, 1))
for a_ in ARS:
    if a_["t"] > 140 and a_["t"] < 160: print("A", round(a_["t"], 2), [inv(*p) for p in a_["p"]])
for c in CAMK:
    if 140 < c[0] < 160: print("K", round(c[0], 2), inv(c[1], c[2]), round(c[3] / PXD, 1))
