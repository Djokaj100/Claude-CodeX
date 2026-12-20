#!/usr/bin/env python3
"""Pravi index.html iz reci.json (titlovi), liste nalepnica i zvuka. Pokreni: python3 build.py"""
import json, re, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = [w for w in json.load(open(os.path.expanduser("~/Animacije-videi/shiratori/glas/reci.json"))) if w["start"] < 21.4]
DUR = 21.6

KEY = {"abashiri", "aomori", "akita", "sapporo", "fingers", "wire", "lock", "tin", "storm", "star", "cuffs",
       "miso", "salt", "shoulders", "hatch", "bowl", "cigarette", "policeman", "kind", "chains", "window",
       "thunder", "blackout", "1936", "1942", "1944", "1948", "four", "fifteen"}

# --- grupe titlova ---
groups, cur = [], []
for i, w in enumerate(WORDS):
    cur.append(w)
    nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    end_sent = w["text"][-1] in ".?!"
    comma = w["text"][-1] in ",;:"
    gap = (nxt["start"] - w["end"]) if nxt else 9
    if end_sent or len(cur) >= 6 or (comma and len(cur) >= 3) or gap >= 0.35 or not nxt:
        groups.append(cur); cur = []

def keyword(t):
    return re.sub(r"[^a-z0-9]", "", t.lower()) in KEY

cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    s = max(0.05, g[0]["start"] - 0.04)
    nxt_s = groups[gi + 1][0]["start"] - 0.04 if gi + 1 < len(groups) else DUR
    e = min(nxt_s, g[-1]["end"] + 0.6)
    spans = []
    for w in g:
        cls = "w key" if keyword(w["text"]) else "w"
        spans.append(f'<span id="{w["id"]}" class="{cls}">{html.escape(w["text"])}</span>')
        cap_js.append(f'cw("#{w["id"]}",{w["start"]:.3f},{w["end"]:.3f},{1 if keyword(w["text"]) else 0});')
    cap_html.append(f'<div id="g{gi}" class="grp">{" ".join(spans)}</div>')
    cap_js.append(f'cg("#g{gi}",{s:.3f},{e:.3f});')

# --- nalepnice (pilule) [start, trajanje, tekst, y] ---
PILLS = [
    (7.9, 2.0, "0 ESCAPES", 790), (15.22, 1.25, "1936", 800), (24.8, 2.9, "THE GAP · BEFORE SUNRISE", 800),
    (30.62, 1.15, "UNLOCKED", 760), (32.06, 1.35, "3 DAYS FREE", 780), (35.96, 1.3, "1942", 800),
    (39.2, 1.45, "SMOOTH METAL WALLS", 800), (42.14, 1.85, "1 TINY WINDOW", 820), (47.76, 1.98, "INCH BY INCH", 800),
    (50.06, 2.6, "A STRIP OF TIN", 820), (62.46, 3.0, "5 WINGS · 1 TOWER", 800), (66.3, 1.2, "BOLTED SHUT", 780),
    (67.78, 3.4, "EVERY DAY", 800), (71.34, 2.0, "SALT VS IRON", 800), (74.26, 1.0, "FOR MONTHS", 800),
    (75.74, 2.95, "AUGUST 1944", 800), (81.94, 2.35, "SMALLER THAN HIS HEAD", 800), (85.4, 1.5, "ONLY THE CUFFS", 800),
    (86.92, 1.85, "2 YEARS ALONE", 800), (90.84, 1.3, "DEATH SENTENCE", 800), (93.76, 1.05, "ARMORED CEILING", 820),
    (97.2, 1.5, "A FOOD BOWL", 820), (98.8, 1.75, "ESCAPE #4", 840), (101.98, 2.1, "1948", 800),
    (114.3, 2.1, "15 YEARS", 800),
]
# --- kartice lokacija [start, trajanje, naslov, podnaslov] ---
CARDS = [(4.95, 2.6, "ABASHIRI", "HOKKAIDO · THE FAR NORTH"), (14.7, 1.7, "AOMORI", "NORTHERN JAPAN"),
         (35.5, 1.7, "AKITA", "PRISON · 1942"), (59.55, 2.3, "ABASHIRI", "HOKKAIDO · 1943"),
         (92.2, 2.5, "SAPPORO", "PRISON · 1947"), (100.6, 2.0, "SAPPORO", "A PARK · WINTER")]
