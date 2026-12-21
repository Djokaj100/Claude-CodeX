#!/usr/bin/env python3
"""Pravi index.html (titlovi, nalepnice, zvuk) i assets/plan.js (kadrovi) iz naracije. Pokreni: python3 build.py"""
import json, re, html, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "glas2/reci.json")))
SCRIPT = open(os.path.join(HERE, "glas2/scenario.txt")).read()
DUR = 313.9

# --- rečenice -> reči ---
SENT = [s for s in re.split(r"(?<=[.?!])\s+", SCRIPT.replace("\n\n", " ")) if s.strip()]
sw, k = [], 0
for s in SENT:
    n = len(s.split()); sw.append(WORDS[k:k + n]); k += n
assert k == len(WORDS), (k, len(WORDS))
def sstart(i): return sw[i][0]["start"]
def clean(t): return re.sub(r"[^a-z0-9]", "", t.lower())
def wat(i, anchor):
    for w in sw[i]:
        if clean(w["text"]).startswith(anchor): return w["start"]
    raise SystemExit(f"nema '{anchor}' u recenici {i}: {SENT[i]}")

# --- plan kadrova: (prva recenica, [sabloni]) ---
PLAN = [
    (0, ["aerial"]), (1, ["bFace"]), (2, ["gate", "guardWalk"]), (3, ["lockPull"]), (4, ["cig"]),
    (5, ["map:m1907", "village@japans"]), (6, ["fatherDeath"]), (7, ["shack", "harbor@working", "docksSleep@sleeping"]),
    (8, ["burglarySneak", "burglaryFight@a", "fleeSnow@ended"]), (9, ["bFace2"]), (10, ["partner"]), (11, ["court"]), (12, ["lockClose"]),
    (13, ["corridor"]), (14, ["beat"]), (15, ["laborChop", "laborCollapse@until"]), (16, ["courtyard"]), (17, ["bFaceDim"]),
    (18, ["map:m1936", "aerialAomori@1936"]), (19, ["beat2"]), (20, ["cellWide", "lockClose@padlock"]), (21, ["bListen"]), (23, ["boots"]), (24, ["corridor"]),
    (25, ["lockPick", "lockPick2@until"]), (26, ["sprint"]), (27, ["cuffsB"]),
    (28, ["map:m1942", "aerialAkita@1942"]), (29, ["dGuard"]), (30, ["dStand"]), (31, ["dWall"]), (33, ["dWallUp"]), (35, ["dTilt"]), (36, ["dCold"]),
    (37, ["dClimbLow"]), (38, ["dClimb"]), (39, ["dSaw", "dSaw2"]), (40, ["rainTower"]), (41, ["dPush", "roofJump@pushed", "rainWalk@walked"]),
    (42, ["map:mTokyo", "doorKnock@he"]), (43, ["doorTalk", "hostFace@the"]), (44, ["doorFace"]), (45, ["hostFace"]), (46, ["hostCall"]), (47, ["bFaceDim"]),
    (48, ["map:mNorth"]), (49, ["train"]), (50, ["abashiriArrive"]), (51, ["buildCarry", "graves@hundreds", "roadCut@cutting"]), (52, ["aerial2"]), (53, ["cold"]),
    (54, ["spin"]), (55, ["cuffs2"]), (56, ["miso"]), (57, ["rust"]),
    (61, ["summer", "shoulder@he", "hatch@slid"]), (62, ["morningCuffs"]),
    (63, ["mountainWide"]), (64, ["mineEntrance", "forage@wild", "frog@frogs", "steal@vegetables"]), (65, ["campFace"]), (66, ["townLights"]), (67, ["fugWalk"]),
    (68, ["farm", "farm2@shiratori"]), (71, ["gavel", "courtSentence@sentence"]),
    (72, ["map:mSapporo", "gCeil@built"]), (73, ["gSix"]), (74, ["gCuffs"]), (75, ["gWindow"]), (76, ["gCeil2"]), (77, ["gKneel"]), (78, ["gBowl", "gDig2@a", "tunnel@crawled"]),
    (79, ["gFound", "gEmpty@empty"]), (80, ["tunnelExit", "exitSnow@four"]),
    (81, ["park"]), (82, ["copWalk", "copSit@down"]), (83, ["belt"]), (84, ["cigPack", "cigHand@offered"]), (85, ["fugFace"]), (86, ["fugFace2"]), (87, ["parkWide"]),
    (88, ["court2"]), (89, ["cold"]), (90, ["beat"]), (91, ["cuffs2"]), (92, ["table2"]),
    (93, ["map:mFuchu", "fuchu@near", "bMorningTalk@guards"]), (94, ["bMorningSit"]),
    (96, ["release", "daughter@and", "aerialQuiet@at"]), (98, ["museum"]), (99, ["spin"]),
    (100, ["aerialEnd"]), (101, ["cigEnd"]),
]
MAPS = {
    "m1907": {"to": "aomori", "title": "AOMORI · 1907", "kicker": "NORTHERN TIP OF HONSHU", "c0": [134, 37], "span0": 34, "span1": 4.5, "known": []},
    "m1936": {"to": "aomori", "title": "AOMORI · 1936", "kicker": "PRISON #1", "c0": [139, 39], "span0": 16, "span1": 4.5, "known": []},
    "m1942": {"from": "aomori", "to": "akita", "title": "AKITA · 1942", "kicker": "PRISON #2", "span1": 4.5, "known": ["aomori"]},
    "mTokyo": {"from": "akita", "to": "tokyo", "title": "TOKYO · 1942", "kicker": "3 MONTHS ON THE RUN", "span1": 4.5, "past": [["aomori", "akita"]], "known": ["aomori"]},
    "mNorth": {"from": "tokyo", "to": "abashiri", "title": "ABASHIRI · 1943", "kicker": "PRISON #3 · HOKKAIDO", "span1": 5.0, "past": [["aomori", "akita"], ["akita", "tokyo"]], "known": ["aomori", "akita"]},
    "mSapporo": {"from": "abashiri", "to": "sapporo", "title": "SAPPORO · 1947", "kicker": "PRISON #4", "span1": 4.5, "past": [["aomori", "akita"], ["akita", "tokyo"], ["tokyo", "abashiri"]], "known": ["aomori", "akita", "tokyo"]},
    "mFuchu": {"from": "sapporo", "to": "fuchu", "title": "FUCHU · TOKYO", "kicker": "THE LAST PRISON", "span1": 3.5, "past": [["aomori", "akita"], ["akita", "tokyo"], ["tokyo", "abashiri"], ["abashiri", "sapporo"]], "known": ["aomori", "akita", "abashiri"]},
}
shots, maps = [], []
for gi, (si, names) in enumerate(PLAN):
    t0 = 0.0 if gi == 0 else sstart(si) - 0.12
    t1 = DUR + 0.2 if gi + 1 == len(PLAN) else sstart(PLAN[gi + 1][0]) - 0.12
    anc = [n.split("@")[1] if "@" in n else None for n in names]; names = [n.split("@")[0] for n in names]
    if len(names) == 1: cuts = [t0, t1]
    else:
        last = PLAN[gi + 1][0] if gi + 1 < len(PLAN) else len(SENT)
        ws = [w for j in range(si, last) for w in sw[j]]
        cuts = [t0]; pos = 0
        for q in range(1, len(names)):
            if anc[q]:
                k2 = next(i for i in range(pos + 1, len(ws)) if clean(ws[i]["text"]).startswith(anc[q])); pos = k2
            else: pos = max(pos + 1, int(len(ws) * q / len(names)))
            cuts.append(ws[pos]["start"] - 0.06)
        cuts.append(t1)
    for q, nm in enumerate(names):
        if nm.startswith("map:"):
            k = nm[4:]; maps.append({"t0": round(cuts[q], 3), "t1": round(cuts[q + 1], 3), **MAPS[k]}); nm = "mapHold"
        shots.append([round(cuts[q], 3), round(cuts[q + 1], 3), nm])
