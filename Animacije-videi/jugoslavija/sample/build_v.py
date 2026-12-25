# Sample (1 min, 1920x1080): Zastava — let sa velike mape do hala, fotografije pored fabrike, zum u sliku -> istorijska vremenska linija -> nazad na mapu
import json, os, html, re, soundfile as sf
from pyproj import Transformer
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
GL = "glas_b"; WW, HH = 1080, 1920; TX = json.load(open("tekst.json"))
dur = lambda k: (lambda d: len(d[0]) / d[1])(sf.read(f"{GL}/{k}.wav"))
WD = {k: json.load(open(f"{GL}/{k}.json")) for k, _ in TX}
GEO = json.load(open("../video/assets/geo.json")); SAD = json.load(open("../video/assets/sadrzaj.json"))
M = json.load(open("../../balkan/sat/mozaik.json")); MID = json.load(open("mid.json"))
P3857 = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def mpx(x, y): return [(x - M["W"]) / 50.0, (M["N"] - y) / 50.0]
def georef(lon, lat, half, res):
    x, y = P3857.transform(lon, lat); o = mpx(x - half, y + half); return {"x": o[0], "y": o[1], "k": res / 50.0}
REG = georef(20.92, 44.02, 30000, 18.75); FAB = georef(20.903, 43.999, 6000, 2.5); FAB0 = georef(20.903, 43.999, 6000, 5.0)
fp = lambda ix, iy: [FAB0["x"] + ix * FAB0["k"], FAB0["y"] + iy * FAB0["k"]]
POLY = [fp(x * 2, y * 2) for x, y in [(440, 620), (470, 600), (590, 560), (640, 545), (670, 560), (670, 610), (600, 650), (560, 665), (490, 690), (445, 680)]]
PC = fp(1110, 1240)                                           # centar hala
KG = next(b for z in SAD["zemlje"] for b in z["brendovi"] if b["name"] == "Zastava")
xs = [p[0] for r in GEO["country"] for p in r]; ys = [p[1] for r in GEO["country"] for p in r]
FULL = [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) * 1.06]; FULL[1] -= (1190 - 960) * FULL[2] / 1080
# --- raspored glasa
V = {}; t = 0.35; GAP = {"k1": 0.15, "k2": 0.22, "k3": 0.85, "k4": 0.22, "k5": 0.22, "k6": 0.85, "k7": 0.6}
for k, _ in TX: V[k] = round(t, 3); t += dur(k) + GAP[k]
DUR = round(t + 1.2, 3)
def wt(k, pre, n=1):  # vreme n-te reči koja počinje sa pre
    c = 0
    for (a, b, _), tok in zip(WD[k]["words"], WD[k]["tokens"]):
        if tok.lower().startswith(pre.lower()):
            c += 1
            if c == n: return round(V[k] + a, 3)
    raise SystemExit(f"nema reči {pre} u {k}")
ke = lambda k: round(V[k] + WD[k]["words"][-1][1], 3)
# polaroidi oko fabrike (koordinate mape, širina u jedinicama mape)
POL = [("fica", "FIĆA · 1955.", -26, 29, -6, 21, wt("k3", "Fića")), ("stojadin", "STOJADIN · 1971.", 0, 36, 4, 21, wt("k3", "Stojadin")),
       ("jugo", "JUGO · 1980.", 26, 30, -3, 22, wt("k3", "Jugo"))]
JG = [PC[0] + 26, PC[1] + 30]
T_IN = ke("k3") + 0.08; T_OVL = T_IN + 0.75; T_OUT = ke("k6") + 0.12; T_BACK = T_OUT + 0.65
CAM = [[0, FULL[0], FULL[1], FULL[2] * 1.02], [wt("k1", "Spustimo") - 0.15, FULL[0], FULL[1] - 200, FULL[2] * 0.9],
       [V["k2"] - 0.25, KG["px"][0], KG["px"][1] + 60, 900], [V["k2"] + 1.2, PC[0], PC[1] + 7, 80],
       [POL[0][6] - 0.3, PC[0], PC[1] + 7, 78], [T_IN, PC[0], PC[1] + 7.5, 76], [T_OVL, JG[0], JG[1] - 1, 23.5],
       [T_OUT, JG[0], JG[1] - 1, 23.5], [T_BACK, PC[0], PC[1] + 8, 78], [T_BACK + 1.1, PC[0], PC[1] + 7, 86],
       [V["k7"] + 2.6, KG["px"][0], KG["px"][1] + 60, 900], [V["k7"] + 4.6, FULL[0], FULL[1], FULL[2] * 0.98], [DUR, FULL[0], FULL[1], FULL[2] * 0.96]]
