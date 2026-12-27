# 3 shorta 1080x1920 iz verzije H3
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", n)
SRC = "srbija_nemanjica_verzija_H3.mp4"
SH = [("1_dusan_carstvo", 210.6, 262.98, ["KAKO JE SRBIJA", "POSTALA CARSTVO?"]),
      ("2_marica_kosovo", 296.65, 357.83, ["KAKO SU TURCI", "SLOMILI SRBIJU?"]),
      ("3_kraj_srbije", 408.69, 450.5, ["KAKO JE SRBIJA", "NESTALA 1459?"])]
YEL, WH, BK = (255, 210, 31), (255, 255, 255), (0, 0, 0)
for name, a, b, title in SH:
    ov = Image.new("RGBA", (1080, 1920), 0); d = ImageDraw.Draw(ov)
    for y in range(420): d.line((0, y, 1080, y), fill=(6, 8, 12, 255 if y < 360 else int(255 * (420 - y) / 60)))
    for y in range(1640, 1920): d.line((0, y, 1080, y), fill=(6, 8, 12, min(255, int(255 * (y - 1640) / 50))))
    d.text((540, 95), title[0], font=F(92), fill=WH, stroke_width=9, stroke_fill=BK, anchor="mm")
    d.text((540, 215), title[1], font=F(104), fill=YEL, stroke_width=10, stroke_fill=BK, anchor="mm")
    d.rounded_rectangle((340, 300, 740, 356), 28, fill=(200, 30, 45)); d.text((540, 329), "SRBIJA NEMANJIĆA", font=F(34), fill=WH, anchor="mm")
    d.text((540, 1760), "GEO BALKAN", font=F(58), fill=WH, stroke_width=6, stroke_fill=BK, anchor="mm")
    d.text((540, 1830), "ceo video na kanalu", font=F(36), fill=(200, 200, 205), anchor="mm")
    ov.save(f"shorts/ov_{name}.png")
    D = b - a
    fc = ("[0:v]split=3[b][m][y];"
          "[b]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
          "[m]crop=810:960:555:120,scale=1080:1280:flags=lanczos[mp];"
          "[y]crop=340:230:20:15,scale=255:172[yr];"
          "[bg][mp]overlay=0:400[t1];[t1][1:v]overlay=0:0[t2];[t2][yr]overlay=20:1450,"
          f"fade=in:st=0:d=0.3:color=white,fade=out:st={D-0.5:.2f}:d=0.5,format=yuv420p[v];"
          f"[0:a]afade=in:st=0:d=0.15,afade=out:st={D-0.6:.2f}:d=0.6[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", f"{D:.2f}", "-i", SRC, "-i", f"shorts/ov_{name}.png",
        "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"shorts/short_{name}.mp4"], check=True)
    print(name, round(D, 1), "s")
