import json, numpy as np, soundfile as sf, subprocess
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d
V = json.load(open("vreme_v.json")); R = 44100; n = int(V["DUR"] * R)
def rd(p):
    if not p.endswith(".wav"): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(R), "-ac", "2", "/tmp/_m.wav"], check=True); p = "/tmp/_m.wav"
    d, r = sf.read(p, always_2d=True); d = np.repeat(d, 2, 1) if d.shape[1] == 1 else d
    return (resample_poly(d, R, r, axis=0) if r != R else d).astype(np.float32)
nm = lambda x: x / (np.abs(x).max() + 1e-6)
M = [nm(rd(f"../muz{i}.wav")) for i in (1, 2)]; xf = int(2.5 * R); body = M[0][:-int(0.5 * R)]; i = 1
while len(body) < n + R:
    seg = M[i % 2][int(1.0 * R):-int(0.5 * R)]; f = np.linspace(0, 1, xf)[:, None]; body = np.concatenate([body[:-xf], body[-xf:] * (1 - f) + seg[:xf] * f, seg[xf:]]); i += 1
mus = body[:n] * 0.32; vo = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32)
def put(b, s, t, g):
    a = int(t * R); e = min(n, a + len(s))
    if 0 <= a < n: b[a:e] += s[:e - a] * g
for k, t in V["V"].items(): put(vo, nm(rd(f"glas_b/{k}.wav")), t, 0.9)
env = uniform_filter1d(uniform_filter1d((np.abs(vo).max(1) > 0.01).astype(np.float32), int(0.25 * R)), int(0.6 * R))
S = "/root/Animacije-videi/shiratori/film6/assets/zvuk/"; L = lambda f: nm(rd(S + f))
wh, whc, pop, imp, clk, rise = L("whoosh.mp3"), L("whoosh-cinematic.mp3"), L("pop.mp3"), L("impact-bass-1.mp3"), L("click.mp3"), L("riser.mp3")
put(fx, whc, V["DIVE"] - 0.2, 0.5); put(fx, wh, V["V"]["k2"] - 0.4, 0.4)
for t in V["POL"]: put(fx, pop, t, 0.45); put(fx, clk, t - 0.02, 0.3)
r0 = rise[-int(1.0 * R):]; put(fx, r0 * np.linspace(0.2, 1, len(r0))[:, None], V["T_OVL"] - 1.0, 0.35); put(fx, whc, V["T_OVL"] - 0.6, 0.45); put(fx, imp, V["T_OVL"], 0.4)
for t in V["MS"][3:]: put(fx, clk, t, 0.35); put(fx, pop, t + 0.02, 0.25)
for t in V["CNT"]: put(fx, wh, t - 0.25, 0.22)
put(fx, imp, V["BOMB"], 0.9); put(fx, imp, V["BOMB"] + 0.12, 0.6)
put(fx, whc, V["T_OUT"] - 0.1, 0.45); put(fx, wh, V["T_BACK"] + 2.0, 0.3); put(fx, imp, V["END"], 0.5)
duck = 1 - 0.5 * np.clip(env * 1.6, 0, 1); out = mus * duck[:, None] + vo + fx
fo = int(2.5 * R); out[-fo:] *= np.linspace(1, 0, fo)[:, None]; fi = int(0.8 * R); out[:fi] *= np.linspace(0, 1, fi)[:, None]
pk = np.abs(out).max(); out = np.tanh(out / pk * 1.25) * 0.92 if pk > 0.95 else out
sf.write("final_v.wav", out, R); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "final_v.wav", "-b:a", "192k", "video_v/assets/final.mp3"], check=True); print("ok", pk)
