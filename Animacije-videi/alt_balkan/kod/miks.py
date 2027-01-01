# Zvuk: muzika (muz1/muz2, utišana ispod glasa) + glas + efekti (whoosh na kameri, udar na karticama, tik za svaku godinu)
import json, numpy as np, soundfile as sf, subprocess, os
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d
V = json.load(open("vreme.json")); R = 44100; n = int(V["DUR"] * R)
def rd(p):
    if not p.endswith(".wav"): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(R), "-ac", "2", "/tmp/_m.wav"], check=True); p = "/tmp/_m.wav"
    d, r = sf.read(p, always_2d=True); d = np.repeat(d, 2, 1) if d.shape[1] == 1 else d
    return (resample_poly(d, R, r, axis=0) if r != R else d).astype(np.float32)
nm = lambda x: x / (np.abs(x).max() + 1e-6)
J = "."; M = [nm(rd(f"{J}/muz{i}.wav")) for i in (3, 4)]; xf = int(2.5 * R); body = M[0][:-int(0.5 * R)]; i = 1
while len(body) < n + R:
    seg = M[i % 2][int(1.0 * R):-int(0.5 * R)]; f = np.linspace(0, 1, xf)[:, None]; body = np.concatenate([body[:-xf], body[-xf:] * (1 - f) + seg[:xf] * f, seg[xf:]]); i += 1
mus = body[:n] * 0.34; vo = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32)
def put(b, s, t, g):
    a = int(t * R); e = min(n, a + len(s))
    if 0 <= a < n: b[a:e] += s[:e - a] * g
for s in V["segs"]:
    if os.path.exists(f"glas_b/{s['key']}.wav"): put(vo, nm(rd(f"glas_b/{s['key']}.wav")), s["vo"], 0.9)
env = uniform_filter1d(uniform_filter1d((np.abs(vo).max(1) > 0.01).astype(np.float32), int(0.25 * R)), int(0.6 * R))
S = "/root/Animacije-videi/shiratori/film6/assets/zvuk/"; L = lambda f: nm(rd(S + f))
wh, whc, imp, clk, rise = L("whoosh.mp3"), L("whoosh-cinematic.mp3"), L("impact-bass-1.mp3"), L("click-soft.mp3"), L("riser.mp3")
for c in V["CARDS"]:
    if c["big"]: put(fx, rise[-int(1.2 * R):], c["t"] - 1.2, 0.3); put(fx, imp, c["t"], 0.5)
    else: put(fx, whc, c["t"] - 0.25, 0.32); put(fx, imp, c["t"], 0.22)
# prelazi, iskakanje, duhovi, strelice, isticanja
pop, whs, crack = L("pop.mp3"), L("whoosh-short.mp3"), nm(rd(S + "crack.wav"))
for t, d, md in V["EVS"]:
    if d >= 1.0: put(fx, wh, t - 0.1, 0.16)
for p in V["POPS"]:
    n_ = len(p["k"]); sp = max(0.5, p["e"] - p["t"] - 0.35)
    for i in range(n_): put(fx, pop, p["t"] + i * sp / n_, 0.30)
for t, e in V["GH"]: put(fx, whc, t - 0.2, 0.3); put(fx, crack, e, 0.35); put(fx, imp, e, 0.35)
for (t,) in V["ARS"]: put(fx, whs, t, 0.22)
for (t,) in V["HLS"]: put(fx, rise[-int(0.6 * R):], t - 0.3, 0.12)
# slike: škljocaj aparata / velika slika: whoosh + udarac
clk = L("click-soft.mp3")
for t, big in V.get("FOT", []):
    if big: put(fx, whc, t - 0.35, 0.28); put(fx, imp, t, 0.25)
    else: put(fx, clk, t - 0.15, 0.35); put(fx, whs, t - 0.25, 0.15)
# ratne scene: izdaja (zatamnjenje+trešenje), bodež, udar bitke, lom strelice, mačevi, reke, oznake na vremenskoj liniji
punch = nm(rd(S + "punch.wav"))
for z in V.get("SHK", []): put(fx, whc, z["t"] - 0.3, 0.3); put(fx, imp, z["t"], 0.45)
for (t,) in V.get("KN", []): put(fx, whs, t + 0.7, 0.3); put(fx, punch, t + 1.2, 0.55); put(fx, imp, t + 1.25, 0.3)
for (t,) in V.get("BLS", []): put(fx, imp, t, 0.5); put(fx, crack, t + 0.05, 0.3)
for (t,) in V.get("BRK", []): put(fx, crack, t, 0.42)
for (t,) in V.get("SW", []): put(fx, punch, t + 0.2, 0.22)
for (t,) in V.get("RIV", []): put(fx, rise[-int(0.9 * R):], t - 0.2, 0.14)
for t, n_ in V.get("TKS", []):
    put(fx, pop, t, 0.26)
    if n_ > 1: put(fx, whs, t + 0.2, 0.14)
# tik po godini (samo kad brojač ide sporije od ~8 godina u sekundi)
# novi zvuk za godine: mehanički brojač (kratak drveni "tak" + metalni zvon), visina blago raste kako godine idu
def tak(f0):
    m = int(0.07 * R); tt = np.arange(m) / R; rng = np.random.default_rng(int(f0))
    s = (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 90) * 0.8 + np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt * 140) * 0.35
         + rng.normal(0, 1, m) * np.exp(-tt * 600) * 0.5)
    s = s / np.abs(s).max(); return np.stack([s, s], 1).astype(np.float32)
last = -1; Y0 = V["YEARS"][0][1] if V["YEARS"] else 1166
for t, y in V["YEARS"]:
    if t - last > 0.12: put(fx, tak(1500 + (y - 1480) * 1.2), t, 0.2); last = t
# v3: brzi pokreti kamere, paneli sa brojevima (brojanje), svetska mapa, putanje, natpisi
for t, d in V.get("WH", []): put(fx, whc, t - 0.08, 0.24)
for t, m in V.get("NP", []):
    put(fx, whs, t - 0.18, 0.2); put(fx, imp, t + 0.02, 0.18)
    for j in range(12): put(fx, tak(1700 + j * 60), t + 0.05 + j * 0.08, 0.13)
for a, b in V.get("WIN", []): put(fx, whc, a - 0.45, 0.42); put(fx, imp, a + 0.15, 0.3); put(fx, whc, b - 0.45, 0.36)
for t, k in V.get("WR", []): put(fx, whs, t, 0.22)
for (t,) in V.get("LB", []): put(fx, pop, t, 0.16)
for (t,) in V.get("WM", []): put(fx, pop, t, 0.24)
for (t,) in V.get("WA", []): put(fx, rise[-int(0.8 * R):], t - 0.5, 0.16)
duck = 1 - 0.55 * np.clip(env * 1.6, 0, 1); out = mus * duck[:, None] + vo + fx
fo = int(3 * R); out[-fo:] *= np.linspace(1, 0, fo)[:, None]; fi = int(0.6 * R); out[:fi] *= np.linspace(0, 1, fi)[:, None]
pk = np.abs(out).max(); out = out / pk * 0.89
sf.write("final.wav", out, R); print("ok", round(len(out) / R, 2), round(float(pk), 2))
