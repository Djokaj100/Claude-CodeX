# Slovenija short (1080x1920): hook (2.100.000 ljudi -> prvi sertifikovani električni avion, Pipistrel) -> "And that's not all!" -> naslov -> brendovi -> pitanje
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); os.chdir(H)
CFG = json.load(open(os.path.join(P, "config.json"))); SR = "sr" in sys.argv[1:]; EN = not SR; GL = os.path.join(P, "glas_sr" if SR else "glas_en")
ST = next((x[3:] for x in sys.argv[1:] if x.startswith("st=")), None)
if ST: SR, EN, GL = True, False, os.path.join(P, f"glas_st_{ST}")
B = json.load(open("assets/brendovi.json")); G = json.load(open("assets/geo.json")); N = len(B); NH = CFG.get("nh", 1)
import soundfile as sf
dur = lambda k: (lambda d: len(d[0]) / d[1])(sf.read(f"{GL}/{k}.wav"))
W = {k: json.load(open(f"{GL}/{k}.json")) for k in ("h1", "h2", "nije", "naslov", "kraj")}
V_HOOK = 0.05; aw = [[V_HOOK + a, V_HOOK + b, t] for a, b, t in W["h1"]]
V_H2 = round(aw[-1][1] + 0.3, 3); bw = [[V_H2 + a, V_H2 + b, t] for a, b, t in W["h2"]]
hw = aw + bw
T_ZOOM = aw[-1][0] if CFG.get("zoom_from_h1") else bw[1 if SR else 2][0]                          # "built": kamera uleće na Ajdovščinu
for i in range(NH): B[i]["t"] = round(bw[CFG["hook_idx"][i]][0], 3)
T_OVDJE = B[0]["t"]
V_NIJE = round(bw[-1][1] + 0.35, 3); T_OUT = V_NIJE - 0.05; T_FULL = V_NIJE + 1.05
V_NASLOV = round(T_FULL - 0.2, 3); T_WAVE = 0.45
SLOT = CFG["slot"]; T_INTRO = round(V_NASLOV + 1.3, 3)
for i, b in enumerate(B[NH:]): b["t"] = round(T_INTRO + i * SLOT, 3)
T_END = round(T_INTRO + (N - NH) * SLOT, 3); V_KRAJ = T_END + 0.55; DUR = round(V_KRAJ + dur("kraj") + 0.9, 3)
for b in B: b["off"] = b.get("off", (0, 0)); b["view"] = b.get("view", CFG["view"]); b["sz"] = b.get("sz", 1.0)
SH = "filter:drop-shadow(0 4px 6px rgba(0,0,0,.55)) drop-shadow(0 0 2px rgba(0,0,0,.4));"
logos = "\n".join(f'<div class="logo" id="L{i}"><div class="li" style="{SH}">{b["logo"]}</div></div>' for i, b in enumerate(B))
data = {"B": [{k: b[k] for k in ("name", "px", "district", "t", "off", "view", "sz")} for b in B], "G": G, "DUR": DUR, "T_INTRO": T_INTRO, "SLOT": SLOT,
        "T_END": T_END, "VBASE": CFG["view"], "FIT": CFG["fit"], "T_OUT": T_OUT, "T_FULL": T_FULL, "T_WAVE": T_WAVE, "T_ZOOM": T_ZOOM, "V_HOOK": V_HOOK, "V_H2": V_H2, "NH": NH, "HC": CFG.get("hook_c"), "HV": CFG.get("hook_view")}
# hook reči: kinetička tipografija sinhronizovana sa glasom
NA = len(aw)
C0 = aw[CFG["cnt_from"]][0] - 0.1 if "cnt_from" in CFG else 0.0
if SR and "sp" in CFG:
    SP = [tuple(x[:2]) + (x[2],) for x in CFG["sp"]]; BRA = tuple(CFG["bra"]); SPB = [(t, c, NA + j) for t, c, j in CFG["spb"]]; BRB = tuple(CFG["brb"])
    NIJE_HTML, TITLE, PIT, PPL, LOC = CFG["nije_html"], CFG["title"], CFG["pit"], CFG["ppl"], "de-DE"
elif SR:
    SP = [("Samo", "", 0), ("2 miliona", "y", 1), ("ljudi", "", 3)]; BRA = (0, 1)
    SPB = [("I napravili su", "", NA + 0), ("prvi", "y", NA + 3), ("odobreni", "", NA + 4), ("električni", "y", NA + 5), ("avion", "y", NA + 6), ("na svetu", "", NA + 7)]; BRB = (0, 2, 4)
    NIJE_HTML = 'I TO <span class="y">NIJE</span><br>SVE...'; TITLE = 'Napravljeno u <span class="y">Sloveniji</span>'; PIT = 'Koji brend smo<br><span class="y">zaboravili?</span>'
    PPL, LOC = "LJUDI", "de-DE"