# mape traju bar 2.8 s: produži unazad na račun prethodnog kadra
for i, sh in enumerate(shots):
    if sh[2] == "mapHold" and sh[1] - sh[0] < 2.8 and i > 0:
        need = 2.8 - (sh[1] - sh[0]); prev = shots[i - 1]; take = min(need, max(0, prev[1] - prev[0] - 1.1))
        prev[1] = round(prev[1] - take, 3); sh[0] = prev[1]
        need = 2.8 - (sh[1] - sh[0])
        if need > 0 and i + 1 < len(shots):
            nx = shots[i + 1]; take = min(need, max(0, nx[1] - nx[0] - 1.1)); sh[1] = round(sh[1] + take, 3); nx[0] = sh[1]
for m in maps:
    pass
mh = [sh for sh in shots if sh[2] == "mapHold"]
for m, sh in zip(maps, mh): m["t0"], m["t1"] = sh[0], sh[1]
open(os.path.join(HERE, "assets/plan.js"), "w").write("window.SHOT_PLAN = " + json.dumps(shots) + ";\n")
json.dump(shots, open(os.path.join(HERE, "plan.json"), "w"), indent=0)
short = [s for s in shots if s[1] - s[0] < 1.0]
if short: print("KRATKI KADROVI:", short)

KEY = {"abashiri", "aomori", "akita", "sapporo", "tokyo", "fuchu", "fingers", "wire", "lock", "padlock", "tin", "storm", "star",
       "cuffs", "miso", "salt", "shoulders", "hatch", "bowl", "cigarette", "policeman", "kind", "chains", "window", "thunder",
       "blackout", "1907", "1933", "1936", "1942", "1944", "1948", "1961", "1979", "four", "fifteen", "twenty", "mine", "farmer",
       "daughter", "free", "ceiling"}