# --- zvuk [id, fajl, start, trajanje, jacina, media_start] ---
SFX = [
    ("s_burst1", "whoosh-short.mp3", 3.42, 0.57, 0.7, 0), ("s_loc1", "whoosh-cinematic.mp3", 4.7, 2.4, 0.35, 0.0),
    ("s_loc2", "whoosh.mp3", 14.6, 0.57, 0.55, 0), ("s_lock", "click.mp3", 30.64, 0.36, 0.9, 0),
    ("s_cuff1", "click-soft.mp3", 33.78, 0.36, 0.9, 0), ("s_loc3", "whoosh-cinematic.mp3", 35.3, 2.4, 0.3, 0.0),
    ("s_thunder", "whoosh-cinematic.mp3", 55.15, 3.2, 0.55, 0.0), ("s_loc4", "whoosh.mp3", 58.2, 0.57, 0.5, 0),
    ("s_cuff2", "click-soft.mp3", 66.35, 0.36, 0.7, 0), ("s_burst2", "whoosh-short.mp3", 81.7, 0.57, 0.7, 0),
    ("s_loc5", "whoosh-cinematic.mp3", 92.0, 2.4, 0.3, 0.0), ("s_loc6", "whoosh.mp3", 100.5, 0.57, 0.45, 0),
    ("s_riser", "riser.mp3", 112.3, 9.9, 0.28, 0.0), ("s_hit", "impact-bass-1.mp3", 122.34, 2.1, 0.8, 0),
]
PILLS = [p for p in PILLS if p[0] < DUR]; CARDS = [c for c in CARDS if c[0] < DUR]; SFX = [s for s in SFX if s[2] < DUR]
pops = [(f"s_pop{i}", "pop.mp3", p[0] + 0.033, 0.7, 0.32, 0) for i, p in enumerate(PILLS)]
SFX += pops

pill_html, pill_js = [], []
for i, (s, d, t, y) in enumerate(PILLS):
    pill_html.append(f'<div id="p{i}" class="clip pillwrap" data-start="{s}" data-duration="{d}" data-track-index="4" style="top:{y}px"><span class="pill">{html.escape(t)}</span></div>')
    pill_js.append(f'pop("#p{i} .pill",{s},{d});')
card_html, card_js = [], []
for i, (s, d, t, sub) in enumerate(CARDS):
    card_html.append(f'<div id="c{i}" class="clip cardwrap" data-start="{s}" data-duration="{d}" data-track-index="5"><div class="card"><div class="ct">{html.escape(t)}</div><div class="cs">{html.escape(sub)}</div></div></div>')
    card_js.append(f'card("#c{i} .card",{s},{d});')
sfx_html = []
for (i, f, s, d, v, ms) in SFX:
    sfx_html.append(f'<audio id="{i}" src="assets/zvuk/{f}" data-start="{s}" data-duration="{d}" data-volume="{v}" data-media-start="{ms}" data-track-index="12"></audio>')

tpl = open(os.path.join(HERE, "index.tpl")).read()
out = (tpl.replace("{{DUR}}", str(DUR))
       .replace("{{CAPTIONS}}", "\n        ".join(cap_html))
       .replace("{{PILLS}}", "\n      ".join(pill_html))
       .replace("{{CARDS}}", "\n      ".join(card_html))
       .replace("{{SFX}}", "\n      ".join(sfx_html))
       .replace("{{CAPJS}}", "\n      ".join(cap_js))
       .replace("{{PILLJS}}", "\n      ".join(pill_js + card_js)))
open(os.path.join(HERE, "index.html"), "w").write(out)
print("grupa titlova:", len(groups), "nalepnica:", len(PILLS), "zvukova:", len(SFX))
