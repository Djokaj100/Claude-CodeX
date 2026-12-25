# Ilustracije proizvoda (SVG, ravni stil sa senkama) i spisak: brend -> [(reč okidač, vrsta, boja, natpis)]
import html
def _g(id_, a, b): return f'<linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient>'
def _gv(id_, a, b): return f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def _t(x, y, s, txt, fill="#fff", w=800, rot=0, fam="Open Sans"):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{w}" font-size="{s}" fill="{fill}" text-anchor="middle" dominant-baseline="middle"{tr}>{html.escape(txt)}</text>'
def _fit(txt, base, maxw):  # veličina fonta da natpis stane
    return min(base, maxw / max(1, len(txt)) * 1.55)

def svg(kind, c, label, uid):
    c2 = c[1] if isinstance(c, (list, tuple)) else "#ffffff"; c = c[0] if isinstance(c, (list, tuple)) else c
    L = label; d = ""; W, H = 200, 240
    if kind == "box":  # kutija u perspektivi
        d = (f'<defs>{_gv("f"+uid, c, _dk(c))}</defs><path d="M30 60 L150 40 L180 60 L180 210 L60 230 L30 210 Z" fill="{_dk(c, .55)}"/>'
             f'<path d="M30 60 L150 40 L180 60 L60 80 Z" fill="{_lt(c)}"/><path d="M30 60 L60 80 L60 230 L30 210 Z" fill="{_dk(c, .7)}"/>'
             f'<path d="M60 80 L180 60 L180 210 L60 230 Z" fill="url(#f{uid})"/>'
             f'<path d="M60 128 L180 108 L180 150 L60 170 Z" fill="{c2}" opacity=".95"/>' + _t(120, 139, _fit(L, 26, 110), L, _ct(c2), rot=-9.5))
    elif kind == "bar":  # čokoladica / štanglica
        d = (f'<defs>{_gv("f"+uid, _lt(c), c)}</defs><g transform="rotate(-14 100 120)"><rect x="10" y="88" width="180" height="70" rx="10" fill="url(#f{uid})"/>'
             f'<path d="M10 98 l-8 6 v42 l8 6 z M190 98 l8 6 v42 l-8 6 z" fill="{_dk(c, .7)}"/><rect x="40" y="104" width="120" height="38" rx="19" fill="{c2}"/>' + _t(100, 124, _fit(L, 24, 110), L, _ct(c2)) + "</g>")
    elif kind == "bag":  # kesica (čips, začin)
        d = (f'<defs>{_g("f"+uid, _dk(c, .85), _lt(c))}</defs><path d="M45 40 Q100 30 155 40 L165 60 Q170 140 160 205 L165 222 Q100 232 35 222 L40 205 Q30 140 35 60 Z" fill="url(#f{uid})"/>'
             f'<path d="M45 40 Q100 30 155 40 L157 52 Q100 44 43 52 Z M40 210 Q100 220 160 210 L163 222 Q100 232 37 222 Z" fill="{_dk(c, .6)}"/>'
             f'<ellipse cx="100" cy="128" rx="56" ry="30" fill="{c2}"/>' + _t(100, 129, _fit(L, 28, 104), L, _ct(c2)))
    elif kind == "tin":  # konzerva paštete
        d = (f'<defs>{_g("f"+uid, _dk(c, .8), _lt(c))}</defs><ellipse cx="100" cy="170" rx="80" ry="26" fill="{_dk(c, .5)}"/><rect x="20" y="110" width="160" height="60" fill="url(#f{uid})"/>'
             f'<ellipse cx="100" cy="110" rx="80" ry="26" fill="#d9dde2"/><ellipse cx="100" cy="110" rx="62" ry="18" fill="#b9bfc6"/><rect x="76" y="94" width="48" height="10" rx="5" fill="#eef0f2"/>' + _t(100, 146, _fit(L, 30, 140), L, c2))
    elif kind in ("beer", "water", "wine", "liq"):
        if kind == "beer": body = "M84 30 h32 v40 q0 22 22 44 v100 q0 14 -14 14 h-48 q-14 0 -14 -14 v-100 q22 -22 22 -44 z"
        elif kind == "water": body = "M86 26 h28 v22 q34 18 34 52 v112 q0 16 -16 16 h-64 q-16 0 -16 -16 v-112 q0 -34 34 -52 z"
        elif kind == "wine": body = "M88 18 h24 v62 q26 16 26 44 v96 q0 12 -12 12 h-52 q-12 0 -12 -12 v-96 q0 -28 26 -44 z"
        else: body = "M90 26 h20 v34 q40 30 40 78 v76 q0 14 -14 14 h-72 q-14 0 -14 -14 v-76 q0 -48 40 -78 z"
        cap = {"beer": "#c9a227", "water": "#e6e9ee", "wine": "#5a0f1e", "liq": "#e8c96a"}[kind]
        lab_y = {"beer": 158, "water": 160, "wine": 162, "liq": 170}[kind]
        d = (f'<defs>{_g("f"+uid, _dk(c, .7), _lt(c))}<clipPath id="k{uid}"><path d="{body}"/></clipPath></defs><path d="{body}" fill="url(#f{uid})"/>'
             f'<rect x="{80 if kind != "liq" else 86}" y="{20 if kind == "wine" else 24}" width="{40 if kind != "liq" else 28}" height="16" rx="4" fill="{cap}"/>'
             f'<g clip-path="url(#k{uid})"><rect x="40" y="{lab_y - 30}" width="120" height="60" fill="{c2}"/><rect x="40" y="{lab_y - 30}" width="120" height="4" fill="{_dk(c2, .7)}"/>'
             f'<rect x="64" y="40" width="10" height="190" fill="#fff" opacity=".18"/></g>' + _t(100, lab_y + 1, _fit(L, 24, 100), L, _ct(c2)))
        if kind == "water" and "Radenska" in L:
            d += "".join(f'<path transform="translate({x} 108) scale(.5)" d="M0 8 C0 -4 16 -4 16 8 C16 -4 32 -4 32 8 C32 20 16 28 16 34 C16 28 0 20 0 8Z" fill="#e3262f"/>' for x in (68, 92, 116))
        if kind == "water" and "Knjaz" in L:
            d += '<path d="M84 112 l6 -14 l10 10 l10 -10 l6 14 z" fill="#d4af37"/>'
    elif kind == "pills":  # kutija lekova + blister
        d = (f'<rect x="28" y="70" width="128" height="150" rx="8" fill="#f4f6f8"/><rect x="28" y="70" width="128" height="40" rx="8" fill="{c}"/><rect x="28" y="100" width="128" height="10" fill="{c}"/>'
             + _t(92, 92, _fit(L, 24, 116), L, "#fff") + f'<rect x="44" y="130" width="96" height="8" rx="4" fill="#c9d0d8"/><rect x="44" y="148" width="70" height="8" rx="4" fill="#c9d0d8"/>'
             f'<g transform="rotate(14 150 180)"><rect x="110" y="120" width="76" height="110" rx="8" fill="#cfd6de" stroke="#aeb7c1" stroke-width="2"/>'
             + "".join(f'<ellipse cx="{130 + 36 * (i % 2)}" cy="{142 + 28 * (i // 2)}" rx="11" ry="8" fill="#fff" stroke="#9aa4af"/>' for i in range(6)) + "</g>")
    elif kind == "tub":  # tegla praha (Cedevita)
        d = (f'<defs>{_g("f"+uid, _dk(c, .8), _lt(c))}</defs><rect x="40" y="58" width="120" height="26" rx="6" fill="{_dk(c, .65)}"/><path d="M44 84 h112 v124 q0 14 -14 14 h-84 q-14 0 -14 -14 z" fill="url(#f{uid})"/>'
             f'<rect x="44" y="120" width="112" height="56" fill="{c2}"/>' + _t(100, 149, _fit(L, 26, 104), L, _ct(c2)))
    elif kind == "glass":  # čaša soka
        d = (f'<path d="M50 50 h100 l-12 170 q-2 12 -14 12 h-48 q-12 0 -14 -12 z" fill="#ffffff" opacity=".25" stroke="#fff" stroke-width="3"/>'
             f'<path d="M57 90 h86 l-9 128 q-2 8 -10 8 h-48 q-8 0 -10 -8 z" fill="{c}"/><ellipse cx="100" cy="90" rx="43" ry="6" fill="{_lt(c)}"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#fff" opacity=".6"/>' for x, y in ((80, 150), (110, 130), (95, 190), (120, 175))))
    elif kind == "jar":  # tegla džema
        d = (f'<rect x="48" y="58" width="104" height="30" rx="6" fill="#c83a2c"/><path d="M50 88 h100 v120 q0 14 -14 14 h-72 q-14 0 -14 -14 z" fill="{c}"/>'
             f'<rect x="50" y="128" width="100" height="50" fill="{c2}"/>' + _t(100, 154, _fit(L, 22, 96), L, _ct(c2)) + '<rect x="62" y="96" width="10" height="110" fill="#fff" opacity=".25"/>')
    elif kind == "ketchup":
        d = (f'<path d="M84 22 h32 v20 l14 20 q12 20 12 50 v104 q0 14 -14 14 h-56 q-14 0 -14 -14 v-104 q0 -30 12 -50 l14 -20 z" fill="{c}"/><rect x="80" y="14" width="40" height="18" rx="4" fill="#fff"/>'
             f'<rect x="58" y="130" width="84" height="54" rx="6" fill="{c2}"/>' + _t(100, 157, _fit(L, 22, 80), L, _ct(c2)))
    elif kind == "carton":  # tetrapak soka
        d = (f'<path d="M50 70 L100 40 L150 70 L150 220 L50 220 Z" fill="{c}"/><path d="M100 40 L150 70 L150 220 L100 220 Z" fill="{_dk(c, .8)}"/><path d="M50 70 L100 40 L150 70 L100 70 Z" fill="{_lt(c)}"/>'
             f'<circle cx="75" cy="140" r="22" fill="#ffb21f"/><rect x="50" y="176" width="50" height="22" fill="{c2}"/>' + _t(75, 188, 15, L, _ct(c2)))
    elif kind == "skis":
        d = "".join(f'<g transform="rotate({r} 100 130)"><path d="M90 20 q10 -14 20 0 l6 210 q-16 10 -32 0 z" fill="url(#f{uid})"/><rect x="88" y="120" width="24" height="26" rx="4" fill="#222"/></g>' for r in (-12, 12))
        d = f'<defs>{_gv("f"+uid, c, c2)}</defs>' + d + _t(100, 228, 20, L, "#fff")
    elif kind == "plane":  # lak električni avion
        d = (f'<g transform="translate(0 20)"><path d="M10 120 q40 -26 120 -24 q40 2 56 18 q-14 14 -56 16 q-80 4 -120 -10 z" fill="#f4f6f8"/>'
             f'<path d="M70 104 L150 60 L166 64 L110 110 Z M74 132 L150 176 L164 172 L110 128 Z" fill="#e1e6eb"/><path d="M14 118 l-6 -30 h12 l18 26 z" fill="#e1e6eb"/>'
             f'<path d="M140 100 q18 2 30 12 q-16 4 -32 2 z" fill="#2a4a6a"/><path d="M186 114 h6 M192 96 v36" stroke="#9aa4af" stroke-width="4"/>'
             f'<path d="M90 122 l12 -18 l-2 12 h10 l-12 18 l2 -12 z" fill="#3fd1ff"/></g>' + _t(100, 222, 18, L, "#fff"))
    elif kind == "exhaust":
        d = (f'<defs>{_g("f"+uid, "#6d737b", "#dfe3e8")}<radialGradient id="r{uid}"><stop offset="0" stop-color="#111"/><stop offset="1" stop-color="#3a3f46"/></radialGradient></defs>'
             f'<path d="M20 150 q40 -10 60 -40 l30 -40 l70 0 l0 60 l-60 0 q-30 50 -100 60 z" fill="url(#f{uid})"/><rect x="110" y="70" width="70" height="60" fill="url(#f{uid})"/>'
             f'<ellipse cx="180" cy="100" rx="14" ry="30" fill="url(#r{uid})" stroke="#9aa0a8" stroke-width="4"/><path d="M120 86 q20 -6 40 0 M120 112 q20 6 40 0" stroke="#5e5a7a" stroke-width="4" fill="none"/>' + _t(100, 222, 18, L, "#fff"))
    elif kind == "stove":
        d = (f'<rect x="36" y="40" width="128" height="180" rx="8" fill="#eef1f4"/><rect x="36" y="40" width="128" height="30" rx="8" fill="#c9cfd6"/>'
             + "".join(f'<circle cx="{x}" cy="55" r="5" fill="#444"/>' for x in (60, 85, 115, 140)) + '<rect x="52" y="90" width="96" height="90" rx="8" fill="#1c2530"/><rect x="60" y="98" width="80" height="20" rx="4" fill="#ffffff" opacity=".08"/>'
             '<rect x="62" y="80" width="76" height="5" rx="2" fill="#9aa4af"/>' + _t(100, 202, 16, L, "#333"))
    elif kind == "fridge":
        d = ('<rect x="50" y="20" width="100" height="204" rx="10" fill="#f2f4f6"/><rect x="50" y="88" width="100" height="4" fill="#c9cfd6"/><rect x="134" y="40" width="6" height="34" rx="3" fill="#9aa4af"/><rect x="134" y="104" width="6" height="50" rx="3" fill="#9aa4af"/>' + _t(100, 200, 15, L, "#333"))
    elif kind == "car_e30":  # stari BMW, četvrtast
        d = ('<path d="M8 150 v-24 q0 -8 8 -10 l34 -6 l26 -26 h66 l22 26 l20 4 q8 2 8 10 v26 z" fill="#8c939b"/><path d="M82 92 h56 l18 22 h-92 z" fill="#2b3640"/>'
             '<circle cx="50" cy="152" r="18" fill="#1b1f24"/><circle cx="50" cy="152" r="8" fill="#9aa0a8"/><circle cx="160" cy="152" r="18" fill="#1b1f24"/><circle cx="160" cy="152" r="8" fill="#9aa0a8"/>'
             '<rect x="8" y="128" width="12" height="6" fill="#f5d36b"/><rect x="186" y="128" width="8" height="6" fill="#d33"/>')
        W, H = 200, 180
    elif kind == "car_nevera":
        d = ('<defs><linearGradient id="nv" x1="0" x2="1"><stop offset="0" stop-color="#1a4fa3"/><stop offset="1" stop-color="#47b4ff"/></linearGradient></defs>'
             '<path d="M4 148 q2 -14 18 -18 q46 -10 70 -30 q16 -10 40 -8 q30 2 50 26 q14 2 16 12 v18 z" fill="url(#nv)"/><path d="M96 102 q14 -8 34 -6 q22 2 36 22 h-86 z" fill="#0b1520"/>'
             '<circle cx="46" cy="150" r="17" fill="#0e1116"/><circle cx="46" cy="150" r="8" fill="#c0c6cc"/><circle cx="160" cy="150" r="17" fill="#0e1116"/><circle cx="160" cy="150" r="8" fill="#c0c6cc"/>'
             '<path d="M6 140 h18" stroke="#bfe8ff" stroke-width="4"/>')
        W, H = 200, 180
    elif kind in ("fica", "stojadin", "jugo"):
        col = {"fica": "#e9e3d0", "stojadin": "#c8372d", "jugo": "#2e6db5"}[kind]
        if kind == "fica": body = "M30 150 v-20 q4 -40 70 -44 q60 4 70 44 v20 z"; win = "M58 112 q8 -18 42 -20 q32 2 40 20 z"
        elif kind == "stojadin": body = "M10 150 v-26 q0 -8 10 -10 l30 -4 l24 -24 h60 l24 24 l22 4 q10 2 10 10 v26 z"; win = "M80 92 h50 l20 20 h-90 z"
        else: body = "M14 150 v-28 q0 -10 12 -12 l40 -4 l22 -24 h70 l18 40 q10 2 10 10 v18 z"; win = "M92 88 h62 l14 30 h-94 z"
        d = (f'<path d="{body}" fill="{col}"/><path d="{win}" fill="#2b3640"/>'
             f'<circle cx="56" cy="152" r="16" fill="#1b1f24"/><circle cx="56" cy="152" r="7" fill="#aaa"/><circle cx="150" cy="152" r="16" fill="#1b1f24"/><circle cx="150" cy="152" r="7" fill="#aaa"/>' + _t(100, 196, 20, L, "#fff"))
        W, H = 200, 210
    elif kind == "tire":
        d = ('<circle cx="100" cy="115" r="92" fill="#1b1d21"/>' + "".join(f'<rect x="96" y="22" width="8" height="18" fill="#2d3036" transform="rotate({a} 100 115)"/>' for a in range(0, 360, 15))
             + '<circle cx="100" cy="115" r="58" fill="#b9bec4"/><circle cx="100" cy="115" r="18" fill="#7d838a"/>' + "".join(f'<circle cx="{100 + 36 * __import__("math").cos(a)}" cy="{115 + 36 * __import__("math").sin(a)}" r="9" fill="#555"/>' for a in [i * 1.2566 for i in range(5)])
             + _t(100, 228, 18, L, "#fff"))
    elif kind == "phone":
        d = ('<rect x="54" y="14" width="92" height="190" rx="16" fill="#1a1d22"/><rect x="60" y="28" width="80" height="160" rx="6" fill="#1f7a3a"/><rect x="66" y="36" width="68" height="144" fill="none" stroke="#fff" stroke-width="2" opacity=".7"/>'
             '<line x1="66" y1="108" x2="134" y2="108" stroke="#fff" stroke-width="2" opacity=".7"/><circle cx="100" cy="108" r="14" fill="none" stroke="#fff" stroke-width="2" opacity=".7"/><circle cx="100" cy="108" r="7" fill="#fff"/>' + _t(100, 224, 18, L, "#fff"))
    elif kind == "ham":
        d = ('<path d="M40 180 q-30 -80 40 -130 q60 -30 90 20 q20 40 -10 80 q-40 50 -90 40 z" fill="#8a2d22"/><path d="M60 170 q-16 -60 30 -100 q46 -24 68 14 q14 30 -8 60 q-30 36 -76 30 z" fill="#c8574a"/>'
             '<path d="M150 70 l34 -40 l10 8 l-34 42 z" fill="#e9dcc4"/><path d="M80 120 q20 -20 50 -10" stroke="#f0c2b8" stroke-width="5" fill="none"/>' + _t(100, 224, 18, L, "#fff"))
    elif kind == "sausage":
        d = ('<path d="M30 70 q70 -40 140 0 q14 10 0 22 q-70 -36 -140 0 q-14 -12 0 -22 z" fill="#7b2a1e"/><path d="M40 130 q60 -30 130 10 l-4 22 q-66 -36 -122 -10 z" fill="#a33a2b"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#f1d3c6"/>' for x, y in ((70, 70), (100, 62), (130, 70), (80, 140), (120, 142))) + _t(100, 210, 20, L, "#fff"))
    elif kind == "tissues":
        d = (f'<rect x="30" y="90" width="140" height="110" rx="14" fill="{c}"/><path d="M80 90 q20 -40 40 0" fill="#fff"/><path d="M76 92 q24 -54 48 0" fill="#fff" opacity=".9"/>'
             f'<rect x="44" y="134" width="112" height="40" rx="20" fill="{c2}"/>' + _t(100, 155, _fit(L, 24, 100), L, _ct(c2)))
    elif kind == "teabox":
        d = (f'<rect x="40" y="70" width="120" height="150" rx="6" fill="{c}"/><rect x="40" y="70" width="120" height="30" rx="6" fill="{_dk(c, .7)}"/><path d="M100 130 q30 0 30 30 q-30 0 -30 -30 z M100 130 q-30 0 -30 30 q30 0 30 -30 z" fill="{c2}"/>' + _t(100, 196, 18, L, "#fff"))
    elif kind == "pearls":
        import math
        d = "".join(f'<circle cx="{100 + 70 * math.cos(a)}" cy="{100 + 60 * math.sin(a)}" r="11" fill="url(#p{uid})"/>' for a in [math.pi * (0.05 + i * 0.075) for i in range(13)])
        d = f'<defs><radialGradient id="p{uid}" cx=".35" cy=".35"><stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#e8e2d6"/><stop offset="1" stop-color="#b7ae9e"/></radialGradient></defs>' + d + '<circle cx="100" cy="176" r="18" fill="url(#p' + uid + ')"/>' + _t(100, 222, 18, L, "#fff")
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{d}</svg>', W, H

