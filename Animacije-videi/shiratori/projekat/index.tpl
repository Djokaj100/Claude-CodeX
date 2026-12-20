<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <script src="assets/three.min.js"></script>
    <style>
      :root { --ink: #ffffff; --pill-bg: #f4f4f4; --pill-ink: #5b2019; --key: #3a70d2; --font: "Nunito"; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1920px; height: 1080px; overflow: hidden; background: #0b0d14; }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: var(--font); }
      #svet { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
      #vinjeta { position: absolute; inset: 0; pointer-events: none;
        background: radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 100%); }
      #sepia-sat { position: absolute; inset: 0; background: #808080; mix-blend-mode: saturation; opacity: 0; }
      #sepia-ton { position: absolute; inset: 0; background: #8a6a45; mix-blend-mode: color; opacity: 0; }
      #blic { position: absolute; inset: 0; background: #e8f0ff; opacity: 0; }
      #crno { position: absolute; inset: 0; background: #000; opacity: 0; }
      #titlovi { position: absolute; left: 0; top: 0; width: 1920px; height: 260px; overflow: visible; }
      .grp { position: absolute; left: 0; top: 108px; width: 1920px; padding: 0 260px; text-align: center;
        font-weight: 800; font-size: 64px; line-height: 80px; color: var(--ink); opacity: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.55), 0 4px 26px rgba(0,0,0,0.55); }
      .w { display: inline-block; position: relative; opacity: 0; margin: 0 4px; }
      .w.key::after { content: ""; position: absolute; left: -10px; right: -10px; top: 2px; bottom: 2px;
        border: 3px solid var(--key); border-radius: 6px; opacity: var(--ko, 0); }
      .pillwrap { position: absolute; left: 0; width: 1920px; text-align: center; }
      .pill { display: inline-block; background: var(--pill-bg); color: var(--pill-ink); font-weight: 900;
        font-size: 40px; letter-spacing: 0.02em; padding: 10px 28px 8px; border-radius: 14px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.28); }
      .cardwrap { position: absolute; left: 120px; top: 846px; }
      .card { display: inline-block; background: rgba(18,16,20,0.88); border: 2px solid rgba(255,255,255,0.85);
        border-radius: 8px; padding: 12px 22px 10px; color: #fff; }
      .ct { font-weight: 900; font-size: 34px; letter-spacing: 0.06em; line-height: 38px; }
      .cs { font-weight: 800; font-size: 28px; letter-spacing: 0.18em; opacity: 0.8; margin-top: 2px; }
      .tag { position: absolute; left: 0; top: 1000px; width: 1920px; text-align: center; }
      .tag span { display: inline-block; font-weight: 900; font-size: 28px; letter-spacing: 0.2em; color: #fff;
        background: rgba(20,14,10,0.7); padding: 6px 14px 5px; border-radius: 4px; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{{DUR}}" data-width="1920" data-height="1080">
      <canvas id="svet" class="clip" data-start="0" data-duration="{{DUR}}" data-track-index="0"></canvas>
      <div id="looks" class="clip" data-start="0" data-duration="{{DUR}}" data-track-index="1" data-layout-allow-overlap>
        <div id="sepia-sat"></div><div id="sepia-ton"></div><div id="vinjeta"></div><div id="blic"></div><div id="crno"></div>
      </div>
      <div id="legenda" class="clip tag" data-start="67.54" data-duration="16.82" data-track-index="6"><span>THE LEGEND</span></div>
      <div id="cinjenice" class="clip tag" data-start="84.36" data-duration="2.56" data-track-index="6"><span>THE FACTS</span></div>
      {{PILLS}}
      {{CARDS}}
      <div id="titlovi" class="clip" data-start="0" data-duration="{{DUR}}" data-track-index="3" data-track-kind="captions" data-layout-allow-overlap>
        {{CAPTIONS}}
      </div>
      <audio id="naracija" src="assets/zvuk/naracija.wav" data-start="0" data-duration="{{DUR}}" data-volume="1" data-track-index="10"></audio>
      <audio id="muzika" src="assets/zvuk/muzika.mp3" data-start="0" data-duration="{{DUR}}" data-volume="0.55" data-fade-out="1.5" data-track-index="11"></audio>
      {{SFX}}
    </div>
    <script src="assets/svet.js"></script>
    <script>
      const tl = gsap.timeline({ paused: true });
      // 3D svet prati vreme timeline-a
      tl.to({ v: 0 }, { v: 1, duration: {{DUR}}, ease: "none", onUpdate: function () { window.__svetRender && window.__svetRender(tl.time()); } }, 0);

      function cg(sel, s, e) {
        tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.06, immediateRender: false }, s);
        tl.to(sel, { opacity: 0, duration: 0.08 }, e - 0.08);
        tl.set(sel, { opacity: 0, visibility: "hidden" }, e);
      }
      function cw(sel, s, e, key) {
        tl.fromTo(sel, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.1, ease: "power2.out", immediateRender: false }, s);
        tl.to(sel, { opacity: 0.5, duration: 0.12 }, e + 0.05);
        if (key) { tl.fromTo(sel, { "--ko": 0 }, { "--ko": 1, duration: 0.08, immediateRender: false }, s); tl.to(sel, { "--ko": 0, duration: 0.1 }, e + 0.25); }
      }
      function pop(sel, s, d) {
        tl.fromTo(sel, { scale: 0.4, opacity: 0, y: 16 }, { scale: 1, opacity: 1, y: 0, duration: 0.32, ease: "back.out(2.4)" }, s);
        tl.to(sel, { scale: 0.9, opacity: 0, duration: 0.14, ease: "power2.in" }, s + d - 0.16);
      }
      function card(sel, s, d) {
        tl.fromTo(sel, { x: -40, opacity: 0 }, { x: 0, opacity: 1, duration: 0.28, ease: "power3.out" }, s);
        tl.to(sel, { opacity: 0, duration: 0.18 }, s + d - 0.2);
      }
      {{CAPJS}}
      {{PILLJS}}
      // legenda: sepija
      tl.fromTo("#sepia-sat", { opacity: 0 }, { opacity: 0.78, duration: 0.35, immediateRender: false }, 67.54);
      tl.fromTo("#sepia-ton", { opacity: 0 }, { opacity: 0.55, duration: 0.35, immediateRender: false }, 67.54);
      tl.to(["#sepia-sat", "#sepia-ton"], { opacity: 0, duration: 0.3 }, 84.2);
      tl.fromTo("#legenda span", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 67.6);
      tl.fromTo("#cinjenice span", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 84.4);
      // grom
      tl.fromTo("#blic", { opacity: 0 }, { opacity: 0.85, duration: 0.05, immediateRender: false }, 55.22);
      tl.to("#blic", { opacity: 0, duration: 0.35 }, 55.28);
      // kraj
      tl.fromTo("#crno", { opacity: 0 }, { opacity: 1, duration: 0.9, immediateRender: false }, {{DUR}} - 0.95);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
