"""
Generates all profile graphics (light + dark) into assets/.
Edit the CONTENT section, then run:  python tools/build.py
"""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ───────────────────────── CONTENT ─────────────────────────
NAME = "Thuvaraka"
NICK = "Thuki"
ROLE = "Junior Software Developer @ Hamilton Medical"
STUDY = "BSc Computational & Data Science @ FH Graubünden"
PLACE = "Switzerland"

NOW = "Now: writing my bachelor thesis, sharpening algorithms and learning more DevOps."

ABOUT = [
    ("01", "Backend developer", "Building services with Java, Spring Boot, MongoDB and REST APIs at Hamilton Medical since 2023."),
    ("02", "Data scientist in training", "Studying Computational & Data Science at FH Graubünden, turning raw data into decisions."),
    ("03", "From law to code", "Studied law at HSG first, started in tech support, and found my way into software."),
]

PROJECTS = [
    ("Hackathon 2026", "Hitsch Fan Quest", "Fan-experience prototype for the Spengler Cup, built with Team 1 at the Thinksport Datahack Challenge."),
    ("Bachelor thesis", "Thesis project", "Data science thesis together with an industry partner. Details coming soon."),
    ("GSK Hackathon", "Vaccine advisor", "Team-built tool that helps pharmacies give vaccine advice, based on BAG and Infovac guidelines."),
]

STACK = {
    "Backend": [("Java", "Jv", "#E76F00"), ("Spring Boot", "Sb", "#6DB33F"),
                ("REST APIs", "{}", "#0E7490"), ("Maven", "Mv", "#C71A36"),
                ("JUnit", "Ju", "#25A162"), ("Gradle", "Gr", "#209BC4")],
    "Databases": [("MongoDB", "Mg", "#47A248"), ("PostgreSQL", "Pg", "#336791"),
                  ("MySQL", "My", "#00758F"), ("SQLite", "Sl", "#0F80CC"),
                  ("SQL", "Sq", "#64748B"), ("Redis", "Rd", "#DC382D")],
    "Data Science": [("Python", "Py", "#3776AB"), ("Pandas", "Pd", "#6B46C1"),
                     ("NumPy", "Np", "#4DABCF"), ("Matplotlib", "Mp", "#11557C"),
                     ("Seaborn", "Sn", "#4C72B0"), ("Jupyter", "Jp", "#F37626")],
    "Machine Learning": [("scikit-learn", "Sk", "#F7931E"), ("PyTorch", "Pt", "#EE4C2C"),
                         ("TensorFlow", "Tf", "#FF8F00"), ("Keras", "Ks", "#D00000"),
                         ("Hugging Face", "HF", "#E0A100"), ("R", "R", "#276DC3")],
    "DevOps": [("Docker", "Dk", "#2496ED"), ("Kubernetes", "K8", "#326CE5"),
               ("GitHub Actions", "GA", "#2088FF"), ("Linux", "Lx", "#3F3F46"),
               ("Bash", "Sh", "#4EAA25"), ("Azure", "Az", "#0078D4")],
    "Tools": [("Git", "Gt", "#F05032"), ("GitHub", "Gh", "#3F3F46"),
              ("IntelliJ IDEA", "IJ", "#FE315D"), ("VS Code", "VS", "#007ACC"),
              ("Postman", "Pm", "#FF6C37"), ("Notion", "N", "#52525B"),
              ("Jira", "Ji", "#0052CC")],
}

LINKS = ["LinkedIn", "Email", "GitHub"]

SECTIONS = {"s01": "About me", "s02": "Featured projects", "s03": "Tools I work with",
            "s04": "On repeat", "s05": "Building in public"}

CTA_TITLE = "Lights out and away we go."
CTA_SUB = "Open to chats about backend, data science and sports analytics."

# ───────────────────────── THEMES ─────────────────────────
# Monochrome dither style · dark = white pixels on GitHub dark · light = black pixels on white
THEMES = {
    "light": dict(bg="#FFFFFF", card="#FFFFFF", ink="#111111", muted="#6B6B6B", line="#D4D4D4", chip="#F4F4F4"),
    "dark": dict(bg="#0D1117", card="#0D1117", ink="#FFFFFF", muted="#8B8F96", line="#30363D", chip="#161B22"),
}
SANS = "SG, 'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "SM, 'SF Mono', Consolas, 'Liberation Mono', monospace"
DOTO = "Doto, SM, monospace"