def _hx(c): c = c.lstrip("#"); return [int(c[i:i + 2], 16) for i in (0, 2, 4)]
def _dk(c, k=.75): return "#%02x%02x%02x" % tuple(int(v * k) for v in _hx(c))
def _ct(c):
    r, g, b = _hx(c); return "#ffffff" if (0.299 * r + 0.587 * g + 0.114 * b) < 140 else "#2a1a10"
def _lt(c, k=.35): return "#%02x%02x%02x" % tuple(int(v + (255 - v) * k) for v in _hx(c))

# (zemlja, indeks brenda) -> [(okidač, vrsta, boje, natpis)]
P = {
 ("SVN", 0): [("SCX", "skis", ("#d71920", "#1d1d1d"), "Elan SCX")],
 ("SVN", 1): [("Velis", "plane", "#fff", "Velis Electro")],
 ("SVN", 2): [("konzerva", "tin", ("#c8102e", "#ffffff"), "Argeta")],
 ("SVN", 3): [("titanijumski", "exhaust", "#888", "Akrapovič")],
 ("SVN", 4): [("lekovi", "pills", "#00843d", "Krka")],
 ("SVN", 5): [("Šporeti", "stove", "#eee", "Gorenje"), ("frižideri", "fridge", "#eee", "Gorenje")],
 ("SVN", 6): [("Mineralna", "water", ("#2c8a4a", "#ffffff"), "Radenska")],
 ("HRV", 0): [("Vegeta", "bag", ("#1b4aa0", "#ffd21f"), "Vegeta")],
 ("HRV", 2): [("Bajadera", "box", ("#c9a227", "#5a2d10"), "Bajadera")],
 ("HRV", 3): [("Narandžasti", "tub", ("#f28a1a", "#ffffff"), "Cedevita"), ("čaša", "glass", "#f7941d", "")],
 ("HRV", 4): [("Sumamed", "pills", "#0063a6", "Sumamed")],
 ("HRV", 5): [("maraskinu", "liq", ("#7a1020", "#f4e7c3"), "Maraschino")],
 ("BIH", 0): [("keks", "box", ("#d52b1e", "#ffffff"), "Mira")],
 ("BIH", 1): [("Sokovi", "carton", ("#2f9e44", "#ffffff"), "Vitaminka"), ("džemovi", "jar", ("#8e1b2c", "#ffffff"), "Džem"), ("kečap", "ketchup", ("#c1121f", "#ffffff"), "Kečap")],
 ("BIH", 2): [("deterdženta", "box", ("#1565c0", "#ffffff"), "Dita")],
 ("BIH", 3): [("Pivo", "beer", ("#6b3a12", "#f2e3b3"), "Sarajevsko")],
 ("BIH", 4): [("Lekovi", "pills", "#e30613", "Bosnalijek")],
 ("BIH", 5): [("maramica", "tissues", ("#7b3fa0", "#ffffff"), "Violeta")],
 ("SRB", 0): [("Jelen", "beer", ("#1e5a2b", "#f1e2a6"), "Jelen")],
 ("SRB", 1): [("farmaceutskih", "pills", "#00539b", "Hemofarm")],
 ("SRB", 2): [("Smoki", "bag", ("#ffd21f", "#e3262f"), "Smoki"), ("Bananica", "bar", ("#ffd84a", "#6b3a12"), "Bananica"), ("Najlepše", "bar", ("#7a2a8c", "#ffffff"), "Najlepše želje")],
 ("SRB", 3): [("Top", "phone", "#1f7a3a", "Top Eleven")],
 ("SRB", 4): [("Plazma.", "box", ("#1d4f9c", "#ffffff"), "Plazma")],
 ("SRB", 5): [("flaša", "water", ("#1b5fa8", "#ffffff"), "Knjaz Miloš")],
 ("SRB", 6): [("Fića", "fica", "#eee", "Fića"), ("Stojadin", "stojadin", "#eee", "Stojadin"), ("Jugo.", "jugo", "#eee", "Jugo")],
 ("SRB", 7): [("gume", "tire", "#222", "Tigar")],
 ("MNE", 0): [("Suhomesnati", "sausage", "#7b2a1e", "Franca")],
 ("MNE", 1): [("Nikšićko", "beer", ("#0f3d2a", "#f3e6b8"), "Nikšićko")],
 ("MNE", 2): [("pršut", "ham", "#8a2d22", "Njeguški pršut")],
 ("MNE", 3): [("Vranac", "wine", ("#2a0a12", "#f2e9d8"), "Vranac")],
 ("MKD", 0): [("Skopsko.", "beer", ("#1a3d7c", "#ffd21f"), "Skopsko")],
 ("MKD", 1): [("Lekovi,", "pills", "#e2001a", "Alkaloid"), ("čajevi.", "teabox", ("#3d7a2a", "#bfe39a"), "Čaj")],
 ("MKD", 2): [("Vinarija", "wine", ("#3b0d18", "#f2e9d8"), "Tikveš")],
 ("MKD", 3): [("biser.", "pearls", "#fff", "Ohridski biser")],
}

