# Pravi index.html za "Made in Serbia" short (1080x1920): satelitska mapa, brendovi po gradovima, natpisi.
import json, os, html, sys
SR = "sr" in sys.argv[1:]
TXT = {"naslov": 'Napravljeno u <span class="y">Srbiji</span>' if SR else 'Made in <span class="y">Serbia</span>', "pill": "BRENDOVA KOJE VEĆ ZNAŠ" if SR else "BRANDS YOU ALREADY KNOW", "fs": 84 if SR else 100}
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
B = json.load(open("assets/brendovi.json"))
G = json.load(open("assets/geo.json"))
N = len(B)
T_INTRO, SLOT = 2.6, 1.15
T_END = T_INTRO + N * SLOT
DUR = round(T_END + 4.4, 3)
for i, b in enumerate(B): b["t"] = round(T_INTRO + i * SLOT, 3)

# izgled "logotipa" (stilizovani natpisi u bojama brenda)
SH = "filter:drop-shadow(0 4px 6px rgba(0,0,0,.55)) drop-shadow(0 0 2px rgba(0,0,0,.4));"
def L(s): return s
LOGO = {
 "Pionir": '<span style="font:900 64px Inter;color:#fff;background:#d5121b;padding:6px 24px 8px;border-radius:14px;letter-spacing:3px;border:4px solid #fff">PIONIR</span>',
 "Jelen Pivo": '<div style="font:italic 900 76px \'Playfair Display\';color:#0d7a40;-webkit-text-stroke:2.5px #f0cc63;line-height:.95">Jelen</div><div style="display:inline-block;font:700 26px Oswald;color:#0d5a30;letter-spacing:12px;background:#f0cc63;padding:1px 6px 1px 18px;border-radius:4px">PIVO</div>',
 "Carnex": '<span style="font:900 54px Montserrat;color:#d71920;background:#fff;padding:10px 34px;border-radius:50%;border:5px solid #d71920;letter-spacing:1px">CARNEX</span>',
 "Nectar": '<span style="font:76px Pacifico;color:#f59a00;-webkit-text-stroke:2px #fff;text-shadow:0 0 0 #fff">Nectar</span><span style="display:inline-block;width:26px;height:40px;background:#3aaa35;border-radius:0 26px 0 26px;margin-left:6px;vertical-align:28px"></span>',
 "Lav Pivo": '<div style="display:inline-block;background:#7a1020;border:4px solid #f2c230;border-radius:12px;padding:0 22px 4px"><div style="font:96px \'Bebas Neue\';color:#f2c230;line-height:1">LAV</div><div style="font:700 22px Oswald;color:#fff;letter-spacing:10px;margin-top:-6px">PIVO</div></div>',
 "NIS": '<div style="font:900 96px Inter;color:#0047ba;-webkit-text-stroke:3px #fff;line-height:1">NIS</div><div style="height:10px;background:#e4002b;border-radius:5px;margin:2px 18px 0"></div>',
 "Dijamant": '<span style="display:inline-block;width:46px;height:46px;background:#ffd400;transform:rotate(45deg);border:4px solid #1d3f94;margin-right:14px;vertical-align:-4px"></span><span style="font:900 58px Montserrat;color:#1d3f94;-webkit-text-stroke:2px #fff">DIJAMANT</span>',
 "Hemofarm": '<span style="font:56px \'Alfa Slab One\';color:#0057a8;-webkit-text-stroke:2px #fff">HEMOFARM</span>',
 "Bambi": '<span style="font:84px Pacifico;color:#e30613;-webkit-text-stroke:3px #fff">Bambi</span>',
 "Imlek": '<span style="font:900 86px Nunito;color:#0062ad;-webkit-text-stroke:3px #fff;letter-spacing:-1px">imlek</span>',
 "Frikom": '<span style="font:66px Righteous;color:#0074c1;-webkit-text-stroke:2.5px #e8f6ff">FRIKOM</span>',
 "Štark": '<span style="font:78px Anton;color:#e2001a;-webkit-text-stroke:2px #fff;text-shadow:5px 5px 0 #ffd200">ŠTARK</span>',
 "mts": '<span style="display:inline-block;font:900 70px Inter;color:#fff;background:#e30613;padding:0 26px 12px;border-radius:16px;border:4px solid #fff">mts</span>',
 "Nordeus": '<span style="font:800 54px Montserrat;color:#141414;-webkit-text-stroke:1.5px #fff;letter-spacing:6px">NORDEUS</span>',
 "Galenika": '<span style="font:900 58px Montserrat;color:#00953f;-webkit-text-stroke:2px #fff">GALENIKA</span>',
 "Air Serbia": '<div style="font:900 52px Montserrat;color:#1b2f63;-webkit-text-stroke:2px #fff;letter-spacing:2px">AIR SERBIA</div><div style="height:8px;background:#d2232a;border-radius:4px;margin:2px 40px 0"></div>',
 "Krušik": '<span style="font:700 70px Oswald;color:#a10d10;-webkit-text-stroke:2px #fff;letter-spacing:4px">KRUŠIK</span>',
 "Knjaz Miloš": '<div style="font:30px FreeSerif;color:#d2232a;line-height:.8">♛</div><div style="font:800 56px \'Playfair Display\';color:#003f86;-webkit-text-stroke:2px #fff">Knjaz Miloš</div>',
 "Takovo": '<span style="font:80px Lobster;color:#c8102e;-webkit-text-stroke:2.5px #fff">Takovo</span>',
 "Zastava": '<div style="font:60px \'Alfa Slab One\';color:#c8102e;-webkit-text-stroke:2px #fff">ZASTAVA</div><div style="height:8px;background:#0c3d91;border-radius:4px;margin:0 30px"></div>',
 "Zlatiborac": '<span style="font:italic 900 60px \'Playfair Display\';color:#7a3e16;-webkit-text-stroke:2px #f3c76a">Zlatiborac</span>',
 "FAP": '<span style="display:inline-block;font:900 76px Inter;color:#fff;background:#0051a2;padding:0 26px 4px;border-radius:12px;border:4px solid #fff;letter-spacing:4px">FAP</span>',
 "Zlatar": '<span style="font:68px Righteous;color:#f7b500;-webkit-text-stroke:3px #003a80">ZLATAR</span>',
 "Rubin": '<span style="font:800 72px \'Playfair Display\';color:#9e0f22;-webkit-text-stroke:2px #fff;letter-spacing:3px">RUBIN</span>',
 "Jaffa": '<span style="font:86px Lobster;color:#f47b00;-webkit-text-stroke:3px #003c8f">Jaffa</span>',
 "Zaječarsko": '<span style="font:700 58px Oswald;color:#00703c;-webkit-text-stroke:2px #f2cd5c;letter-spacing:2px">ZAJEČARSKO</span>',
 "Ei Niš": '<span style="font:900 86px Inter;color:#0057a8;-webkit-text-stroke:3px #fff">Ei</span><span style="font:800 40px Montserrat;color:#fff;background:#0057a8;padding:2px 10px;border-radius:6px;margin-left:8px;vertical-align:14px">NIŠ</span>',
 "Tigar": '<span style="font:80px Anton;color:#ff7a00;-webkit-text-stroke:3px #111;letter-spacing:3px">TIGAR</span>',
 "Rosa": '<span style="font:84px Pacifico;color:#e4007c;-webkit-text-stroke:3px #dff3ff">Rosa</span>',
 "Simpo": '<span style="font:900 66px Montserrat;color:#3d4a57;-webkit-text-stroke:2.5px #fff;letter-spacing:3px">SIMPO</span>',
}
# Beograd: gusto, pa logotipi idu u krug oko grada i kamera prilazi bliže
OFF = {"Imlek": (0, -330), "Frikom": (380, -60), "Štark": (330, 300), "mts": (-60, 120), "Nordeus": (-120, 400), "Galenika": (-380, -150), "Air Serbia": (-560, 160),
       "Lav Pivo": (0, -170), "Nectar": (-250, 120), "NIS": (220, 160), "Zlatiborac": (0, -160), "FAP": (-120, 80), "Zlatar": (120, 200), "Jaffa": (0, -120), "Rubin": (0, 150)}
for b in B:
    b["off"] = OFF.get(b["name"], (0, 0)); b["view"] = 1700 if b["district"] == "Grad Beograd" else 2600
    b["sz"] = 0.72 if b["district"] == "Grad Beograd" else 1.0

logos = "\n".join(f'<div class="logo" id="L{i}"><div class="li" style="{SH}">{LOGO[b["name"]]}</div></div>' for i, b in enumerate(B))
data = {"B": [{k: b[k] for k in ("name", "px", "district", "t", "off", "view", "sz")} for b in B], "G": G, "DUR": DUR, "T_INTRO": T_INTRO, "SLOT": SLOT, "T_END": T_END}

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
  <div id="naslov" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3">{TXT["naslov"]}<span id="zastava"><i style="background:#c6363c"></i><i style="background:#0c4076"></i><i style="background:#fff"></i></span></div>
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
json.dump({"DUR": DUR, "B": [{"name": b["name"], "say": next(x["say"] for x in json.load(open("../brendovi.json")) if x["name"] == b["name"]), "t": b["t"]} for b in B], "T_END": T_END}, open("vreme.json", "w"), ensure_ascii=False, indent=1)
print("trajanje", DUR, "brendova", N)