import base64
import io
import math
import random
import re

# Fonts are embedded (subset per graphic), because GitHub does not load web fonts inside images.
FONT_DIR = Path(__file__).resolve().parent / "fonts"
FONTS = {  # css class -> list of (family, weight, file)
    "sans": [("SG", 300, "space-grotesk-latin-300-normal.woff2"), ("SG", 400, "space-grotesk-latin-400-normal.woff2")],
    "mono": [("SM", 400, "space-mono-latin-400-normal.woff2"), ("SM", 700, "space-mono-latin-700-normal.woff2")],
    "doto": [("Doto", 900, "doto-latin-900-normal.woff2")],
}


def font_faces(body):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    chars = set(re.sub(r"<[^>]+>", "", body)) | set(" ")
    chars = {ch for ch in chars if ch.isprintable()}
    import html as _h
    chars |= set(_h.unescape("".join(re.findall(r">([^<]+)<", body))))
    css = ""
    for cls, faces in FONTS.items():
        if f'class="{cls}"' not in body:
            continue
        for fam, wt, fn in faces:
            f = TTFont(FONT_DIR / fn)
            opt = subset.Options(); opt.flavor = "woff2"; opt.layout_features = ["*"]
            sub = subset.Subsetter(opt); sub.populate(text="".join(sorted(chars))); sub.subset(f)
            buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            css += f"@font-face{{font-family:{fam};font-weight:{wt};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
    return css


def e(s):
    return escape(s, quote=True)


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


# dither densities on a 4×4 grid (pixel coordinates that are "on")
DITHER = {
    1: [(0, 0)],
    2: [(0, 0), (2, 2)],
    3: [(0, 0), (2, 0), (0, 2), (2, 2)],
    4: [(x, y) for x in range(4) for y in range(4) if (x + y) % 2 == 0],
    5: [(x, y) for x in range(4) for y in range(4) if (x + y) % 2 == 0] + [(1, 1), (3, 3), (1, 3), (3, 1)],
}


def svg(w, h, body, c):
    pats = "".join(
        f'<pattern id="d{k}" width="4" height="4" patternUnits="userSpaceOnUse">'
        + "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{c["ink"]}"/>' for x, y in pts)
        + "</pattern>" for k, pts in DITHER.items())
    css = (font_faces(body) + f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}.doto{{font-family:{DOTO};font-weight:900}}"
           "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1.1s step-end infinite}"
           "@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}"
           "@keyframes flick{0%,100%{opacity:1}45%{opacity:.35}55%{opacity:.9}}.fl{animation:flick 2.4s steps(4) infinite}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
            f'<defs>{pats}<style>{css}</style></defs>{body}</svg>')


def fade(x, y, w, h, up=True, levels=(1, 2, 3, 4)):
    """Dithered gradient made of hard density bands (no blur) — the pixel look."""
    n = len(levels); bh = h / n
    out = ""
    for i, k in enumerate(levels):
        by = y + h - (i + 1) * bh if up else y + i * bh
        out += f'<rect x="{x}" y="{by:.0f}" width="{w}" height="{bh+1:.0f}" fill="url(#d{k})"/>'
    return out


def frame(W, H, c, rx=0):
    return f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{rx}" fill="{c["card"]}" stroke="{c["line"]}"/>'


def corners(W, H, c, s=10):
    """Little viewfinder corners, drawn as pixels."""
    p = f'fill="{c["ink"]}"'
    return (f'<rect x="0" y="0" width="{s}" height="2" {p}/><rect x="0" y="0" width="2" height="{s}" {p}/>'
            f'<rect x="{W-s}" y="0" width="{s}" height="2" {p}/><rect x="{W-2}" y="0" width="2" height="{s}" {p}/>'
            f'<rect x="0" y="{H-2}" width="{s}" height="2" {p}/><rect x="0" y="{H-s}" width="2" height="{s}" {p}/>'
            f'<rect x="{W-s}" y="{H-2}" width="{s}" height="2" {p}/><rect x="{W-2}" y="{H-s}" width="2" height="{s}" {p}/>')


