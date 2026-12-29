# 10 viral shortova (1080x1920) iz dugih videa "Srbija Nemanjića" i "Kako je Crna Gora preživela 500 godina"
# Struktura: hladan početak (najjača rečenica) + bljesak/udar -> priča -> kraj koji se vraća na početak (petlja)
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.expanduser("~/Animacije-videi/")
SRC = {"N": H + "nemanjici2/srbija_nemanjica_verzija_H4.mp4", "C": H + "cg_ist/crna_gora_500_godina_v3.mp4"}
SER = {"N": "SRBIJA NEMANJIĆA", "C": "CRNA GORA · 500 GODINA"}
Z = H + "shiratori/film6/assets/zvuk/"
OUT = os.path.expanduser("~/Animacije-videi/shorts10/"); os.makedirs(OUT, exist_ok=True)
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
YEL, WH, BK, RED = (255, 210, 31), (255, 255, 255), (0, 0, 0), (215, 30, 40)
SH = [
 ("N", "01_sava_kruna", ["KAKO JE SRBIJA", "DOBILA KRUNU?"], ["OD MONAHA", "DO KRALJA"], [(140.78, 143.54), (88.03, 97.23), (100.03, 102.75), (123.26, 140.74)]),
 ("N", "02_dusan_carstvo", ["NAJVEĆA SRBIJA", "U ISTORIJI"], ["OD DUNAVA", "DO GRČKE"], [(256.86, 262.86), (210.95, 256.78)]),
 ("N", "03_smrt_cara", ["JEDNA SMRT JE", "UNIŠTILA CARSTVO"], ["UMRO JE", "IZNENADA..."], [(269.89, 274.37), (263.33, 269.81), (274.41, 296.53)]),
 ("N", "04_marica_kosovo", ["2 BITKE KOJE SU", "SLOMILE SRBIJU"], ["205 GODINA", "I KRAJ"], [(311.04, 315.08), (297.00, 311.00), (328.99, 349.47)]),
 ("N", "05_pad_smedereva", ["POSLEDNJI DANI", "SRBIJE · 1459."], ["SRBIJA NESTAJE", "SA MAPE"], [(427.48, 430.32), (382.81, 393.37), (397.97, 427.44), (439.83, 441.75)]),
 ("C", "06_nikad_pokorena", ["ZAŠTO JE TURCI", "NIKAD NISU POKORILI?"], ["CARSTVO", "PROTIV PLANINE"], [(0.30, 22.14), (71.79, 75.55), (85.07, 95.31), (361.48, 366.56)]),
 ("C", "07_cetinje_gori", ["SPALILI SU IM", "PRESTONICU"], ["1714.", "CETINJE GORI"], [(121.86, 127.38), (100.50, 121.78), (127.42, 132.42)]),
 ("C", "08_kara_mahmud", ["PAŠA KOJI JE NAPAO", "CRNU GORU"], ["NIJE SE", "VRATIO ŽIV"], [(147.49, 151.13), (132.89, 147.45), (151.21, 158.25)]),
 ("C", "09_njegos_17", ["VLADAR SA", "17 GODINA"], ["IMAO JE", "SAMO 17"], [(185.79, 187.83), (180.55, 185.75), (187.91, 201.67)]),
 ("C", "10_skadar", ["OSVOJILI SKADAR", "PA GA VRATILI"], ["6 MESECI", "OPSADE"], [(294.63, 297.15), (274.11, 294.59), (297.23, 301.87)]),
]
def T(d, xy, s, n, fill, sw, maxw=1000):
    while d.textlength(s, font=F(n)) > maxw: n -= 2
    d.text(xy, s, font=F(n), fill=fill, stroke_width=sw, stroke_fill=BK, anchor="mm")