groups, cur = [], []
for i, w in enumerate(WORDS):
    cur.append(w)
    nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    end_sent = w["text"][-1] in ".?!"; comma = w["text"][-1] in ",;:"
    gap = (nxt["start"] - w["end"]) if nxt else 9
    if end_sent or len(cur) >= 6 or (comma and len(cur) >= 3) or gap >= 0.35 or not nxt:
        groups.append(cur); cur = []
def keyword(t): return clean(t) in KEY
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    s = max(0.05, g[0]["start"] - 0.04)
    nxt_s = groups[gi + 1][0]["start"] - 0.04 if gi + 1 < len(groups) else DUR
    e = min(nxt_s, g[-1]["end"] + 0.6)
    spans = []
    for w in g:
        kk = keyword(w["text"])
        spans.append(f'<span id="{w["id"]}" class="{"w key" if kk else "w"}">{html.escape(w["text"])}</span>')
        cap_js.append(f'cw("#{w["id"]}",{w["start"]:.3f},{w["end"]:.3f},{1 if kk else 0});')
    cap_html.append(f'<div id="g{gi}" class="grp">{" ".join(spans)}</div>')
    cap_js.append(f'cg("#g{gi}",{s:.3f},{e:.3f});')

P = [(2, "ever", 2.0, "0 ESCAPES"), (5, "1907", 1.6, "1907"), (8, "1933", 1.6, "1933"), (12, "life", 1.6, "LIFE SENTENCE"),
     (18, "1936", 1.25, "1936"), (24, "gap", 2.9, "THE GAP · BEFORE SUNRISE"), (25, "gave", 1.2, "UNLOCKED"),
     (26, "three", 1.4, "3 DAYS FREE"), (28, "1942", 1.3, "1942"), (30, "smooth", 1.5, "SMOOTH METAL WALLS"),
     (35, "tiny", 1.9, "1 TINY WINDOW"), (38, "inch", 2.0, "INCH BY INCH"), (39, "tin", 2.6, "A STRIP OF TIN"),
     (42, "tokyo", 1.6, "TOKYO"), (46, "police", 1.6, "TURNED IN"), (53, "twenty", 2.0, "−20 °C"),
     (54, "star", 3.0, "5 WINGS · 1 TOWER"), (55, "bolted", 1.2, "BOLTED SHUT"), (56, "every", 3.0, "EVERY DAY"),
     (57, "salt", 1.8, "SALT VS IRON"), (60, "months", 1.0, "FOR MONTHS"), (61, "august", 2.6, "AUGUST 1944"),
     (61, "smaller", 2.2, "SMALLER THAN HIS HEAD"), (62, "cuffs", 1.5, "ONLY THE CUFFS"), (63, "two", 1.8, "2 YEARS ALONE"),
     (71, "sentence", 1.4, "DEATH SENTENCE"), (72, "armored", 1.4, "ARMORED CEILING"), (73, "six", 1.2, "6 GUARDS"),
     (78, "bowl", 1.6, "A FOOD BOWL"), (80, "four", 1.7, "ESCAPE #4"), (81, "1948", 2.0, "1948"), (85, "fifteen", 2.1, "15 YEARS"),
     (92, "twenty", 2.0, "20 YEARS"), (96, "1961", 2.0, "FREE · 1961"), (97, "1979", 2.2, "1907 – 1979")]
