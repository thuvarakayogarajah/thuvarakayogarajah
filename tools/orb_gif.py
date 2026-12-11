"""
Renders the animated hero GIFs (assets/dark/hero.gif, assets/light/hero.gif):
a dithered, breathing point-cloud orb next to the intro text.
Run:  python tools/orb_gif.py      (needs: pip install numpy pillow fonttools brotli)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import importlib.util
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build", ROOT / "tools" / "build.py")
build = importlib.util.module_from_spec(spec); spec.loader.exec_module(build)

W, H = 1280, 440
MODE = "burst"          # "burst" (dithered starburst) or "sphere" (point-cloud globe)
FRAMES, MS = 60, 60
CX, CY, R = 975, 222, 128
rng = np.random.default_rng(7)

FONT_DIR = ROOT / "tools" / "fonts"
def font(fn, size):
    """Load a bundled .woff2 (converted in memory, needs fonttools + brotli)."""
    import io
    from fontTools.ttLib import TTFont
    f = TTFont(FONT_DIR / fn); f.flavor = None
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    return ImageFont.truetype(buf, size)

F_MONO = font("space-mono-latin-400-normal.woff2", 15)
F_HI = font("space-grotesk-latin-300-normal.woff2", 56)
F_NAME = font("doto-latin-900-normal.woff2", 62)
F_ROLE = font("space-grotesk-latin-400-normal.woff2", 22)
F_STUDY = font("space-grotesk-latin-300-normal.woff2", 20)
F_PILL = font("space-mono-latin-400-normal.woff2", 14)

# ── point cloud ─────────────────────────────────────────────
N = 7000
i = np.arange(N) + 0.5
phi = np.arccos(1 - 2 * i / N); th = np.pi * (1 + 5 ** 0.5) * i
S = np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)   # sphere

M = 6500                                   # burst: spiky lobes around the sphere
lobes = rng.normal(size=(34, 3)); lobes /= np.linalg.norm(lobes, axis=1, keepdims=True)
li = rng.integers(0, len(lobes), M)
D = lobes[li] + rng.normal(scale=0.09, size=(M, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True)
U = rng.random(M) ** 1.5                   # most points close to the surface
LP = rng.random(len(lobes)) * 2 * np.pi    # phase per lobe

def bayer(n):
    m = np.array([[0]])
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size
B = np.tile(bayer(4), (H // 4 + 1, W // 4 + 1))[:H, :W]

def rot(p, a, tilt=0.38):
    ca, sa = np.cos(a), np.sin(a); ct, st = np.cos(tilt), np.sin(tilt)
    x = ca * p[:, 0] + sa * p[:, 2]; z = -sa * p[:, 0] + ca * p[:, 2]; y = p[:, 1]
    return np.stack([x, ct * y - st * z, st * y + ct * z], 1)

def blur(a, k=2):
    out = a.copy()
    for _ in range(k):
        out = (out + np.roll(out, 1, 0) + np.roll(out, -1, 0) + np.roll(out, 1, 1) + np.roll(out, -1, 1)) / 5
    return out

def orb(ph):
    t = ph * 2 * np.pi
    disp = (0.06 * np.sin(3 * S[:, 0] + 2 * S[:, 1] + t) + 0.05 * np.sin(4 * S[:, 1] - 3 * S[:, 2] + 2 * t)
            + 0.03 * np.sin(6 * S[:, 2] + 5 * S[:, 0] - t))
    ps = S * (R * (1 + disp))[:, None]
    pulse = 0.55 + 0.45 * np.sin(t + LP[li])
    pb = D * (R * (1.02 + 0.95 * U * pulse))[:, None]
    P = np.concatenate([ps, pb]); wgt = np.concatenate([np.full(N, 1.0), 0.75 * (1 - U * 0.6)])
    P = rot(P, t)
    f = 900 / (900 - P[:, 2])
    x = (CX + P[:, 0] * f).astype(int); y = (CY + P[:, 1] * f).astype(int)
    depth = (P[:, 2] / (R * 1.8) + 1) / 2                 # 0 back … 1 front
    w = wgt * (0.3 + 0.9 * depth)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    buf = np.zeros((H, W)); np.add.at(buf, (y[ok], x[ok]), w[ok])
    glow = blur(buf, 2) * 1.6
    v = np.clip(buf * 0.9 + glow, 0, 1.4)
    return (v > B).astype(np.float32) * np.clip(v, 0.55, 1)   # ordered dither → crisp dots


# ── burst ─────────────────────────────────────────────────
KB = 46                                     # number of spikes
SA = rng.random(KB) * 2 * np.pi             # spike angles
SP = rng.random(KB) * 2 * np.pi             # spike pulse phases
SL = 0.5 + rng.random(KB)                   # spike base length
MB = 26000
BA = rng.random(MB) * 2 * np.pi
pick = rng.random(MB) < 0.72                # most points sit on spikes
si = rng.integers(0, KB, MB)
BA[pick] = SA[si[pick]] + rng.normal(scale=0.045, size=pick.sum())
BU = rng.random(MB)
BJ = rng.normal(size=MB)                    # jagged hole edge

def burst(ph):
    t = ph * 2 * np.pi
    a = BA
    rin = R * (0.6 + 0.10 * np.sin(3 * a + t) + 0.07 * np.sin(5 * a - 2 * t) + 0.05 * np.sin(13 * a + t) + 0.035 * BJ)
    d = np.angle(np.exp(1j * (a[:, None] - SA[None, :])))            # distance to each spike
    spike = (SL * (0.55 + 0.45 * np.sin(t + SP)) * np.exp(-(d / 0.06) ** 2)).max(1)
    L = R * (0.18 + 1.05 * spike)
    r = rin + L * BU ** 1.7
    aa = a + 0.12 * (r - rin) / R * np.sin(t + a * 2)                  # slight swirl
    x = (CX + r * np.cos(aa)).astype(int); y = (CY + r * np.sin(aa) * 0.96).astype(int)
    w = 0.75 * (1 - BU) ** 1.6 + 0.06
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    buf = np.zeros((H, W)); np.add.at(buf, (y[ok], x[ok]), w[ok])
    glow = blur(buf, 2) * 0.75
    v = np.clip(buf * 0.6 + glow, 0, 1.2)
    return (v > B).astype(np.float32) * np.clip(v, 0.65, 1)

def text_layer(c):
    img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img)
    d.text((72, 104), "// HELLO, WORLD", font=F_MONO, fill=120)
    d.text((68, 146), "Hi, I'm", font=F_HI, fill=255)
    hi_w = d.textlength("Hi, I'm ", font=F_HI)
    d.text((68 + hi_w, 144), build.NAME, font=F_NAME, fill=255)
    d.text((72, 236), build.ROLE, font=F_ROLE, fill=235)
    d.text((72, 272), build.STUDY, font=F_STUDY, fill=140)
    pw = d.textlength(build.PLACE.upper(), font=F_PILL) + 60
    d.rounded_rectangle((72, 324, 72 + pw, 364), radius=20, outline=70, width=1)
    d.ellipse((93, 339, 103, 349), fill=255)
    d.text((114, 335), build.PLACE.upper(), font=F_PILL, fill=230)
    return np.asarray(img, dtype=np.float32) / 255

def render(theme):
    bg = np.array([0x0D, 0x11, 0x17] if theme == "dark" else [0xFF, 0xFF, 0xFF], np.float32)   # GitHub page colours → floats on the page
    ink = np.array([255, 255, 255] if theme == "dark" else [0x1A, 0x16, 0x14], np.float32)
    txt = text_layer(theme)
    frames = []
    for k in range(FRAMES):
        v = np.maximum((burst if MODE == "burst" else orb)(k / FRAMES), txt)[..., None]
        rgb = (bg + (ink - bg) * v).astype(np.uint8)
        frames.append(Image.fromarray(rgb).convert("P", palette=Image.ADAPTIVE, colors=32))
    out = ROOT / "assets" / theme / "hero.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=MS, loop=0, disposal=1)
    print(out, round(out.stat().st_size / 1e6, 2), "MB")

if __name__ == "__main__":
    for th in ("dark", "light"):
        render(th)
