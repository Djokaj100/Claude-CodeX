# Spaja v2 video sa novim delovima (delovi3) i zvukom miks/final2.wav -> shiratori_v3_1080p.mp4 (segment po segment, malo memorije)
import json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
J = json.load(open("ispravke/v2/jobs.json"))
pieces = sorted([(a, b, f"delovi3/part-{k}-{j}.mp4") for k, rs in enumerate(J, 1) for j, (a, b) in enumerate(rs, 1)])
base, N = "delovi2/video.mp4", 9417
segs, cur = [], 0
for a, b, f in pieces:
    if a > cur: segs.append((base, cur, a))
    segs.append((f, 0, b - a)); cur = b
if cur < N: segs.append((base, cur, N))
os.makedirs("seg3", exist_ok=True)
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-video_track_timescale", "15360", "-an"]
def enc(i):
    f, a, b = segs[i]; out = f"seg3/s{i:03d}.mp4"
    ss = ["-ss", f"{a / 30 - 1:.4f}"] if a > 60 else []
    off = (a - (a - 30) if a > 60 else a)  # frame offset unutar dekodovanog toka
    st = 30 if a > 60 else a
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-threads", "2", *ss, "-i", f, "-vf", f"trim=start_frame={st}:end_frame={st + b - a},setpts=PTS-STARTPTS", *X264, out], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    assert n == b - a, (i, f, a, b, n); return out
with ThreadPoolExecutor(2) as ex: outs = list(ex.map(enc, range(len(segs))))
open("seg3/list.txt", "w").write("".join(f"file '{os.path.basename(o)}'\n" for o in outs))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "seg3/list.txt", "-i", "miks/final2.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", "shiratori_v3_1080p.mp4"], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", "shiratori_v3_1080p.mp4"], capture_output=True, text=True).stdout)