PILLS = [(round(wat(i, a), 3), d, t, 440 if t == "DEATH SENTENCE" else 800) for (i, a, d, t) in P]
C = [(2, "ABASHIRI", "HOKKAIDO · THE FAR NORTH", 2.6), (49, "ABASHIRI", "HOKKAIDO · 1943", 2.3), (81, "SAPPORO", "A PARK · WINTER", 2.0)]
CARDS = [(round(sstart(i) + 0.05, 3), d, t, sub) for (i, t, sub, d) in C]
def shot_t(name, frac):
    return [round(s[0] + frac * (s[1] - s[0]), 3) for s in shots if s[2] == name]
THUNDER = shot_t("rainTower", 0.84)
SFX = []
for i, c in enumerate(CARDS):
    SFX.append((f"s_loc{i}", "whoosh-cinematic.mp3" if i % 2 == 0 else "whoosh.mp3", c[0] - 0.2, 2.4 if i % 2 == 0 else 0.57, 0.32 if i % 2 == 0 else 0.5, 0))
SFX += [("s_cuff1", "click-soft.mp3", wat(27, "chains"), 0.36, 0.9, 0),
        ("s_cuff2", "click-soft.mp3", wat(55, "bolted"), 0.36, 0.7, 0), ("s_burst1", "whoosh-short.mp3", sstart(1) - 0.05, 0.57, 0.7, 0),
        ("s_burst2", "whoosh-short.mp3", wat(61, "slid"), 0.57, 0.7, 0), ("s_hit1", "impact-bass-1.mp3", sstart(71), 2.1, 0.5, 0),
        ("s_riser", "riser.mp3", sstart(84) - 1.0, 9.9, 0.25, 0), ("s_hit", "impact-bass-1.mp3", wat(101, "did"), 2.1, 0.8, 0)]
SFX += [(f"s_th{i}", "whoosh-cinematic.mp3", t - 0.07, 3.2, 0.55, 0) for i, t in enumerate(THUNDER)]
HITS = {"beat": [0.4], "beat2": [0.3, 0.68], "burglaryFight": [0.42]}
for nm, fr in HITS.items():
    for f in fr:
        for j, tt in enumerate(shot_t(nm, f)): SFX.append((f"s_p{nm}{j}{int(f*100)}", "punch.wav", tt - 0.01, 0.35, 0.85, 0))
for j, tt in enumerate(shot_t("gavel", 0.62)): SFX.append((f"s_gav{j}", "gavel_echo.wav", tt - 0.01, 2.2, 1.0, 0)); SFX.append((f"s_gavb{j}", "impact-bass-1.mp3", tt, 2.1, 1.0, 0))
for j, tt in enumerate(shot_t("courtSentence", 0.0)): SFX.append((f"s_heart{j}", "heart.wav", tt + 0.05, 1.6, 1.0, 0))
for j, tt in enumerate(shot_t("shoulder", 0.55)): SFX.append((f"s_cr{j}", "crack.wav", tt, 0.25, 0.9, 0))
for j, tt in enumerate(shot_t("lockPick2", 0.55)): SFX.append((f"s_lk{j}", "click.mp3", tt, 0.36, 0.9, 0))
for j, tt in enumerate(shot_t("dPush", 0.34)): SFX.append((f"s_th2{j}", "whoosh-cinematic.mp3", tt - 0.05, 3.2, 0.5, 0))
for j, m in enumerate(maps): SFX.append((f"s_map{j}", "whoosh-cinematic.mp3", m["t0"] - 0.25, 2.4, 0.35, 0)); SFX.append((f"s_mpop{j}", "pop.mp3", m["t0"] + (0.45 if "from" in m else 0.25) * (m["t1"] - m["t0"]), 0.7, 0.4, 0))
SFX += [(f"s_pop{i}", "pop.mp3", p[0] + 0.033, 0.7, 0.32, 0) for i, p in enumerate(PILLS)]
SFX = [(a, b, round(c, 3), d, e, f) for (a, b, c, d, e, f) in SFX]
json.dump({"sfx": SFX, "dur": DUR}, open(os.path.join(HERE, "sfx.json"), "w"))