else:
    SP = [("Only", "", 0), ("2 million", "y", 1), ("people", "", 3), ("live here", "", 4)]; BRA = (0, 1)
    SPB = [("The world's", "", NA + 4), ("first", "y", NA + 5), ("certified", "", NA + 6), ("electric", "y", NA + 7), ("airplane", "y", NA + 8)]; BRB = (1, 2)
    NIJE_HTML = 'AND THAT\'S<br><span class="y">NOT ALL</span>...'; TITLE = CFG["title_html"]; PIT = 'Which brand<br>did we <span class="y">miss?</span>'
    PPL, LOC = "PEOPLE", "en-US"
SPI = [j for _, _, j in SP] + [j for _, _, j in SPB]
HK_HTML = "".join(f'<span class="hw {c}" id="w{i}">{t}</span>' + ("<br>" if i in BRA else "") for i, (t, c, j) in enumerate(SP))
HKB_HTML = "".join(f'<span class="hw {c}" id="w{i + len(SP)}">{t}</span>' + ("<br>" if i in BRB else "") for i, (t, c, j) in enumerate(SPB))
js = []
for i, b in enumerate(B[NH:]):
    s = b["t"]
    js.append(f'tl.set("#pn", {{ textContent: "{i + NH + 1:02d}/{N}" }}, {s}); tl.set("#pt", {{ textContent: {json.dumps(b["name"].upper(), ensure_ascii=False)} }}, {s});'
              f'tl.fromTo("#pill", {{ scale: 0.86 }}, {{ scale: 1, duration: 0.22, ease: "back.out(3)", immediateRender: false }}, {s});'
              f'tl.fromTo("#pbar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {SLOT - 0.05}, ease: "none", immediateRender: false }}, {s});')
