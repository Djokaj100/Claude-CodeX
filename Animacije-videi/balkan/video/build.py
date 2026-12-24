# "Brendovi Balkana" (1920x1080, dugi video): pravi index.html i vreme.json iz sadrzaj.json + glas/*.json
import json, os, html, re, soundfile as sf, produkti
LSC = {"Elan": 1.25, "Krka": 1.15, "Mira": 1.4, "Violeta": 1.4, "Vitaminka": 1.4, "Maraska": 1.4, "Kraš": 1.35, "Zastava": 1.35, "Jelen Pivo": 1.3, "Bambi": 1.3, "Knjaz Miloš": 1.3, "Sarajevsko pivo": 1.25, "Nikšićko Pivo": 1.25, "Plantaže": 1.25, "Njeguški pršut": 1.25}
from PIL import Image as _Im
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
D = json.load(open("assets/sadrzaj.json")); G = json.load(open("assets/geo.json"))
GL = os.path.join(H, "..", "glas4")
def dur(k): d, r = sf.read(f"{GL}/{k}.wav"); return len(d) / r
def words(k): return json.load(open(f"{GL}/{k}.json"))

VBASE = 2800
segs = []  # {kind, key, start, dur, vo_start, ...}
t = 0.0
def add(kind, key, pre, post, **kw):
    global t
    pre /= 1.05; post /= 1.05; n = dur(key); s = {"kind": kind, "key": key, "start": round(t, 3), "vo": round(t + pre, 3), "vo_dur": round(n, 3), "dur": round(pre + n + post, 3)}; s.update(kw)
    segs.append(s); t += s["dur"]; return s
add("hook", "hook", 0.35, 0.4)
add("intro", "intro", 0.9, 0.7)
NB = sum(len(z["brendovi"]) for z in D["zemlje"]); idx = 0
for z in D["zemlje"]:
    add("zemlja", f"z_{z['id']}", 1.6, 0.5, z=z["id"])
    for i, b in enumerate(z["brendovi"]):
        idx += 1; add("brend", f"b_{z['id']}_{i}", 1.25, 0.75, z=z["id"], i=i, n=idx)
add("outro", "outro", 1.8, 3.2)
DUR = round(t, 3)
HK = []
_hs = segs[0]; _hw = words("hook")
_bl = [(z["id"], b["name"]) for z in D["zemlje"] for b in z["brendovi"]]
_q = 0
for w0, zid, nm in D["hook_shots"]:
    while _q < len(_hw["tokens"]) and not _hw["tokens"][_q].startswith(w0.rstrip(".")): _q += 1
    if _q >= len(_hw["tokens"]): break
    HK.append({"t": round(_hs["vo"] + _hw["words"][_q][0] - 0.12, 3), "bi": _bl.index((zid, nm))}); _q += 1
for i, h in enumerate(HK): h["end"] = round(min(HK[i + 1]["t"] if i + 1 < len(HK) else 1e9, h["t"] + 2.0), 3)
_ov = next(i for i, x in enumerate(_hw["tokens"]) if x == "Ovo")
T_NASLOV = round(_hs["vo"] + _hw["words"][_ov][0] - 0.1, 3)

# brendovi u ravnoj listi, sa vremenom pojave
B = []
for s in segs:
    if s["kind"] == "brend":
        z = next(x for x in D["zemlje"] if x["id"] == s["z"]); b = z["brendovi"][s["i"]]
        B.append({"name": b["name"], "px": b["px"], "district": b["district"], "t": round(s["start"] + 1.05, 3), "off": b.get("off", [0, 0]),
                  "view": b.get("view", 1600 if b.get("off") else VBASE), "sz": b.get("sz", 0.8 if b.get("off") else 1.0) * LSC.get(b["name"], 1.15), "z": s["z"], "seg": s["start"], "end": s["start"] + s["dur"]})

SH = "filter:drop-shadow(0 5px 8px rgba(0,0,0,.6)) drop-shadow(0 0 2px rgba(0,0,0,.45));"
LG = [b["logo"] for z in D["zemlje"] for b in z["brendovi"]]
logos = []; k = 0
for z in D["zemlje"]:
    for b in z["brendovi"]:
        logos.append(f'<div class="logo" id="L{k}"><div class="li" style="{SH}">{b["logo"]}</div></div>'); k += 1