# Prave slike koje je poslao korisnik (isečene): (zemlja, brend, redni broj proizvoda) -> fajl u assets/proizvodi
FOTO = {("SVN", 0, 0): "elan.png", ("SVN", 1, 0): "velis.png", ("SVN", 2, 0): "argeta.png", ("SVN", 3, 0): "akrapovic.png", ("SVN", 4, 0): "krka.png",
        ("HRV", 0, 0): "vegeta.png", ("HRV", 2, 0): "bajadera.png", ("HRV", 3, 0): "cedevita.png", ("HRV", 4, 0): "sumamed.png", ("HRV", 5, 0): "maraschino.png",
        ("BIH", 0, 0): "mira.png", ("BIH", 1, 0): "sok.png", ("BIH", 1, 1): "ajvar.png", ("BIH", 1, 2): "kecap.png", ("BIH", 2, 0): "dita.png",
        ("BIH", 3, 0): "sarajevsko.png", ("BIH", 4, 0): "bosnalijek.png", ("BIH", 5, 0): "violeta.png",
        ("SRB", 0, 0): "jelen.png", ("SRB", 1, 0): "hemofarm.png", ("SRB", 2, 0): "smoki.png", ("SRB", 2, 1): "bananica.png", ("SRB", 2, 2): "najlepse.png",
        ("SRB", 4, 0): "plazma.png", ("SRB", 5, 0): "knjaz.png", ("SRB", 6, 0): "fica.png", ("SRB", 6, 1): "stojadin.png", ("SRB", 6, 2): "jugo.png", ("SRB", 7, 0): "tigar.png",
        ("SVN", 5, 0): "sporet.png", ("SVN", 5, 1): "frizider.png", ("SVN", 6, 0): "radenska.png",
        ("MNE", 1, 0): "niksicko.png", ("MNE", 2, 0): "prsut.png", ("MNE", 3, 0): "vranac.png", ("MKD", 0, 0): "skopsko.png"}
SAMO_FOTO = True  # korisnik: gde nema prave slike, nema ni proizvoda

P = {}
FOTO = {}