pill_html, pill_js = [], []
for i, (s, d, t, y) in enumerate(PILLS):
    dz = t == "DEATH SENTENCE"
    pill_html.append(f'<div id="p{i}" class="clip pillwrap" data-start="{s}" data-duration="{d}" data-track-index="4" style="top:{y}px"><span class="pill{" death" if dz else ""}">{html.escape(t)}</span></div>')
    pill_js.append(f'pop("#p{i} .pill",{s},{d});' + (f'tl.fromTo("#p{i} .pill",{{x:-9,rotation:-1.2}},{{x:9,rotation:1.2,duration:0.045,repeat:{int((d-0.5)/0.045)},yoyo:true,ease:"none",immediateRender:false}},{s+0.3});' if dz else ''))
card_html, card_js = [], []
for i, (s, d, t, sub) in enumerate(CARDS):
    card_html.append(f'<div id="c{i}" class="clip cardwrap" data-start="{s}" data-duration="{d}" data-track-index="5"><div class="card"><div class="ct">{html.escape(t)}</div><div class="cs">{html.escape(sub)}</div></div></div>')
    card_js.append(f'card("#c{i} .card",{s},{d});')
sfx_html = [f'<audio id="{i}" src="assets/zvuk/{f}" data-start="{s}" data-duration="{d}" data-volume="{v}" data-media-start="{ms}" data-track-index="12"></audio>' for (i, f, s, d, v, ms) in SFX]
L0, L1, F1 = round(sstart(56), 3), round(sstart(62), 3), round(sstart(63), 3)
looks_js = f'''
      tl.fromTo("#sepia-sat", {{ opacity: 0 }}, {{ opacity: 0.55, duration: 0.35, immediateRender: false }}, {L0});
      tl.fromTo("#sepia-ton", {{ opacity: 0 }}, {{ opacity: 0.35, duration: 0.35, immediateRender: false }}, {L0});
      tl.to(["#sepia-sat", "#sepia-ton"], {{ opacity: 0, duration: 0.3 }}, {L1 - 0.2});
      tl.fromTo("#legenda span", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {L0 + 0.06});
      tl.fromTo("#cinjenice span", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, {L1 + 0.04});'''
for t in shot_t("gavel", 0.62):
    looks_js += f'''
      tl.fromTo("#blic", {{ opacity: 0 }}, {{ opacity: 0.85, duration: 0.03, immediateRender: false }}, {t});
      tl.to("#blic", {{ opacity: 0, duration: 0.28 }}, {t + 0.04});'''
for t in THUNDER:
    looks_js += f'''
      tl.fromTo("#blic", {{ opacity: 0 }}, {{ opacity: 0.6, duration: 0.05, immediateRender: false }}, {t});
      tl.to("#blic", {{ opacity: 0, duration: 0.35 }}, {t + 0.06});'''
tags = (f'<div id="legenda" class="clip tag" data-start="{L0}" data-duration="{round(L1 - L0, 3)}" data-track-index="6"><span>THE LEGEND</span></div>\n      '
        f'<div id="cinjenice" class="clip tag" data-start="{L1}" data-duration="{round(F1 - L1, 3)}" data-track-index="6"><span>THE FACTS</span></div>')
tpl = open(os.path.join(HERE, "index.tpl")).read()
out = (tpl.replace("{{DUR}}", str(DUR)).replace("{{TAGS}}", tags).replace("{{LOOKSJS}}", looks_js)
       .replace("{{CAPTIONS}}", "\n        ".join(cap_html)).replace("{{PILLS}}", "\n      ".join(pill_html))
       .replace("{{CARDS}}", "\n      ".join(card_html)).replace("{{SFX}}", "\n      ".join(sfx_html))
       .replace("{{MAPJS}}", "window.MAP_PLAN = " + json.dumps(maps) + ";").replace("{{CAPJS}}", "\n      ".join(cap_js)).replace("{{PILLJS}}", "\n      ".join(pill_js + card_js)))
open(os.path.join(HERE, "index.html"), "w").write(out)
print("kadrova:", len(shots), "titlova:", len(groups), "nalepnica:", len(PILLS), "zvukova:", len(SFX), "grom:", THUNDER)
