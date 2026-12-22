# Upotreba: build.py <folder zemlje>  -> <folder>/video/index.html (1080x1920 short sa mapom i brendovima)
import json, os, html, sys
P = os.path.abspath(sys.argv[1]); CFG = json.load(open(os.path.join(P, "config.json")))
TXT = {"naslov": CFG["title_html"], "pill": CFG["pill"], "fs": CFG.get("title_fs", 84)}
H = os.path.join(P, "video"); os.chdir(H)
B = json.load(open("assets/brendovi.json"))
G = json.load(open("assets/geo.json"))
N = len(B)
T_INTRO, SLOT = 2.6, CFG.get("slot", 1.15)
T_END = T_INTRO + N * SLOT
DUR = round(T_END + 4.4, 3)
for i, b in enumerate(B): b["t"] = round(T_INTRO + i * SLOT, 3)
SH = "filter:drop-shadow(0 4px 6px rgba(0,0,0,.55)) drop-shadow(0 0 2px rgba(0,0,0,.4));"
LOGO = {b["name"]: b["logo"] for b in B}
for b in B:
    b["off"] = b.get("off", (0, 0)); b["view"] = b.get("view", CFG["view"]); b["sz"] = b.get("sz", 1.0)
logos = "\n".join(f'<div class="logo" id="L{i}"><div class="li" style="{SH}">{LOGO[b["name"]]}</div></div>' for i, b in enumerate(B))
data = {"B": [{k: b[k] for k in ("name", "px", "district", "t", "off", "view", "sz")} for b in B], "G": G, "DUR": DUR, "T_INTRO": T_INTRO, "SLOT": SLOT, "T_END": T_END, "VBASE": CFG["view"], "FIT": CFG.get("fit", 0.78)}

pill_js = []
for i, b in enumerate(B):
    s = b["t"]; e = b["t"] + SLOT
    pill_js.append(f'tl.set("#pn", {{ textContent: "{i + 1:02d}/{N}" }}, {s}); tl.set("#pt", {{ textContent: {json.dumps(b["name"].upper())} }}, {s});'
                   f'tl.fromTo("#pill", {{ scale: 0.86 }}, {{ scale: 1, duration: 0.22, ease: "back.out(3)", immediateRender: false }}, {s});'
                   f'tl.fromTo("#pbar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {SLOT - 0.05}, ease: "none", immediateRender: false }}, {s});')

page = f'''<!doctype html>
<html lang="en">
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
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0b1a2a; font-family: "Open Sans", Inter, sans-serif; }}
  #mapa {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
  #logos {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
  .logo {{ position: absolute; left: 0; top: 0; width: 0; height: 0; opacity: 0; will-change: transform; }}
  .li {{ position: absolute; left: 0; top: 0; transform: translate(-50%, -50%); white-space: nowrap; text-align: center; }}
  #naslov {{ position: absolute; left: 0; top: 200px; width: 1080px; text-align: center; font-weight: 800; font-size: {TXT["fs"]}px; color: #fff; letter-spacing: 0.5px;
            text-shadow: 0 4px 14px rgba(0,0,0,.7), 0 0 3px rgba(0,0,0,.6); opacity: 0; }}
  #naslov .y {{ color: #ffd21f; }}
  #zastava {{ display: inline-block; width: 96px; height: 64px; border-radius: 8px; overflow: hidden; vertical-align: 6px; margin-left: 22px; box-shadow: 0 4px 12px rgba(0,0,0,.6); border: 3px solid #fff; }}
  #zastava i {{ display: block; height: 33.34%; }}
  #pillw {{ position: absolute; left: 0; top: 1540px; width: 1080px; text-align: center; }}
  #pill {{ display: inline-block; position: relative; background: rgba(16,16,18,.9); color: #fff; font-weight: 800; font-size: 50px; padding: 14px 34px 18px;
          border-radius: 16px; box-shadow: 0 8px 26px rgba(0,0,0,.5); letter-spacing: 0.5px; opacity: 0; }}
  #pn {{ color: #ffd21f; margin-right: 14px; }}
  #pbar {{ position: absolute; left: 24px; right: 24px; bottom: 7px; height: 6px; border-radius: 3px; background: #ffd21f; transform-origin: 0 50%; transform: scaleX(0); }}
  #vinjeta {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 58%, rgba(0,0,0,.42) 100%); pointer-events: none; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <canvas id="mapa" class="clip" width="1080" height="1920" data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
  <div id="logos" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-allow-overlap>
{logos}
  </div>
  <div id="vinjeta" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2"></div>
  <div id="naslov" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3">{TXT["naslov"]}{CFG["flag_html"]}</div>
  <div id="pillw" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4"><div id="pill"><span id="pn">{N}</span><span id="pt">{TXT["pill"]}</span><div id="pbar"></div></div></div>
  <audio id="zvuk" src="assets/zvuk/final.wav" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="10"></audio>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="assets/mapa.js"></script>
<script>
  const tl = gsap.timeline({{ paused: true }});
  tl.to({{ v: 0 }}, {{ v: 1, duration: {DUR}, ease: "none", onUpdate: function () {{ window.__mapDraw && window.__mapDraw(tl.time()); }} }}, 0);
  // naslov: "Made in Serbia"
  tl.fromTo("#naslov", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }}, 0.05);
  tl.to("#naslov", {{ opacity: 0, y: -30, duration: 0.3 }}, {T_INTRO - 0.35});
  tl.fromTo("#naslov", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {T_END + 0.5});
  tl.fromTo("#pill", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, 0.25);
  tl.to("#pill", {{ opacity: 0, y: 40, duration: 0.25 }}, {T_END + 0.2});
  {"".join(pill_js)}
  window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script>
</body>
</html>
'''
open("index.html", "w").write(page)
json.dump({"DUR": DUR, "B": [{"name": b["name"], "t": b["t"]} for b in B], "T_END": T_END}, open("vreme.json", "w"), ensure_ascii=False, indent=1)
print("trajanje", DUR, "brendova", N)
