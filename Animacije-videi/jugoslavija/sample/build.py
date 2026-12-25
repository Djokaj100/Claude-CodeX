# Sample (1 min, 1920x1080): Zastava — let sa velike mape do hala, fotografije pored fabrike, zum u sliku -> istorijska vremenska linija -> nazad na mapu
import json, os, html, re, soundfile as sf
from pyproj import Transformer
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
GL = "glas"; TX = json.load(open("tekst.json"))
dur = lambda k: (lambda d: len(d[0]) / d[1])(sf.read(f"{GL}/{k}.wav"))
WD = {k: json.load(open(f"{GL}/{k}.json")) for k, _ in TX}
GEO = json.load(open("../video/assets/geo.json")); SAD = json.load(open("../video/assets/sadrzaj.json"))
M = json.load(open("../../balkan/sat/mozaik.json")); MID = json.load(open("mid.json"))
P3857 = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def mpx(x, y): return [(x - M["W"]) / 50.0, (M["N"] - y) / 50.0]
def georef(lon, lat, half, res):
    x, y = P3857.transform(lon, lat); o = mpx(x - half, y + half); return {"x": o[0], "y": o[1], "k": res / 50.0}
REG = georef(20.92, 44.02, 30000, 25.0); FAB = georef(20.903, 43.999, 6000, 5.0)
fp = lambda ix, iy: [FAB["x"] + ix * FAB["k"], FAB["y"] + iy * FAB["k"]]
POLY = [fp(x * 2, y * 2) for x, y in [(440, 620), (470, 600), (590, 560), (640, 545), (670, 560), (670, 610), (600, 650), (560, 665), (490, 690), (445, 680)]]
PC = fp(1110, 1240)                                           # centar hala
KG = next(b for z in SAD["zemlje"] for b in z["brendovi"] if b["name"] == "Zastava")
xs = [p[0] for r in GEO["country"] for p in r]; ys = [p[1] for r in GEO["country"] for p in r]
FULL = [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), (max(ys) - min(ys)) * 16 / 9) * 1.08]
# --- raspored glasa
V = {}; t = 0.6; GAP = {"k1": 0.45, "k2": 0.5, "k3": 1.35, "k4": 0.5, "k5": 0.5, "k6": 1.3, "k7": 1.0}
for k, _ in TX: V[k] = round(t, 3); t += dur(k) + GAP[k]
DUR = round(t + 1.6, 3)
def wt(k, pre, n=1):  # vreme n-te reči koja počinje sa pre
    c = 0
    for (a, b, _), tok in zip(WD[k]["words"], WD[k]["tokens"]):
        if tok.lower().startswith(pre.lower()):
            c += 1
            if c == n: return round(V[k] + a, 3)
    raise SystemExit(f"nema reči {pre} u {k}")
ke = lambda k: round(V[k] + WD[k]["words"][-1][1], 3)
# polaroidi oko fabrike (koordinate mape, širina u jedinicama mape)
POL = [("fica", "FIĆA · 1955.", 30, -17, -7, 21, wt("k3", "Fića")), ("stojadin", "STOJADIN · 1971.", 52, -1, 5, 21, wt("k3", "Stojadin")),
       ("jugo", "JUGO · 1980.", 33, 17, -3, 25, wt("k3", "Jugo"))]
JG = [PC[0] + 33, PC[1] + 17]
T_IN = ke("k3") + 0.15; T_OVL = T_IN + 1.05; T_OUT = ke("k6") + 0.2; T_BACK = T_OUT + 0.9
CAM = [[0, FULL[0], FULL[1], FULL[2] * 1.04], [wt("k1", "Spustimo") - 0.2, FULL[0], FULL[1] - 300, FULL[2] * 0.93],
       [V["k2"] - 0.25, KG["px"][0], KG["px"][1] + 60, 1500], [V["k2"] + 1.6, PC[0] + 12, PC[1] + 4, 150],
       [POL[0][6] - 0.3, PC[0] + 14, PC[1] + 2, 138], [T_IN, PC[0] + 20, PC[1] + 2, 132], [T_OVL, JG[0], JG[1] - 1, 26],
       [T_OUT, JG[0], JG[1] - 1, 26], [T_BACK, PC[0] + 16, PC[1], 140], [T_BACK + 1.4, PC[0] + 12, PC[1], 160],
       [V["k7"] + 3.2, KG["px"][0], KG["px"][1] + 60, 1500], [V["k7"] + 6.0, FULL[0], FULL[1], FULL[2] * 0.98], [DUR, FULL[0], FULL[1], FULL[2] * 0.96]]
EV = {"slide": wt("k2", "hale"), "label": wt("k2", "Zastave")}
# --- vremenska linija (scena u slici)
Y0, Y1 = 1950, 2012
ms = [(1955, "FIĆA", "", T_OVL - 0.2), (1971, "STOJADIN", "", T_OVL - 0.1), (1980, "PRVI JUGO", "y", T_OVL + 0.1), (1985, "AMERIKA", "y", wt("k4", "Ameriku")),
      (1992, "SANKCIJE", "r", wt("k5", "sankcije")), (1999, "BOMBARDOVANJE", "r", wt("k5", "bombe")), (2008, "POSLEDNJI JUGO", "y", wt("k6", "2008"))]
CNT = [("q1", "3.990 $", "cena novog Juga u Americi", wt("k4", "najjeftiniji"), 3990, " $"), ("q2", "≈140.000", "prodato u Americi", wt("k4", "sto"), 140000, ""),
       ("q3", "794.000", "napravljenih Jugića", wt("k6", "osamsto"), 794000, "")]