hook_html = "".join(f'<div class="hl" id="H{i}"><div class="li" style="{SH}">{LG[h["bi"]]}</div></div>' for i, h in enumerate(HK))
hook_js = "".join(f'hook("#H{i}",{h["t"]:.3f},{h["end"]:.3f});' for i, h in enumerate(HK))
# titlovi: grupe od najviše 7 reči / prekid na tački
cap_html = []; cap_js = []; ci = 0; CAPT = []
for s in segs:
    w = words(s["key"]); toks = w["tokens"]; ws = w["words"]
    if len(toks) != len(ws): continue
    grp = [];
    def flush(g):
        global ci
        if not g: return
        a = s["vo"] + ws[g[0]][0]; e = s["vo"] + ws[g[-1]][1]
        spans = "".join(f'<span id="w{ci}_{j}">{html.escape(toks[q])}</span> ' for j, q in enumerate(g))
        cap_html.append(f'<div class="cap" id="c{ci}">{spans}</div>')
        CAPT.append([ci, a - 0.05, e + 0.35])
        for j, q in enumerate(g): cap_js.append(f'cw("#w{ci}_{j}",{s["vo"] + ws[q][0]:.3f});')
        ci += 1
    for q in range(len(toks)):
        grp.append(q)
        if len(grp) >= 7 or re.search(r"[.!?,]$", toks[q]) and len(grp) >= 3 or toks[q].endswith((".", "!", "?")):
            flush(grp); grp = []
    flush(grp)

for j, (c_, a_, e_) in enumerate(CAPT):
    if j + 1 < len(CAPT): e_ = min(e_, CAPT[j + 1][1] - 0.02)
    cap_js.append(f'cg("#c{c_}",{a_:.3f},{max(a_ + 0.3, e_):.3f});')
# proizvodi: iskaču kad se izgovore
FLAG = {"SVN": "svn", "HRV": "hrv", "BIH": "bih", "SRB": "srb", "MNE": "mne", "MKD": "mkd"}
prod_html = []; prod_js = []; POPS = []
for s in segs:
    if s["kind"] != "brend": continue
    w = words(s["key"]); toks = w["tokens"]; ws = w["words"]; it = produkti.P.get((s["z"], s["i"]), []); q = 0; parts = []
    t_card = s["start"] + 1.0 / 1.05; t_end = s["start"] + s["dur"] - 0.25
    if (s["z"], s["i"]) == ("HRV", 1):
        def at(pre):
            for j, x in enumerate(toks):
                if x.startswith(pre): return s["vo"] + ws[j][0]
            return t_card
        a1, a2, a3 = at("stari"), at("električni"), at("Nevera")
        old = produkti.svg("car_e30", "#888", "", "r1")[0]; nev = produkti.svg("car_nevera", "#888", "", "r2")[0]
        prod_html.append(f'<div class="pt" id="p{s["n"]}" data-seg="{s["start"]:.3f}"><div class="rim"><div class="rl" id="rA">{old}</div><div class="rl" id="rB">{old}<div class="zap"></div></div><div class="rl" id="rC">{nev}<div class="brz"></div></div>'
                         f'<div class="rt"><span id="rtA">STARI BMW</span><span id="rtB">⚡ ELEKTRIČNI</span><span id="rtC">RIMAC NEVERA · 412 km/h</span></div></div></div>')
        prod_js.append(f'rim({a1:.3f},{a2:.3f},{a3:.3f},{t_end:.3f});'); POPS += [a1, a2, a3]; continue
    if not it: continue
    for k, (trg, kind, col, lab) in enumerate(it):
        tt = None
        for j in range(q, len(toks)):
            if toks[j].startswith(trg) or toks[j].rstrip(".,!?") == trg.rstrip(".,!?"): tt = s["vo"] + ws[j][0]; q = j + 1; break
        if tt is None: tt = t_card + 0.6 + 0.5 * k
        fo = produkti.FOTO.get((s["z"], s["i"], k))
        if not fo and produkti.SAMO_FOTO: continue
        if fo:
            iw, ih = _Im.open(f"assets/proizvodi/{fo}").size; ar = ih / iw; nit = sum(1 for kk in range(len(it)) if produkti.FOTO.get((s["z"], s["i"], kk)))
            A = {1: 165000, 2: 120000}.get(nit, 95000); hh = min(470 if nit == 1 else 400, (A * ar) ** 0.5); ww = hh / ar
            wmax = {1: 600, 2: 440}.get(nit, 360)
            if fo == "velis.png": wmax = 440
            if ww > wmax: ww = wmax; hh = ww * ar
            sv = f'<img class="fo" src="assets/proizvodi/{fo}" style="width:{ww:.0f}px;height:{hh:.0f}px" />'
        else: sv = produkti.svg(kind, col, lab, f'{s["n"]}_{k}')[0]
        ex = ' style="margin-bottom:60px;margin-right:90px"' if fo == "velis.png" else ""
        parts.append(f'<div class="pi" id="p{s["n"]}_{k}"{ex}>{sv}</div>'); prod_js.append(f'pin("#p{s["n"]}_{k}",{tt:.3f});'); POPS.append(tt)
    if not parts: continue
    prod_html.append(f'<div class="pt" id="p{s["n"]}" data-seg="{s["start"]:.3f}">{"".join(parts)}</div>'); prod_js.append(f'pout("#p{s["n"]}",{t_end:.3f});')