EV = {"slide": wt("k2", "hale"), "label": wt("k2", "Zastave")}

xs0, ys0 = min(xs), min(ys); SC = 300 / max(max(xs) - xs0, max(ys) - ys0)
def ring_d(r): pts = r[::max(1, len(r) // 160)]; return "M" + " L".join(f"{(x - xs0) * SC:.1f} {(y - ys0) * SC:.1f}" for x, y in pts) + " Z"
MM = '<svg width="320" height="320" viewBox="-10 -10 320 320">' + "".join(f'<path d="{ring_d(r)}" fill="rgba(255,255,255,.08)" stroke="rgba(255,255,255,.55)" stroke-width="1.6"/>' for c in GEO["countries"].values() for r in c if len(r) > 40) + \
     "".join(f'<path d="{ring_d(r)}" fill="none" stroke="#fff" stroke-width="2.6"/>' for r in GEO["country"] if len(r) > 40) + \
     f'<circle cx="{(KG["px"][0] - xs0) * SC:.1f}" cy="{(KG["px"][1] - ys0) * SC:.1f}" r="9" fill="#ffd21f"/><circle class="pu" cx="{(KG["px"][0] - xs0) * SC:.1f}" cy="{(KG["px"][1] - ys0) * SC:.1f}" r="18" fill="none" stroke="#ffd21f" stroke-width="3"/></svg>'
MOD = [("1955.", "FIĆA", POL[0][6]), ("1971.", "STOJADIN", POL[1][6]), ("1980.", "JUGO", POL[2][6])]
# --- vremenska linija (scena u slici)
Y0, Y1 = 1950, 2012
ms = [(1955, "FIĆA", "", T_OVL - 0.2), (1971, "STOJADIN", "", T_OVL - 0.1), (1980, "PRVI JUGO", "y", T_OVL + 0.1), (1985, "AMERIKA", "y", wt("k4", "Ameriku")),
      (1992, "SANKCIJE", "r", wt("k5", "sankcije")), (1999, "BOMBARDOVANJE", "r", wt("k5", "bombe")), (2008, "POSLEDNJI JUGO", "y", wt("k6", "2008"))]
CNT = [("q1", "3.990 $", "cena novog Juga u Americi", wt("k4", "najjeftiniji"), 3990, " $"), ("q2", "≈140.000", "prodato u Americi", wt("k4", "sto"), 140000, ""),
       ("q3", "794.000", "napravljenih Jugića", wt("k6", "osamsto"), 794000, "")]
XL, XW = 70, 940; xp = lambda y: XL + (y - Y0) / (Y1 - Y0) * XW
tl_html = '<div id="axis"></div><div id="axf"></div>' + "".join(f'<div class="tk" style="left:{xp(y):.0f}px">{y}</div>' for y in range(1950, 2011, 10))
tl_html += "".join(f'<div class="ms {c} {"u" if i % 2 == 0 else "d"}" id="m{i}" style="left:{xp(y):.0f}px"><i></i><b>{y}.</b><span>{html.escape(n)}</span></div>' for i, (y, n, c, _) in enumerate(ms))
cnt_html = "".join(f'<div class="cn" id="{cid}"><b id="{cid}n">0</b><span>{html.escape(lab)}</span></div>' for cid, _, lab, _, _, _ in CNT)
# --- titlovi
caps = []; cap_js = []; ci = 0
for k, _ in TX:
    toks = WD[k]["tokens"]; ws = WD[k]["words"]; g = []
    def fl(g):
        global ci
        if not g: return
        a = V[k] + ws[g[0]][0]; e = V[k] + ws[g[-1]][1]
        caps.append(f'<div class="cap" id="c{ci}">' + "".join(f'<span id="w{ci}_{j}">{html.escape(toks[q])}</span> ' for j, q in enumerate(g)) + "</div>")
        cap_js.append(f'cap({ci},{a - 0.05:.3f},{e + 0.3:.3f},[{",".join(f"{V[k] + ws[q][0]:.3f}" for q in g)}]);'); ci += 1
    for q in range(len(toks)):
        g.append(q)
        if len(g) >= 6 or toks[q].endswith((".", "!", "?")) or (toks[q].endswith(",") and len(g) >= 3): fl(g); g = []
    fl(g)
CT = [list(map(float, re.match(r"cap\(\d+,([\d.]+),([\d.]+)", c).groups())) for c in cap_js]
cap_js = [re.sub(r"^cap\((\d+),([\d.]+),([\d.]+)", lambda m: f"cap({m.group(1)},{m.group(2)},{min(float(m.group(3)), CT[j + 1][0] - 0.02) if j + 1 < len(CT) else float(m.group(3)):.3f}", c) for j, c in enumerate(cap_js)]
data = {"CAM": CAM, "GEO": {"country": GEO["country"], "countries": GEO["countries"], "OV": GEO["OV"]}, "MID": MID, "REG": REG, "FAB": FAB, "POLY": POLY, "PC": PC,
        "POL": [{"src": a, "lab": b, "x": PC[0] + c, "y": PC[1] + d, "r": e, "w": f, "t": g} for a, b, c, d, e, f, g in POL], "EV": EV, "KG": KG["px"], "DUR": DUR,
        "T_IN": T_IN, "W": WW, "H": HH, "T_OVL": T_OVL, "T_OUT": T_OUT, "T_BACK": T_BACK, "T_END": V["k7"] + 4.0, "T_L1": wt("k1", "Spustimo") + 0.1}
ms_js = "".join(f'mk("#m{i}",{t:.3f});' for i, (_, _, _, t) in enumerate(ms))
prog = "".join(f'tl.to("#axf",{{scaleX:{(xp(y) - XL) / XW:.4f},duration:0.6,ease:"power2.out"}},{t:.3f});' for y, _, _, t in ms)
cnt_js = "".join(f'cn("#{cid}",{t:.3f},{v},{json.dumps(suf)});' for cid, _, _, t, v, suf in CNT)
BOMB = wt("k5", "bombe")
page = f'''<!doctype html>
<html lang="sr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<link rel="stylesheet" href="assets/fonts/fonts.css" /><script src="assets/gsap.min.js"></script>
<script>window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["mapa"] = new Promise(function (res, rej) {{ window.__mapResolve = res; window.__mapReject = rej; }});</script>
<style>
html,body{{margin:0;background:#0b1a2a}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;background:#0b1a2a;font-family:"Open Sans",sans-serif}}
#mapa{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
#pol,#tags{{position:absolute;inset:0}} #tags{{z-index:9}} #pol{{z-index:10}} #vin{{z-index:11}} #ovl{{z-index:50}} #zn{{z-index:55}} #kraj{{z-index:56}} #caps{{z-index:60}} #blic{{z-index:70}}
.pl{{position:absolute;left:0;top:0;width:0;height:0;opacity:0}}
.pf{{position:absolute;left:0;top:0;width:300px;transform:translate(-50%,-50%);background:#f4efe4;padding:14px 14px 0;border-radius:4px;box-shadow:0 18px 40px rgba(0,0,0,.55),0 0 0 1px rgba(0,0,0,.15)}}
.pf .im{{width:272px;height:200px;background:radial-gradient(circle at 50% 40%,#5d7a99,#24364b);display:flex;align-items:center;justify-content:center;overflow:hidden}}
.pf img{{width:250px;height:auto;filter:drop-shadow(0 8px 10px rgba(0,0,0,.45))}}
.pf .lb{{font:800 22px Montserrat;color:#222;text-align:center;padding:12px 0 14px;letter-spacing:1px}}
.pf:before{{content:"";position:absolute;left:50%;top:-12px;width:26px;height:26px;margin-left:-13px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ff6b6b,#b3121b);box-shadow:0 3px 6px rgba(0,0,0,.5)}}
#tag{{position:absolute;left:0;top:0;opacity:0}}
#tag div{{position:absolute;transform:translate(-50%,-100%);white-space:nowrap;background:rgba(14,16,20,.88);color:#fff;font:800 34px Montserrat;padding:12px 26px 14px;border-radius:12px;border-left:8px solid #e30613;box-shadow:0 10px 30px rgba(0,0,0,.5)}}
#tag div small{{display:block;font:600 20px "Open Sans";color:#ffd21f;letter-spacing:2px;margin-top:2px}}
#logoK{{position:absolute;left:0;top:0;opacity:0}}
#logoK div{{position:absolute;transform:translate(-50%,-50%);white-space:nowrap;filter:drop-shadow(0 5px 8px rgba(0,0,0,.6))}}
#ovl{{position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse at 30% 35%,#1d3550 0%,#0c1622 70%);overflow:hidden}}
#ovl:after{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 4px);pointer-events:none}}
#ovt{{position:absolute;left:160px;top:84px;font:900 74px Montserrat;color:#fff;letter-spacing:3px}}
#ovt b{{color:#ffd21f}}
#ovs{{position:absolute;left:164px;top:178px;font:600 26px "Open Sans";color:#9fb3c8;letter-spacing:6px}}
#ovj{{position:absolute;left:150px;top:250px;width:760px;filter:drop-shadow(0 30px 30px rgba(0,0,0,.55))}}
#ovj img{{width:100%}}
#cns{{position:absolute;left:1010px;top:250px;width:760px}}
.cn{{opacity:0;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.14);border-radius:18px;padding:10px 28px 12px;margin-bottom:16px}}
.cn b{{display:block;font:900 62px Montserrat;color:#ffd21f;line-height:1.05;font-variant-numeric:tabular-nums}}
.cn span{{font:600 28px "Open Sans";color:#dfe7ef}}
#tlw{{position:absolute;left:0;top:760px;width:1920px;height:220px}}
#axis{{position:absolute;left:160px;top:60px;width:1600px;height:8px;border-radius:4px;background:rgba(255,255,255,.18)}}
#axf{{position:absolute;left:160px;top:60px;width:1600px;height:8px;border-radius:4px;background:linear-gradient(90deg,#ffd21f,#ff7a1f);transform-origin:0 50%;transform:scaleX(0)}}
.tk{{position:absolute;top:84px;transform:translateX(-50%);font:600 20px "Open Sans";color:#7f93a8}}
.ms{{position:absolute;top:0;width:0;opacity:0}}
.ms i{{position:absolute;left:-13px;top:51px;width:26px;height:26px;border-radius:50%;background:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.18)}}
.ms b{{position:absolute;left:0;top:-14px;transform:translateX(-50%);font:900 30px Montserrat;color:#fff;white-space:nowrap}}
.ms span{{position:absolute;left:0;top:118px;transform:translateX(-50%);font:800 22px Montserrat;color:#fff;white-space:nowrap;background:rgba(0,0,0,.35);padding:4px 12px;border-radius:8px}}
.ms.y i{{background:#ffd21f;box-shadow:0 0 0 6px rgba(255,210,31,.25)}} .ms.y b{{color:#ffd21f}}
.ms.r i{{background:#ff3b3b;box-shadow:0 0 0 6px rgba(255,59,59,.3)}} .ms.r b{{color:#ff5a5a}}
#crv{{position:absolute;inset:0;background:#ff1f1f;opacity:0;mix-blend-mode:multiply}}
#blic{{position:absolute;inset:0;background:#fff;opacity:0}}
#vin{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%);pointer-events:none}}
#caps{{position:absolute;left:0;bottom:46px;width:1920px;text-align:center}}
.cap{{position:absolute;left:0;bottom:0;width:1920px;text-align:center;font:800 44px "Open Sans";color:#fff;opacity:0;text-shadow:0 4px 14px rgba(0,0,0,.85),0 0 3px rgba(0,0,0,.8)}}
.cap span.on{{color:#ffd21f}}
#zn{{position:absolute;left:40px;top:34px;display:flex;align-items:center;gap:16px;background:rgba(12,14,18,.78);padding:10px 22px 10px 12px;border-radius:12px;font:800 34px Montserrat;color:#fff;letter-spacing:2px;opacity:0}}
#zn img{{height:44px;border-radius:5px}}
#lp1{{position:absolute;left:70px;top:300px;opacity:0;z-index:20}}
#lp1 .a{{font:900 120px Montserrat;color:#fff;letter-spacing:2px;line-height:1;text-shadow:0 8px 30px rgba(0,0,0,.7)}}
#lp1 .b{{font:800 46px Montserrat;color:#ffd21f;letter-spacing:8px;margin-top:10px;text-shadow:0 4px 18px rgba(0,0,0,.7)}}
#lp1 .c{{display:flex;align-items:center;gap:16px;margin-top:26px;font:700 30px "Open Sans";color:#dfe7ef}} #lp1 .c img{{height:46px;border-radius:5px;box-shadow:0 4px 10px rgba(0,0,0,.5)}}
#lp1 .d{{margin-top:34px;display:flex;gap:18px}} #lp1 .d div{{background:rgba(12,14,18,.78);border-left:6px solid #ffd21f;border-radius:10px;padding:10px 20px 12px;color:#fff;font:800 40px Montserrat}} #lp1 .d small{{display:block;font:600 19px "Open Sans";color:#9fb3c8;letter-spacing:2px}}
#lp2{{position:absolute;left:54px;top:120px;width:380px;opacity:0;z-index:20;background:rgba(10,14,20,.82);border-radius:20px;padding:24px 26px 26px;box-shadow:0 16px 40px rgba(0,0,0,.5)}}
#lp2 h3{{margin:0 0 4px;font:900 44px Montserrat;color:#fff;letter-spacing:2px}} #lp2 h4{{margin:0 0 14px;font:700 20px "Open Sans";color:#ffd21f;letter-spacing:3px}}
#lp2 svg{{display:block;width:320px;height:320px;margin:0 auto 10px}} #lp2 .pu{{transform-origin:center;transform-box:fill-box}}
.md{{display:flex;align-items:center;gap:14px;font:800 30px Montserrat;color:rgba(255,255,255,.3);padding:8px 0;border-top:1px solid rgba(255,255,255,.1)}} .md b{{font:800 24px "Open Sans";width:84px}}
.md.on{{color:#fff}} .md.on b{{color:#ffd21f}}
#atr{{position:absolute;right:22px;bottom:12px;font:600 15px "Open Sans";color:rgba(255,255,255,.6);z-index:65;text-shadow:0 1px 3px #000}}
#kraj{{position:absolute;left:0;top:96px;width:1920px;text-align:center;font:900 92px Montserrat;color:#fff;opacity:0;text-shadow:0 6px 22px rgba(0,0,0,.8)}}
#kraj b{{color:#ffd21f}}
#kraj div{{font:700 30px "Open Sans";letter-spacing:10px;color:#dfe7ef;margin-top:6px}}

/* ---- vertikalno 1080x1920 ---- */
#root{{width:1080px;height:1920px}} #mapa{{width:1080px;height:1920px}}
#ovt{{left:0;width:1080px;text-align:center;top:130px;font-size:84px}} #ovs{{left:0;width:1080px;text-align:center;top:236px;font-size:28px}}
#ovj{{left:150px;top:290px;width:780px}} #cns{{left:110px;top:770px;width:860px}} .cn{{padding:6px 26px 8px;margin-bottom:12px}} .cn b{{font-size:56px}} .cn span{{font-size:27px}}
#tlw{{top:1180px;width:1080px;height:260px}} #axis,#axf{{left:70px;width:940px;top:100px}} .tk{{display:none}}
.ms i{{top:91px}} .ms.u span{{top:0}} .ms.u b{{top:36px}} .ms.d b{{top:124px}} .ms.d span{{top:166px}} .ms span{{font-size:21px}} .ms b{{font-size:30px}}
#caps{{bottom:250px;width:1080px}} .cap{{width:1080px;padding:0 50px;box-sizing:border-box;font-size:56px;line-height:1.2}}
#zn{{left:40px;top:56px}}
#lp1{{left:60px;top:250px}} #lp1 .a{{font-size:118px}}
#lp2{{left:40px;top:150px;width:1000px;box-sizing:border-box;display:grid;grid-template-columns:300px 1fr;column-gap:30px;padding:22px 30px}}
#lp2 h3,#lp2 h4{{grid-column:1 / span 2}} #lp2 svg{{grid-row:3 / span 3;width:280px;height:280px;margin:0}} .md{{grid-column:2;font-size:44px}} .md b{{font-size:30px;width:110px}}
#kraj{{top:300px;width:1080px;font-size:110px;line-height:1.02}} #kraj div{{font-size:32px;margin-top:16px}}
#atr{{font-size:14px}}
#tgr{{position:absolute;left:0;top:0;width:1080px;height:760px;background:linear-gradient(180deg,#081019 0%,#081019 32%,rgba(8,16,25,.75) 60%,rgba(8,16,25,0) 100%);z-index:8;opacity:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="60">
  <canvas id="mapa" class="clip" width="1080" height="1920" data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
  <div id="tgr" class="clip" data-start="0" data-duration="{DUR}" data-track-index="14"></div>
  <div id="tags" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-allow-overlap>
    <div id="logoK"><div>{KG["logo"]}</div></div><div id="tag"><div>ZASTAVA<small>FABRIKA AUTOMOBILA · KRAGUJEVAC</small></div></div></div>
  <div id="pol" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overlap>
    {"".join(f'<div class="pl" id="P{i}"><div class="pf"><div class="im"><img src="assets/{a}.png" /></div><div class="lb">{html.escape(b)}</div></div></div>' for i, (a, b, *_ ) in enumerate(POL))}</div>
  <div id="vin" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3"></div>
  <div id="ovl" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">
    <div id="ovt">JUGO <b>1980 – 2008</b></div><div id="ovs">ZASTAVA · KRAGUJEVAC</div>
    <div id="ovj"><img src="assets/jugo.png" /></div><div id="cns">{cnt_html}</div><div id="tlw">{tl_html}</div><div id="crv"></div></div>
  <div id="zn" class="clip" data-start="0" data-duration="{DUR}" data-track-index="5"><img src="assets/srb.png" />SRBIJA · KRAGUJEVAC</div>
  <div id="lp1" class="clip" data-start="0" data-duration="{DUR}" data-track-index="11"><div class="a">KRAGUJEVAC</div><div class="b">GRAD AUTOMOBILA</div><div class="c"><img src="assets/srb.png" />Srbija · Jugoslavija</div><div class="d"><div>1853.<small>TOPOLIVNICA</small></div><div>1955.<small>PRVI FIĆA</small></div><div>1980.<small>PRVI JUGO</small></div></div></div>
  <div id="lp2" class="clip" data-start="0" data-duration="{DUR}" data-track-index="12"><h3>ZASTAVA</h3><h4>KRAGUJEVAC · SRBIJA</h4>{MM}{"".join(f'<div class="md" id="md{i}"><b>{y}</b>{n}</div>' for i, (y, n, _) in enumerate(MOD))}</div>
  <div id="kraj" class="clip" data-start="0" data-duration="{DUR}" data-track-index="6">FABRIKE<br><b>JUGOSLAVIJE</b><div>ZASTAVA · 1953 – 2008</div></div>
  <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="7">{"".join(caps)}</div>
  <div id="atr" class="clip" data-start="0" data-duration="{DUR}" data-track-index="13">Satelitski snimci: Copernicus Sentinel-2, Esri, Maxar, Earthstar Geographics</div>
  <div id="blic" class="clip" data-start="0" data-duration="{DUR}" data-track-index="8"></div>
  <audio id="zvuk" src="assets/final.mp3" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="10"></audio>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="assets/scena.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.to({{v:0}},{{v:1,duration:{DUR},ease:"none",onUpdate:function(){{window.__draw&&window.__draw(tl.time());}}}},0);
function cap(i,a,e,ws){{ tl.fromTo("#c"+i,{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.16,immediateRender:false}},a); tl.to("#c"+i,{{opacity:0,duration:0.14}},e);
  ws.forEach((w,j)=>{{ tl.call(()=>{{}},null,w); tl.set("#w"+i+"_"+j,{{className:"on"}},w); tl.set("#w"+i+"_"+j,{{className:""}},e); }}); }}
function mk(s,t){{ tl.fromTo(s,{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.35,ease:"back.out(2.4)",immediateRender:false}},t); tl.fromTo(s+" i",{{scale:2.2}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},t); }}
function cn(s,t,v,suf){{ tl.fromTo(s,{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.35,ease:"back.out(2)",immediateRender:false}},t);
  const o={{v:0}},el=document.querySelector(s+"n"); tl.fromTo(o,{{v:0}},{{v:v,duration:1.2,ease:"power2.out",immediateRender:false,onUpdate:()=>{{el.textContent=(s=="#q2"?"≈":"")+Math.round(o.v).toLocaleString("de-DE")+suf;}}}},t+0.05); }}
{"".join(cap_js)}
{ms_js}{prog}{cnt_js}
tl.fromTo("#zn",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.4,immediateRender:false}},{V["k2"] - 0.2:.3f}); tl.to("#zn",{{opacity:0,duration:0.3}},{T_IN:.3f});
tl.fromTo("#zn",{{opacity:0}},{{opacity:1,duration:0.4,immediateRender:false}},{T_BACK:.3f}); tl.to("#zn",{{opacity:0,duration:0.3}},{V["k7"] + 2.8:.3f});
tl.fromTo("#ovl",{{opacity:0,scale:0.35}},{{opacity:1,scale:1,duration:0.55,ease:"power3.inOut",immediateRender:false}},{T_OVL - 0.45:.3f});
tl.fromTo("#ovj",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.7,ease:"power3.out",immediateRender:false}},{T_OVL - 0.2:.3f});
tl.to("#ovj",{{x:30,duration:{T_OUT - T_OVL:.2f},ease:"none"}},{T_OVL + 0.5:.3f});
tl.to("#ovj img",{{filter:"grayscale(.85) brightness(.8)",duration:0.6}},{BOMB:.3f});
tl.fromTo("#crv",{{opacity:0.75}},{{opacity:0,duration:1.4,ease:"power2.out",immediateRender:false}},{BOMB:.3f});
tl.fromTo("#ovl",{{x:-22,y:12}},{{x:0,y:0,duration:0.5,ease:"elastic.out(1,0.3)",immediateRender:false}},{BOMB:.3f});
tl.fromTo("#blic",{{opacity:0.55}},{{opacity:0,duration:0.35,immediateRender:false}},{BOMB:.3f});
tl.to("#ovl",{{opacity:0,scale:0.35,duration:0.55,ease:"power3.inOut"}},{T_OUT:.3f});
tl.fromTo("#kraj",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"back.out(2)",immediateRender:false}},{V["k7"] + 4.2:.3f});
tl.fromTo("#blic",{{opacity:0.4}},{{opacity:0,duration:0.3,immediateRender:false}},{EV["slide"]:.3f});
tl.fromTo("#lp1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.45,ease:"power3.out",immediateRender:false}},0.25);
tl.fromTo("#lp1 .d div",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3,stagger:0.18,ease:"back.out(2)",immediateRender:false}},0.9);
tl.to("#lp1",{{opacity:0,x:-60,duration:0.35,ease:"power2.in"}},{V["k2"] - 0.6:.3f});
tl.fromTo("#lp2",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.45,ease:"power3.out",immediateRender:false}},{EV["label"]:.3f}); tl.to("#lp2",{{opacity:0,x:-60,duration:0.3}},{T_IN:.3f});
tl.fromTo("#lp2",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.4,immediateRender:false}},{T_BACK + 0.2:.3f}); tl.to("#lp2",{{opacity:0,x:-60,duration:0.3}},{V["k7"] + 2.4:.3f});
tl.fromTo("#lp2 .pu",{{scale:0.6,opacity:1}},{{scale:1.8,opacity:0,duration:1.1,repeat:40,ease:"power1.out",immediateRender:false}},{EV["label"]:.3f});
{"".join(f'tl.set("#md{i}",{{className:"md on"}},{t:.3f});tl.fromTo("#md{i}",{{x:-14}},{{x:0,duration:0.3,ease:"back.out(3)",immediateRender:false}},{t:.3f});' for i, (_, _, t) in enumerate(MOD))}
tl.set("#tgr",{{opacity:1}},0); tl.to("#tgr",{{opacity:0,duration:0.6}},{V["k2"] - 0.7:.3f}); tl.to("#tgr",{{opacity:1,duration:0.8}},{V["k7"] + 3.4:.3f});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
open("video_v/index.html", "w").write(page)
json.dump({"V": V, "DUR": DUR, "T_IN": T_IN, "T_OVL": T_OVL, "T_OUT": T_OUT, "T_BACK": T_BACK, "BOMB": BOMB, "POL": [p[6] for p in POL], "MS": [m[3] for m in ms], "CNT": [c[3] for c in CNT],
           "DIVE": CAM[1][0], "END": V["k7"] + 4.2}, open("vreme_v.json", "w"), indent=1)
print("trajanje", DUR)