xp = lambda y: 160 + (y - Y0) / (Y1 - Y0) * 1600
tl_html = '<div id="axis"></div><div id="axf"></div>' + "".join(f'<div class="tk" style="left:{xp(y):.0f}px">{y}</div>' for y in range(1950, 2011, 10))
tl_html += "".join(f'<div class="ms {c}" id="m{i}" style="left:{xp(y):.0f}px"><i></i><b>{y}.</b><span>{html.escape(n)}</span></div>' for i, (y, n, c, _) in enumerate(ms))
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
        "T_IN": T_IN, "T_OVL": T_OVL, "T_OUT": T_OUT, "T_BACK": T_BACK, "T_END": V["k7"] + 4.0}
ms_js = "".join(f'mk("#m{i}",{t:.3f});' for i, (_, _, _, t) in enumerate(ms))
prog = "".join(f'tl.to("#axf",{{scaleX:{(xp(y) - 160) / 1600:.4f},duration:0.6,ease:"power2.out"}},{t:.3f});' for y, _, _, t in ms)
cnt_js = "".join(f'cn("#{cid}",{t:.3f},{v},{json.dumps(suf)});' for cid, _, _, t, v, suf in CNT)
BOMB = wt("k5", "bombe")
page = f'''<!doctype html>
<html lang="sr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1920, height=1080" />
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
#kraj{{position:absolute;left:0;top:96px;width:1920px;text-align:center;font:900 92px Montserrat;color:#fff;opacity:0;text-shadow:0 6px 22px rgba(0,0,0,.8)}}
#kraj b{{color:#ffd21f}}
#kraj div{{font:700 30px "Open Sans";letter-spacing:10px;color:#dfe7ef;margin-top:6px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080" data-fps="30">
  <canvas id="mapa" class="clip" width="1920" height="1080" data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
  <div id="tags" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-allow-overlap>
    <div id="logoK"><div>{KG["logo"]}</div></div><div id="tag"><div>ZASTAVA<small>FABRIKA AUTOMOBILA · KRAGUJEVAC</small></div></div></div>
  <div id="pol" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overlap>
    {"".join(f'<div class="pl" id="P{i}"><div class="pf"><div class="im"><img src="assets/{a}.png" /></div><div class="lb">{html.escape(b)}</div></div></div>' for i, (a, b, *_ ) in enumerate(POL))}</div>
  <div id="vin" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3"></div>
  <div id="ovl" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">
    <div id="ovt">JUGO <b>1980 – 2008</b></div><div id="ovs">ZASTAVA · KRAGUJEVAC</div>
    <div id="ovj"><img src="assets/jugo.png" /></div><div id="cns">{cnt_html}</div><div id="tlw">{tl_html}</div><div id="crv"></div></div>
  <div id="zn" class="clip" data-start="0" data-duration="{DUR}" data-track-index="5"><img src="assets/srb.png" />SRBIJA · KRAGUJEVAC</div>
  <div id="kraj" class="clip" data-start="0" data-duration="{DUR}" data-track-index="6">FABRIKE <b>JUGOSLAVIJE</b><div>ZASTAVA · 1953 – 2008</div></div>
  <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="7">{"".join(caps)}</div>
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
tl.fromTo("#ovl",{{opacity:0,scale:0.35}},{{opacity:1,scale:1,duration:0.75,ease:"power3.inOut",immediateRender:false}},{T_OVL - 0.55:.3f});
tl.fromTo("#ovj",{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.7,ease:"power3.out",immediateRender:false}},{T_OVL - 0.2:.3f});
tl.to("#ovj",{{x:30,duration:{T_OUT - T_OVL:.2f},ease:"none"}},{T_OVL + 0.5:.3f});
tl.to("#ovj img",{{filter:"grayscale(.85) brightness(.8)",duration:0.6}},{BOMB:.3f});
tl.fromTo("#crv",{{opacity:0.75}},{{opacity:0,duration:1.4,ease:"power2.out",immediateRender:false}},{BOMB:.3f});
tl.fromTo("#ovl",{{x:-22,y:12}},{{x:0,y:0,duration:0.5,ease:"elastic.out(1,0.3)",immediateRender:false}},{BOMB:.3f});
tl.fromTo("#blic",{{opacity:0.55}},{{opacity:0,duration:0.35,immediateRender:false}},{BOMB:.3f});
tl.to("#ovl",{{opacity:0,scale:0.35,duration:0.75,ease:"power3.inOut"}},{T_OUT:.3f});
tl.fromTo("#kraj",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.6,ease:"back.out(2)",immediateRender:false}},{V["k7"] + 5.6:.3f});
tl.fromTo("#blic",{{opacity:0.4}},{{opacity:0,duration:0.3,immediateRender:false}},{EV["slide"]:.3f});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
open("video/index.html", "w").write(page)
json.dump({"V": V, "DUR": DUR, "T_IN": T_IN, "T_OVL": T_OVL, "T_OUT": T_OUT, "T_BACK": T_BACK, "BOMB": BOMB, "POL": [p[6] for p in POL], "MS": [m[3] for m in ms], "CNT": [c[3] for c in CNT],
           "DIVE": CAM[1][0], "END": V["k7"] + 5.6}, open("vreme.json", "w"), indent=1)
print("trajanje", DUR)