# kartice brendova (levo) i naslovi zemalja
cards = []; ttl = []; card_js = []; Z = {z["id"]: z for z in D["zemlje"]}
for s in segs:
    if s["kind"] == "brend":
        z = Z[s["z"]]; b = z["brendovi"][s["i"]]; cid = f'k{s["n"]}'
        meta = html.escape(b["city"]) + (f' · {b["god"]}.' if b.get("god") else "")
        st = b.get("stat"); sth = ""
        if st:
            sth = f'<div class="ks" id="{cid}s"><b id="{cid}n">{html.escape(st[0])}</b><span>{html.escape(st[1])}</span></div>'
            m = re.fullmatch(r"([\d.]+)(\+?)(.*)", st[0]); num = m and not re.fullmatch(r"\d{4}\.", st[0])
            card_js.append(f'stat("#{cid}s",{s["start"] + 1.45:.3f});')
            if num:
                v = int(m.group(1).replace(".", "")); card_js.append(f'cnt("#{cid}n",{v},{json.dumps(m.group(2) + m.group(3))},{s["start"] + 1.45:.3f});')
        cards.append(f'<div class="card" id="{cid}"><div class="kn">{s["n"]:02d}<span>/{NB}</span></div><div class="kt">{html.escape(b["name"])}</div><div class="km">{meta}</div>{sth}</div>')
        card_js.append(f'card("#{cid}",{s["start"] + 1.0:.3f},{s["start"] + s["dur"] - 0.15:.3f});')
        card_js.append(f'tl.set("#zn",{{textContent:{json.dumps(z["naziv"].upper())}}},{s["start"]:.3f});')
    if s["kind"] == "zemlja":
        z = Z[s["z"]]; nb = len(z["brendovi"])
        fl = f'<img src="assets/zastave/{FLAG[z["id"]]}.png" />'; nm = z["naziv"].upper()
        ttl.append(f'<div class="zt" id="t{z["id"]}"><div class="ztn" style="font-size:{150 if len(nm) <= 12 else 112}px">{html.escape(nm)}</div><div class="ztf">{fl}</div><div class="zts">{nb} {"BRENDA" if nb in (2, 3, 4) or (nb % 10 in (2, 3, 4) and nb // 10 != 1) else "BRENDOVA"}</div></div>')
        card_js.append(f'big("#t{z["id"]}",{s["start"] + 0.9:.3f},{s["start"] + s["dur"] + 0.2:.3f});')
        card_js.append(f'tl.set("#zn",{{textContent:{json.dumps(z["naziv"].upper())}}},{s["start"]:.3f});')
        card_js.append(f'tl.set("#zf",{{attr:{{src:"assets/zastave/{FLAG[z["id"]]}.png"}}}},{s["start"]:.3f});')
i0 = segs[0]; o = segs[-1]

data = {"CITY": json.load(open("assets/gradovi.json")), "HK": HK, "B": B, "G": G, "DUR": DUR, "VBASE": VBASE, "SEG": [{k2: s[k2] for k2 in ("kind", "start", "dur") if k2 in s} | {"z": s.get("z")} for s in segs]}
json.dump({"DUR": DUR, "segs": segs, "pops": POPS}, open("vreme.json", "w"), ensure_ascii=False, indent=1)

