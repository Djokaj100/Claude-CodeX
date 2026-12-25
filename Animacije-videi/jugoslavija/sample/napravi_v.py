# Pravi build_v.py (vertikalno 1080x1920) i miks_v.py iz horizontalne verzije build.py / miks.py
import os
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
s = open("build.py").read()
def R(a, b, n=1):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, n)
R('GL = "glas_b"', 'GL = "glas_b"; WW, HH = 1080, 1920')
R('FULL = [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), (max(ys) - min(ys)) * 16 / 9) * 1.08]',
  'FULL = [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) * 1.06]; FULL[1] -= (1190 - 960) * FULL[2] / 1080')
R('''POL = [("fica", "FIĆA · 1955.", 30, -17, -7, 21, wt("k3", "Fića")), ("stojadin", "STOJADIN · 1971.", 52, -1, 5, 21, wt("k3", "Stojadin")),
       ("jugo", "JUGO · 1980.", 33, 17, -3, 25, wt("k3", "Jugo"))]
JG = [PC[0] + 33, PC[1] + 17]''', '''POL = [("fica", "FIĆA · 1955.", -26, 29, -6, 21, wt("k3", "Fića")), ("stojadin", "STOJADIN · 1971.", 0, 36, 4, 21, wt("k3", "Stojadin")),
       ("jugo", "JUGO · 1980.", 26, 30, -3, 22, wt("k3", "Jugo"))]
JG = [PC[0] + 26, PC[1] + 30]''')
i = s.index('CAM = ['); j = s.index('EV = {')
s = s[:i] + '''CAM = [[0, FULL[0], FULL[1], FULL[2] * 1.02], [wt("k1", "Spustimo") - 0.15, FULL[0], FULL[1] - 200, FULL[2] * 0.9],
       [V["k2"] - 0.25, KG["px"][0], KG["px"][1] + 60, 900], [V["k2"] + 1.2, PC[0], PC[1] + 7, 80],
       [POL[0][6] - 0.3, PC[0], PC[1] + 7, 78], [T_IN, PC[0], PC[1] + 7.5, 76], [T_OVL, JG[0], JG[1] - 1, 23.5],
       [T_OUT, JG[0], JG[1] - 1, 23.5], [T_BACK, PC[0], PC[1] + 8, 78], [T_BACK + 1.1, PC[0], PC[1] + 7, 86],
       [V["k7"] + 2.6, KG["px"][0], KG["px"][1] + 60, 900], [V["k7"] + 4.6, FULL[0], FULL[1], FULL[2] * 0.98], [DUR, FULL[0], FULL[1], FULL[2] * 0.96]]
''' + s[j:]
R('xp = lambda y: 160 + (y - Y0) / (Y1 - Y0) * 1600', 'XL, XW = 70, 940; xp = lambda y: XL + (y - Y0) / (Y1 - Y0) * XW')
R('''f'<div class="ms {c}" id="m{i}"''', '''f'<div class="ms {c} {"u" if i % 2 == 0 else "d"}" id="m{i}"''')
R('scaleX:{(xp(y) - 160) / 1600:.4f}', 'scaleX:{(xp(y) - XL) / XW:.4f}')
R('"T_IN": T_IN, "T_OVL"', '"T_IN": T_IN, "W": WW, "H": HH, "T_OVL"')
R('content="width=1920, height=1080"', 'content="width=1080, height=1920"')
R('data-width="1920" data-height="1080"', 'data-width="1080" data-height="1920"')
R('<canvas id="mapa" class="clip" width="1920" height="1080"', '<canvas id="mapa" class="clip" width="1080" height="1920"')
R('FABRIKE <b>JUGOSLAVIJE</b><div>', 'FABRIKE<br><b>JUGOSLAVIJE</b><div>')
VCSS = '''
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
'''
R('</style></head><body>', VCSS + '</style></head><body>')
R('<div id="tags" class="clip"', '<div id="tgr" class="clip" data-start="0" data-duration="{DUR}" data-track-index="14"></div>\n  <div id="tags" class="clip"')
R('window.__timelines = window.__timelines', 'tl.set("#tgr",{{opacity:1}},0); tl.to("#tgr",{{opacity:0,duration:0.6}},{V["k2"] - 0.7:.3f}); tl.to("#tgr",{{opacity:1,duration:0.8}},{V["k7"] + 3.4:.3f});\nwindow.__timelines = window.__timelines')
R('data-fps="30"', 'data-fps="60"')
R('open("video/index.html", "w")', 'open("video_v/index.html", "w")')
R('open("vreme.json", "w")', 'open("vreme_v.json", "w")')
open("build_v.py", "w").write(s)
m = open("miks.py").read()
open("miks_v.py", "w").write(m.replace("vreme.json", "vreme_v.json").replace("final.wav", "final_v.wav").replace("video/assets/final.mp3", "video_v/assets/final.mp3"))
print("ok")