def rays(cx, cy, n, r0, r1, c, seed=1, dur=40):
    """Dotted rays around a point, slowly turning — echoes the hero burst."""
    rnd = random.Random(seed)
    out = f'<g style="transform-origin:{cx}px {cy}px;animation:spin {dur}s linear infinite">'
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.05, 0.05)
        ln = r1 * rnd.uniform(0.45, 1)
        x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        x1, y1 = cx + ln * math.cos(a), cy + ln * math.sin(a)
        out += (f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="{c["ink"]}" stroke-width="1.6" '
                f'stroke-dasharray="1.6 {rnd.choice([3, 4, 5])}" opacity="{rnd.uniform(0.35, 1):.2f}"/>')
    return out + "</g>"


# ───────────────────────── GRAPHICS ─────────────────────────
def hero(c):
    """Static fallback (the README uses the animated hero.gif)."""
    W, H = 1280, 440
    body = (f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>' + rays(975, 222, 90, 70, 200, c)
            + f'<text x="72" y="118" class="mono" font-size="15" letter-spacing="2" fill="{c["muted"]}">// HELLO, WORLD</text>'
            + f'<text x="68" y="196" class="sans" font-size="56" font-weight="300" fill="{c["ink"]}">Hi, I\'m </text><text x="300" y="196" class="doto" font-size="60" fill="{c["ink"]}">{e(NAME)}</text>'
            + f'<text x="72" y="254" class="sans" font-size="22" fill="{c["ink"]}">{e(ROLE)}</text>'
            + f'<text x="72" y="288" class="sans" font-size="20" fill="{c["muted"]}">{e(STUDY)}</text>')
    return svg(W, H, body, c)


def section(title, num, c):
    W, H = 1280, 96
    body = (f'<text x="0" y="62" class="mono" font-size="15" letter-spacing="1" fill="{c["muted"]}">[{num}]</text>'
            f'<text x="62" y="64" class="doto" font-size="34" fill="{c["ink"]}">{e(title)}</text>'
            f'<line x1="0" y1="84" x2="{W}" y2="84" stroke="{c["ink"]}" stroke-width="1" stroke-dasharray="1 5" opacity=".6"/>'
            f'<rect x="0" y="82" width="6" height="5" fill="{c["ink"]}">'
            f'<animate attributeName="x" values="0;{W-6}" dur="6s" repeatCount="indefinite"/></rect>')
    return svg(W, H, body, c)


def card(kicker, title, text, c, big=False, idx=0):
    W, H = 412, 300
    lines = wrap(text, 38)
    desc = "".join(f'<text x="32" y="{176 + i*26}" class="sans" font-size="17" fill="{c["muted"]}">{e(l)}</text>' for i, l in enumerate(lines))
    lv = [(1, 2, 3), (1, 2, 3, 4), (1, 1, 2, 3)][idx % 3]
    body = (frame(W, H, c) + fade(1, H - 58, W - 2, 56, levels=lv) + corners(W, H, c)
            + f'<rect x="32" y="36" width="8" height="8" fill="{c["ink"]}" class="fl"/>'
            + f'<text x="50" y="45" class="mono" font-size="13" letter-spacing="1.5" fill="{c["ink"]}">{e(kicker.upper())}</text>'
            + f'<text x="32" y="122" class="sans" font-size="{30 if big else 26}" font-weight="300" fill="{c["ink"]}">{e(title)}</text>'
            + f'<line x1="32" y1="142" x2="{W-32}" y2="142" stroke="{c["ink"]}" stroke-dasharray="1 4" opacity=".5"/>' + desc)
    return svg(W, H, body, c)


def now(c):
    W, H = 1280, 84
    body = (frame(W, H, c) + fade(W - 360, 1, 359, H - 2, up=False, levels=(3, 2, 1)) + corners(W, H, c)
            + f'<rect x="32" y="36" width="12" height="12" fill="{c["ink"]}" class="cur"/>'
            + f'<text x="60" y="48" class="mono" font-size="17" fill="{c["ink"]}">{e(NOW)}</text>')
    return svg(W, H, body, c)