def overlays(k, name, title, hook):
    ov = Image.new("RGBA", (1080, 1920), 0); d = ImageDraw.Draw(ov)
    for y in range(470): d.line((0, y, 1080, y), fill=(6, 8, 12, 255 if y < 425 else int(255 * (470 - y) / 45)))
    for y in range(1300, 1920): d.line((0, y, 1080, y), fill=(6, 8, 12, min(255, int(255 * (y - 1300) / 32))))
    T(d, (540, 120), title[0], 92, WH, 9); T(d, (540, 245), title[1], 108, YEL, 10)
    w = d.textlength(SER[k], font=F(34)) + 70; d.rounded_rectangle((540 - w / 2, 340, 540 + w / 2, 396), 28, fill=RED); d.text((540, 368), SER[k], font=F(34), fill=WH, anchor="mm")
    T(d, (540, 1560), "GEO BALKAN", 70, WH, 6); d.text((540, 1640), "ceo video na kanalu ▶", font=F(38), fill=(205, 205, 210), anchor="mm")
    ov.save(OUT + f"ov_{name}.png")
    hk = Image.new("RGBA", (1080, 1920), 0); g = Image.new("RGBA", (1080, 1920), 0); gd = ImageDraw.Draw(g)
    gd.rectangle((0, 600, 1080, 1180), fill=(0, 0, 0, 150)); hk.alpha_composite(g.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(hk)
    T(d, (540, 800), hook[0], 150, WH, 14, 1010); T(d, (540, 990), hook[1], 160, YEL, 15, 1010)
    hk.save(OUT + f"hook_{name}.png")
def build(k, name, title, hook, R):
    overlays(k, name, title, hook)
    R = [(a - 0.06, b + 0.12) for a, b in R]; L = [b - a for a, b in R]; TAIL = 0.7; D = sum(L) + TAIL
    cuts = []; t = 0
    for l in L[:-1]: t += l; cuts.append(t)
    fc = []
    for i, (a, b) in enumerate(R):
        fc.append(f"[{i+4}:v]setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[{i+4}:a]asetpts=PTS-STARTPTS,afade=in:d=0.03,afade=out:st={b-a-0.09:.3f}:d=0.09[a{i}]")
    n = len(R); fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv0][ca0]")
    fc.append(f"[cv0]tpad=stop_mode=clone:stop_duration={TAIL}[cv]")
    fc.append("[cv]split=3[b][m][y]")
    fc.append("[b]scale=-2:1920,crop=1080:1920,boxblur=28:3,eq=brightness=-0.28[bg]")
    # blagi "zoom" kroz ceo short (1.00 -> 1.06) da slika nikad ne stoji
    fc.append(f"[m]crop=1030:841:445:100,scale=w='trunc(1080*(1+0.05*t/{D:.2f})/2)*2':h='trunc(882*(1+0.05*t/{D:.2f})/2)*2':eval=frame,crop=1080:882[mp]")
    fc.append("[y]crop=340:200:20:15,scale=272:160[yr]")
    fc.append("[1:v]format=rgba,fade=out:st=2.3:d=0.45:alpha=1[hk]")
    fl = ",".join(f"drawbox=x=0:y=0:w=1080:h=1920:color=white@0.55:t=fill:enable='between(t,{c:.2f},{c+0.07:.2f})'" for c in cuts)
    fc.append(f"[bg][mp]overlay=0:450[t1];[t1][0:v]overlay=0:0[t2];[t2][yr]overlay=24:1150[t3];[t3][hk]overlay=0:0:eof_action=pass[t4];"
              f"[t4]drawbox=x=0:y=1332:w=1080:h=14:color=black@0.6:t=fill,drawbox=x=0:y=1332:w='1080*t/{D:.2f}':h=12:color=0xFFD21F:t=fill" + ("," + fl if fl else "") +
              f",fade=in:st=0:d=0.25:color=white,fade=out:st={D-0.35:.2f}:d=0.35,format=yuv420p[v]")
    # zvučni efekti: udar na početku i posle hladnog početka, šuškanje (whoosh) na ostalim rezovima
    sfx = [(0.0, 2, 0.9)] + [(c - 0.15, 2 if i == 0 else 3, 0.8 if i == 0 else 0.55) for i, c in enumerate(cuts)]
    for j, (t0, inp, vol) in enumerate(sfx):
        ms = max(0, int(t0 * 1000)); fc.append(f"[{inp}:a]volume={vol},adelay={ms}|{ms}[s{j}]")
    fc.append(f"[ca0]apad=pad_dur={TAIL}[ca]")
    fc.append("[ca]" + "".join(f"[s{j}]" for j in range(len(sfx))) + f"amix=inputs={len(sfx)+1}:duration=first:normalize=0,afade=out:st={D-0.6:.2f}:d=0.6,alimiter=limit=0.95[a]")
    ins = sum([["-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", SRC[k]] for a, b in R], [])
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", OUT + f"ov_{name}.png", "-loop", "1", "-t", "2.8", "-i", OUT + f"hook_{name}.png",
           "-i", Z + "impact-bass-1.mp3", "-i", Z + "whoosh-short.mp3"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{D:.2f}",
           "-r", "30", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + f"short_{name}.mp4"]
    subprocess.run(cmd, check=True); print(name, round(D, 1), "s", flush=True)
sel = sys.argv[1:]
for s in SH:
    if not sel or s[1][:2] in sel: build(*s)