page = f'''<!doctype html>
<html lang="{"sr" if SR else "en"}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<link rel="stylesheet" href="assets/fonts/fonts.css" />
<script src="assets/gsap.min.js"></script>
<script>
  window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
  window.__hf.buildReady["mapa"] = new Promise(function (res, rej) {{ window.__mapResolve = res; window.__mapReject = rej; }});
</script>
<style>
  html, body {{ margin: 0; background: #0b1a2a; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0b1a2a; font-family: "Open Sans", sans-serif; }}
  #mapa, #logos {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
  .logo {{ position: absolute; left: 0; top: 0; width: 0; height: 0; opacity: 0; will-change: transform; }}
  .li {{ position: absolute; left: 0; top: 0; transform: translate(-50%, -50%); white-space: nowrap; text-align: center; }}
  #naslov, #pitanje {{ position: absolute; left: 0; top: 210px; width: 1080px; text-align: center; font-weight: 800; font-size: {CFG["title_fs"]}px; color: #fff;
            text-shadow: 0 4px 14px rgba(0,0,0,.7), 0 0 3px rgba(0,0,0,.6); opacity: 0; }}
  #pitanje {{ font-size: 76px; line-height: 1.12; }}
  .y {{ color: #ffd21f; }}
  #zastava {{ display: inline-block; width: 96px; height: 64px; border-radius: 8px; overflow: hidden; vertical-align: 6px; margin-left: 22px; box-shadow: 0 4px 12px rgba(0,0,0,.6); border: 3px solid #fff; }}
  #zastava i {{ display: block; height: 33.34%; }}
  #pillw {{ position: absolute; left: 0; top: 1540px; width: 1080px; text-align: center; }}
  #pill {{ display: inline-block; position: relative; background: rgba(16,16,18,.9); color: #fff; font-weight: 800; font-size: 50px; padding: 14px 34px 18px;
          border-radius: 16px; box-shadow: 0 8px 26px rgba(0,0,0,.5); opacity: 0; }}
  #pn {{ color: #ffd21f; margin-right: 14px; }}
  #pbar {{ position: absolute; left: 24px; right: 24px; bottom: 7px; height: 6px; border-radius: 3px; background: #ffd21f; transform-origin: 0 50%; transform: scaleX(0); }}
  #vinjeta {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 52%, rgba(0,0,0,.5) 100%); pointer-events: none; }}
  #hook {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
  #hk-top {{ position: absolute; left: 0; top: 150px; width: 1080px; text-align: center; color: #fff; font-family: Anton; text-transform: uppercase;
            text-shadow: 0 6px 22px rgba(0,0,0,.8), 0 0 4px rgba(0,0,0,.7); }}
  .hw {{ display: inline-block; font-size: 112px; line-height: 1.0; margin: 0 12px; opacity: 0; }}
  .hw.y {{ color: #ffd21f; }}
  #hk-top .hw {{ font-size: {CFG.get("hk_fs", 165)}px; }}
  #brz {{ position: absolute; left: 0; top: 1220px; width: 1080px; text-align: center; font-family: Anton; color: #ffd21f; opacity: 0;
         text-shadow: 0 8px 30px rgba(0,0,0,.85), 0 0 5px rgba(0,0,0,.8); }}
  #hk-b {{ position: absolute; left: 0; top: 150px; width: 1080px; text-align: center; color: #fff; font-family: Anton; text-transform: uppercase;
            text-shadow: 0 6px 22px rgba(0,0,0,.8), 0 0 4px rgba(0,0,0,.7); }}
  #brz b {{ font-size: 230px; font-weight: 400; line-height: 1; font-variant-numeric: tabular-nums; }}
  #brz span {{ font-size: 96px; color: #fff; margin-left: 14px; }}
  #brzbar {{ position: absolute; left: 140px; top: 1580px; width: 800px; height: 18px; border-radius: 9px; background: rgba(0,0,0,.55); border: 3px solid rgba(255,255,255,.8); opacity: 0; overflow: hidden; }}
  #brzfill {{ height: 100%; width: 100%; background: linear-gradient(90deg, #ffd21f, #ff5a1f, #ff1f3d); transform-origin: 0 50%; transform: scaleX(0); }}
  #ovdje {{ position: absolute; left: 0; top: 0; width: 1080px; text-align: center; opacity: 0; }}
  #nije {{ position: absolute; left: 0; top: 1160px; width: 1080px; text-align: center; font-family: Anton; font-size: 150px; color: #fff; opacity: 0;
          text-shadow: 0 8px 30px rgba(0,0,0,.85), 0 0 5px rgba(0,0,0,.8); line-height: 1.05; }}
  #blic {{ position: absolute; inset: 0; background: #fff; opacity: 0; }}
  #brzine {{ position: absolute; inset: -200px; opacity: 0; background: repeating-conic-gradient(from 0deg at 50% 46%, rgba(255,255,255,.0) 0deg 4deg, rgba(255,255,255,.10) 4deg 5deg); 
            -webkit-mask: radial-gradient(circle at 50% 46%, transparent 30%, #000 70%); mask: radial-gradient(circle at 50% 46%, transparent 30%, #000 70%); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="60">
  <canvas id="mapa" class="clip" width="1080" height="1920" data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
  <div id="brzine" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1"></div>
  <div id="logos" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overlap>
{logos}
  </div>
  <div id="vinjeta" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3"></div>
  <div id="hook" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">
    <div id="hk-top">{HK_HTML}</div>
    <div id="hk-b">{HKB_HTML}</div>
    <div id="brz"><b id="brzn">0</b><br><span>{PPL}</span></div>
    <div id="brzbar"><div id="brzfill"></div></div>
    <div id="nije">{NIJE_HTML}</div>
  </div>
  <div id="naslov" class="clip" data-start="0" data-duration="{DUR}" data-track-index="5">{TITLE}{CFG["flag_html"]}</div>
  <div id="pitanje" class="clip" data-start="0" data-duration="{DUR}" data-track-index="6">{PIT}</div>
  <div id="pillw" class="clip" data-start="0" data-duration="{DUR}" data-track-index="7"><div id="pill"><span id="pn">{NH + 1:02d}/{N}</span><span id="pt">{B[NH]["name"].upper()}</span><div id="pbar"></div></div></div>
  <div id="blic" class="clip" data-start="0" data-duration="{DUR}" data-track-index="8"></div>
  <audio id="zvuk" src="assets/zvuk/final.wav" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="10"></audio>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="assets/mapa.js"></script>
<script>
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{ v: 0 }}, {{ v: 1, duration: {DUR}, ease: "none", onUpdate: function () {{ window.__mapDraw && window.__mapDraw(tl.time()); }} }}, 0);
  // HOOK
  tl.fromTo("#blic", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.18, immediateRender: false }}, 0);
  tl.fromTo("#brzine", {{ opacity: 0, rotation: 0 }}, {{ opacity: 1, rotation: 8, duration: 0.6, ease: "power2.out", immediateRender: false }}, 0.05);
  tl.to("#brzine", {{ rotation: 30, duration: {T_OUT:.3f}, ease: "none" }}, 0.65); tl.to("#brzine", {{ opacity: 0, duration: 0.4 }}, {T_OUT:.3f});
  {"".join(f'tl.fromTo("#w{i}", {{ opacity: 0, scale: 1.9, y: 20 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.2, ease: "power4.out", immediateRender: false }}, {hw[j][0] - 0.04:.3f});' for i, j in enumerate(SPI))}
  tl.to(["#hk-top", "#brz", "#brzbar"], {{ opacity: 0, y: -40, duration: 0.25, ease: "power2.in" }}, {V_H2 - 0.2:.3f});
  tl.fromTo("#blic", {{ opacity: 0.5 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {T_ZOOM:.3f});
  tl.fromTo("#brz", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "back.out(2)", immediateRender: false }}, {C0:.3f});
  tl.fromTo("#brzbar", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15, immediateRender: false }}, {C0 + 0.05:.3f});
  const sp = {{ v: 0 }}, spEl = document.getElementById("brzn");
  tl.fromTo(sp, {{ v: 0 }}, {{ v: {CFG.get('cnt', 2100000)}, duration: {aw[SPI[len(SP) - 1]][1] - C0 - 0.06:.3f}, ease: "power2.out", immediateRender: false, onUpdate: () => {{ spEl.textContent = Math.round(sp.v).toLocaleString("{LOC}"); }} }}, {C0 + 0.06:.3f});
  tl.fromTo("#brzfill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {aw[SPI[len(SP) - 1]][1] - C0 - 0.06:.3f}, ease: "power2.out", immediateRender: false }}, {C0 + 0.06:.3f});
  tl.fromTo("#mapa", {{ scale: 1.18 }}, {{ scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }}, 0);
  tl.fromTo("#hook", {{ x: -14, y: 8 }}, {{ x: 0, y: 0, duration: 0.25, ease: "elastic.out(1,0.3)", immediateRender: false }}, 0.02);
  tl.fromTo("#hook", {{ x: 12, y: -8 }}, {{ x: 0, y: 0, duration: 0.25, ease: "elastic.out(1,0.3)", immediateRender: false }}, {aw[SPI[len(SP) - 1]][1]:.3f});
  tl.fromTo("#brz b", {{ scale: 1 }}, {{ scale: 1.18, color: "#ff3b3b", duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }}, {aw[SPI[len(SP) - 1]][1]:.3f});
  tl.fromTo("#blic", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, {T_OVDJE:.3f});
  tl.to("#hk-b", {{ opacity: 0, y: -40, duration: 0.25, ease: "power2.in" }}, {T_OUT - 0.25:.3f});
  tl.fromTo("#nije", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "power4.out", immediateRender: false }}, {V_NIJE + 0.05:.3f});
  tl.to("#nije", {{ opacity: 0, scale: 0.85, duration: 0.25, ease: "power2.in" }}, {T_FULL - 0.3:.3f});
  // naslov i kraj
  tl.fromTo("#naslov", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }}, {V_NASLOV:.3f});
  tl.to("#naslov", {{ opacity: 0, y: -30, duration: 0.3 }}, {T_INTRO + 0.6:.3f});
  tl.fromTo("#pitanje", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {V_KRAJ - 0.05:.3f});
  tl.fromTo("#pitanje .y", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }}, {V_KRAJ + 0.6:.3f});
  tl.fromTo("#pill", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {T_INTRO - 0.15:.3f});
  tl.to("#pill", {{ opacity: 0, y: 40, duration: 0.25 }}, {T_END + 0.2:.3f});
  {"".join(js)}
  window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script>
</body>
</html>
'''
open("index.html", "w").write(page)
json.dump({"T_CNT": round(aw[SPI[len(SP) - 1]][1], 3), "GL": GL, "V_H2": V_H2, "T_ZOOM": T_ZOOM, "DUR": DUR, "B": [{"name": b["name"], "t": b["t"]} for b in B], "T_END": T_END, "V_HOOK": V_HOOK, "V_NIJE": V_NIJE, "V_NASLOV": V_NASLOV, "V_KRAJ": V_KRAJ,
           "T_OVDJE": T_OVDJE, "T_OUT": T_OUT, "NH": NH, "C0": C0}, open("vreme.json", "w"), ensure_ascii=False, indent=1)
print("trajanje", DUR, "brendova", N, "intro", T_INTRO)