def stack(c):
    W, gap, cols = 1280, 22, 3
    cw = (W - (cols - 1) * gap) // cols
    groups = list(STACK.items())
    out, y0 = "", 0
    for r in range(0, len(groups), cols):
        row = groups[r:r + cols]
        H = 104 + max(len(t) for _, t in row) * 60 + 24
        for i, (group, tools) in enumerate(row):
            x, n = i * (cw + gap), r + i + 1
            out += (f'<rect x="{x+.5}" y="{y0+.5}" width="{cw-1}" height="{H-1}" fill="{c["card"]}" stroke="{c["line"]}"/>'
                    f'<g transform="translate({x},{y0})">{corners(cw, H, c, 8)}</g>'
                    f'<text x="{x+28}" y="{y0+50}" class="mono" font-size="13" fill="{c["muted"]}">[{n:02d}]</text>'
                    f'<text x="{x+72}" y="{y0+51}" class="sans" font-size="21" font-weight="300" fill="{c["ink"]}">{e(group)}</text>'
                    f'<line x1="{x+28}" y1="{y0+70}" x2="{x+cw-28}" y2="{y0+70}" stroke="{c["ink"]}" stroke-dasharray="1 4" opacity=".5"/>')
            for j, (name, mono, _col) in enumerate(tools):
                y = y0 + 92 + j * 60
                out += (f'<rect x="{x+28.5}" y="{y+.5}" width="40" height="40" fill="url(#d{2 + (j % 2)})" stroke="{c["ink"]}" stroke-opacity=".7"/>'
                        f'<rect x="{x+36}" y="{y+12}" width="25" height="17" fill="{c["card"]}"/>'
                        f'<text x="{x+48.5}" y="{y+26}" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{c["ink"]}">{e(mono)}</text>'
                        f'<text x="{x+86}" y="{y+26}" class="sans" font-size="17" fill="{c["ink"]}">{e(name)}</text>')
        y0 += H + gap
    return svg(W, y0 - gap, out, c)


def pill(label, c):
    W, H = len(label) * 10 + 56, 36
    body = (frame(W, H, c) + corners(W, H, c, 6)
            + f'<rect x="16" y="15" width="6" height="6" fill="{c["ink"]}" class="fl"/>'
            + f'<text x="{W/2 + 8}" y="23" text-anchor="middle" class="mono" font-size="13" letter-spacing="1.5" fill="{c["ink"]}">{e(label.upper())}</text>')
    return svg(W, H, body, c)


def cta(c):
    W, H = 1280, 220
    body = (frame(W, H, c) + corners(W, H, c)
            + f'<clipPath id="ctc"><rect x="1" y="1" width="{W-2}" height="{H-2}"/></clipPath><g clip-path="url(#ctc)">'
            + rays(1080, 110, 120, 46, 260, c, seed=7, dur=60) + '</g>'
            + f'<circle cx="1080" cy="110" r="44" fill="{c["card"]}"/>'
            + f'<text x="64" y="102" class="doto" font-size="42" fill="{c["ink"]}">{e(CTA_TITLE)}</text>'
            + f'<text x="64" y="144" class="mono" font-size="16" fill="{c["muted"]}">{e(CTA_SUB)}</text>'
            + f'<rect x="64" y="166" width="10" height="16" fill="{c["ink"]}" class="cur"/>')
    return svg(W, H, body, c)


# ───────────────────────── BUILD ─────────────────────────
def main():
    for theme, c in THEMES.items():
        d = OUT / theme
        d.mkdir(parents=True, exist_ok=True)
        files = {"hero.svg": hero(c), "now.svg": now(c), "stack.svg": stack(c), "cta.svg": cta(c)}
        for old in ("hero-planes.svg",):
            if (d / old).exists():
                (d / old).unlink()
        for i, (k, t) in enumerate(SECTIONS.items(), 1):
            files[f"{k}.svg"] = section(t, f"{i:02d}", c)
        for i, (n, t, x) in enumerate(ABOUT, 1):
            files[f"a{i}.svg"] = card(n, t, x, c, idx=i)
        for i, (k, t, x) in enumerate(PROJECTS, 1):
            files[f"p{i}.svg"] = card(k, t, x, c, big=True, idx=i + 3)
        for l in LINKS:
            files[f"l-{l.lower()}.svg"] = pill(l, c)
        for name, content in files.items():
            (d / name).write_text(content, encoding="utf-8")
    print(f"Built graphics into {OUT}")


if __name__ == "__main__":
    main()