page = f'''<!doctype html>
<html lang="sr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<link rel="stylesheet" href="assets/fonts/fonts.css" />
<script src="assets/gsap.min.js"></script>
<script>
  window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
  window.__hf.buildReady["mapa"] = new Promise(function (res, rej) {{ window.__mapResolve = res; window.__mapReject = rej; }});
</script>
<style>
  html, body {{ margin: 0; background: #0b1a2a; }}
  #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #0b1a2a; font-family: "Open Sans", Inter, sans-serif; color: #fff; }}
  #mapa {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
  #logos, #ui {{ position: absolute; inset: 0; }}
  .logo {{ position: absolute; left: 0; top: 0; width: 0; height: 0; opacity: 0; will-change: transform; }}
  .li {{ position: absolute; left: 0; top: 0; transform: translate(-50%, -50%); white-space: nowrap; text-align: center; }}
  #vinjeta {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 55% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,.5) 100%); }}
  #levo {{ position: absolute; left: 0; top: 0; width: 900px; height: 1080px; background: linear-gradient(90deg, rgba(5,12,20,.8), rgba(5,12,20,.35) 70%, rgba(5,12,20,0)); opacity: 0; }}
  #chip {{ position: absolute; left: 56px; top: 48px; display: flex; align-items: center; gap: 16px; background: rgba(12,14,18,.82); padding: 12px 22px 12px 14px; border-radius: 14px;
          font-weight: 800; font-size: 46px; letter-spacing: 2px; opacity: 0; box-shadow: 0 6px 20px rgba(0,0,0,.4); }}
  #zf {{ height: 66px; width: auto; border-radius: 5px; box-shadow: 0 0 0 2px rgba(255,255,255,.9); }}
  .card {{ position: absolute; left: 70px; top: 470px; width: 760px; opacity: 0; z-index: 3; }}
  .card::after {{ content: ""; position: absolute; left: -46px; top: -26px; right: -20px; bottom: -26px; border-radius: 22px; background: linear-gradient(90deg, rgba(8,12,18,.86), rgba(8,12,18,.55)); z-index: -1; }}
  .kn {{ font-weight: 800; font-size: 34px; color: #ffd21f; letter-spacing: 2px; }}
  .kn span {{ color: rgba(255,255,255,.6); font-size: 26px; }}
  .kt {{ font-weight: 800; font-size: 92px; line-height: 1.02; letter-spacing: .5px; text-shadow: 0 4px 18px rgba(0,0,0,.7); }}
  .km {{ font-weight: 700; font-size: 34px; color: #e9edf2; margin-top: 6px; letter-spacing: 1px; text-shadow: 0 3px 10px rgba(0,0,0,.8); }}
  .card::before {{ content: ""; position: absolute; left: -24px; top: 8px; bottom: 8px; width: 8px; border-radius: 4px; background: #ffd21f; }}
  .zt {{ position: absolute; left: 0; top: 300px; width: 1920px; text-align: center; opacity: 0; }}
  .ztn {{ font-weight: 800; font-size: 150px; letter-spacing: 8px; text-shadow: 0 6px 30px rgba(0,0,0,.75); }}
  .ztf {{ margin-top: 10px; }}
  .ztf img {{ height: 96px; width: auto; border-radius: 8px; box-shadow: 0 0 0 3px rgba(255,255,255,.95), 0 10px 30px rgba(0,0,0,.55); }}
  .zts {{ font-weight: 800; font-size: 40px; letter-spacing: 10px; color: #ffd21f; margin-top: 18px; text-shadow: 0 3px 12px rgba(0,0,0,.8); }}
  #naslov {{ position: absolute; left: 0; top: 330px; width: 1920px; text-align: center; opacity: 0; }}
  #naslov .a {{ font-weight: 800; font-size: 170px; letter-spacing: 6px; line-height: 1; text-shadow: 0 8px 36px rgba(0,0,0,.75); }}
  #naslov .a b {{ color: #ffd21f; }}
  #naslov .s {{ font-weight: 800; font-size: 44px; letter-spacing: 12px; margin-top: 20px; color: #e9edf2; text-shadow: 0 3px 12px rgba(0,0,0,.8); }}
  #kraj {{ position: absolute; left: 0; top: 70px; width: 1920px; text-align: center; font-weight: 800; font-size: 76px; opacity: 0; text-shadow: 0 6px 24px rgba(0,0,0,.8); }}
  #kraj b {{ color: #ffd21f; }}
  .ks {{ margin-top: 22px; display: inline-flex; align-items: baseline; gap: 16px; background: rgba(10,12,16,.78); border: 2px solid rgba(255,210,31,.85); border-radius: 14px; padding: 10px 22px 12px; opacity: 0; }}
  .ks b {{ font-weight: 800; font-size: 64px; color: #ffd21f; letter-spacing: 1px; font-variant-numeric: tabular-nums; }}
  .ks span {{ font-weight: 700; font-size: 30px; color: #fff; white-space: nowrap; }}
  .hl {{ position: absolute; left: 960px; top: 500px; width: 0; height: 0; opacity: 0; }}
  .pt {{ position: absolute; right: 130px; bottom: 150px; display: flex; align-items: flex-end; gap: 22px; pointer-events: none; z-index: 6; }}
  .pi {{ opacity: 0; filter: drop-shadow(0 12px 16px rgba(0,0,0,.55)); }}
  .pi svg {{ width: auto; height: 255px; display: block; }}
  .pi .fo {{ display: block; }}
  .rim {{ position: relative; width: 500px; height: 470px; }}
  .rl {{ position: absolute; left: 0; top: 0; width: 500px; height: 450px; opacity: 0; filter: drop-shadow(0 14px 18px rgba(0,0,0,.6)); }}
  .rl svg {{ width: 500px; height: auto; display: block; }}
  #rB svg {{ filter: drop-shadow(0 0 14px #3fd1ff) saturate(1.3); }}
  .zap {{ position: absolute; left: 0; top: 200px; width: 500px; height: 215px; border-radius: 40px; background: linear-gradient(100deg, transparent 40%, rgba(120,220,255,.85) 50%, transparent 60%); mix-blend-mode: screen; }}
  .brz {{ position: absolute; left: -140px; top: 230px; width: 200px; height: 90px; background: repeating-linear-gradient(180deg, rgba(120,200,255,.0) 0 8px, rgba(120,200,255,.75) 8px 11px); -webkit-mask: linear-gradient(90deg, transparent, #000); }}
  .rt {{ position: absolute; left: 0; right: 0; top: 400px; text-align: center; font-weight: 800; font-size: 34px; letter-spacing: 2px; text-shadow: 0 3px 10px rgba(0,0,0,.9); }}
  .rt span {{ position: absolute; left: 0; right: 0; opacity: 0; }}
  #rtB {{ color: #7fe0ff; }} #rtC {{ color: #ffd21f; }}
  #blic {{ position: absolute; inset: 0; background: #fff; opacity: 0; }}
  .cap {{ position: absolute; left: 160px; right: 160px; bottom: 70px; text-align: center; font-weight: 800; font-size: 46px; line-height: 1.25; opacity: 0;
         text-shadow: 0 0 6px #000, 0 3px 10px rgba(0,0,0,.9); -webkit-text-stroke: 1px rgba(0,0,0,.5); }}
  .cap span {{ color: rgba(255,255,255,.88); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080" data-fps="60">
  <canvas id="mapa" class="clip" width="1920" height="1080" data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
  <div id="logos" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-allow-overlap>
{chr(10).join(logos)}
  </div>
  <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overlap>
    <div id="vinjeta"></div><div id="levo"></div>
    <div id="chip"><img id="zf" src="assets/zastave/svn.png" /><span id="zn">BALKAN</span></div>
    {chr(10).join(cards)}
    {chr(10).join(ttl)}
    <div id="naslov"><div class="a">BRENDOVI <b>BALKANA</b></div><div class="s">6 ZEMALJA · {NB} BRENDOVA</div></div>
    <div id="kraj">Koji brend smo <b>zaboravili?</b></div>
    {chr(10).join(prod_html)}
    {chr(10).join(cap_html)}
    {hook_html}<div id="blic"></div>
  </div>
  <audio id="zvuk" src="assets/zvuk/final.mp3" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="10"></audio>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="assets/mapa.js"></script>
<script>
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{ v: 0 }}, {{ v: 1, duration: {DUR}, ease: "none", onUpdate: function () {{ window.__mapDraw && window.__mapDraw(tl.time()); }} }}, 0);
  function cg(sel, s, e) {{ tl.fromTo(sel, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out", immediateRender: false }}, s); tl.to(sel, {{ opacity: 0, y: -6, duration: 0.16, ease: "power1.in" }}, e - 0.16); }}
  function stat(sel, s) {{ tl.fromTo(sel, {{ opacity: 0, y: 24, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.6)", immediateRender: false }}, s); }}
  function cnt(sel, v, suf, s) {{ const o = {{ x: 0 }}; const el = document.querySelector(sel); tl.fromTo(o, {{ x: 0 }}, {{ x: v, duration: 1.3, ease: "power3.out", immediateRender: false, onUpdate: () => {{ el.textContent = Math.round(o.x).toLocaleString("de-DE") + suf; }} }}, s); }}
  function hook(sel, s, e) {{ tl.fromTo(sel, {{ opacity: 0, scale: 2.6 }}, {{ opacity: 1, scale: 1.55, duration: 0.22, ease: "power4.out", immediateRender: false }}, s);
    tl.to(sel, {{ scale: 1.4, duration: Math.max(0.1, e - s - 0.3), ease: "none" }}, s + 0.22); tl.to(sel, {{ opacity: 0, scale: 1.2, duration: 0.12 }}, e - 0.1);
    tl.fromTo("#blic", {{ opacity: 0.55 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, s); }}
  function pin(sel, s) {{ tl.fromTo(sel, {{ opacity: 0, y: 40, scale: 0.6, rotation: -6 }}, {{ opacity: 1, y: 0, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)", immediateRender: false }}, s);
    tl.to(sel, {{ y: -6, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: 1 }}, s + 0.45); }}
  function pout(sel, e) {{ tl.to(sel, {{ opacity: 0, y: 30, duration: 0.3, ease: "power2.in" }}, e - 0.3); }}
  function rim(a1, a2, a3, e) {{
    tl.fromTo("#rA", {{ opacity: 0, x: 120 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: "power3.out", immediateRender: false }}, a1);
    tl.fromTo("#rtA", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, a1 + 0.1);
    tl.fromTo("#rB", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, immediateRender: false }}, a2); tl.to("#rA", {{ opacity: 0, duration: 0.25 }}, a2);
    tl.fromTo("#rB .zap", {{ x: -420 }}, {{ x: 420, duration: 0.7, ease: "power2.inOut", repeat: 1, immediateRender: false }}, a2);
    tl.fromTo("#rB", {{ x: 0 }}, {{ x: -3, duration: 0.05, yoyo: true, repeat: 7, immediateRender: false }}, a2);
    tl.to("#rtA", {{ opacity: 0, duration: 0.2 }}, a2); tl.fromTo("#rtB", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, a2 + 0.05);
    tl.fromTo("#rC", {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: "power3.out", immediateRender: false }}, a3); tl.to("#rB", {{ opacity: 0, x: 80, duration: 0.4 }}, a3);
    tl.fromTo("#rC .brz", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.5, immediateRender: false }}, a3 + 0.2);
    tl.to("#rtB", {{ opacity: 0, duration: 0.2 }}, a3); tl.fromTo("#rtC", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, immediateRender: false }}, a3 + 0.1);
    tl.to(["#rC", "#rtC"], {{ opacity: 0, duration: 0.3 }}, e - 0.3); }}
  function cw(sel, s) {{ tl.set(sel, {{ color: "#ffd21f" }}, s); tl.set(sel, {{ color: "#ffffff" }}, s + 0.45); }}
  function card(sel, s, e) {{ tl.fromTo(sel, {{ opacity: 0, x: -50 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out", immediateRender: false }}, s); tl.to(sel, {{ opacity: 0, x: -30, duration: 0.3, ease: "power2.in" }}, e - 0.3); }}
  function big(sel, s, e) {{ tl.fromTo(sel, {{ opacity: 0, scale: 0.86 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }}, s); tl.to(sel, {{ opacity: 0, scale: 1.06, duration: 0.4 }}, e - 0.4); }}
  {hook_js}
  big("#naslov", {T_NASLOV:.3f}, {segs[1]["start"] + segs[1]["dur"]:.3f});
  tl.fromTo("#chip", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.4, immediateRender: false }}, {segs[2]["start"]:.3f});
  tl.to("#chip", {{ opacity: 0, duration: 0.4 }}, {o["start"]:.3f});
  tl.fromTo("#levo", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, immediateRender: false }}, {segs[3]["start"]:.3f});
  tl.to("#levo", {{ opacity: 0, duration: 0.6 }}, {o["start"]:.3f});
  tl.fromTo("#kraj", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.5, immediateRender: false }}, {o["start"] + 1.2:.3f});
  {chr(10).join(card_js)}
  {chr(10).join(cap_js)}
  {chr(10).join(prod_js)}
  window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script>
</body>
</html>
'''
open("index.html", "w").write(page)
print("trajanje", DUR, "s =", round(DUR / 60, 2), "min; segmenata", len(segs), "titlova", ci)
