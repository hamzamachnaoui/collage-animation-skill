"""Reel « collage » en darija : papier découpé, gravures hachurées, stop-motion, 1080x1920."""
import sys, math, json, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
import os
F = os.environ.get("COLLAGE_FONTS", "./fonts/")
def font(n, s): return ImageFont.truetype(F + n, s)
PBL = lambda s: font("Poppins-Black.ttf", s); PB = lambda s: font("Poppins-Bold.ttf", s); MB = lambda s: font("JBMono-Bold.ttf", s)
INK = (22, 20, 18); CREAM = (236, 228, 208); PAPER2 = (214, 204, 182); GOLD = (255, 200, 40); RED = (200, 50, 40)
rng = np.random.default_rng(11)
SS = 2

def grain(img, amt=18):
    a = np.asarray(img).astype(np.int16); n = rng.normal(0, amt, a.shape[:2])[..., None]
    out = a.copy(); out[..., :3] = np.clip(a[..., :3] + n, 0, 255); return Image.fromarray(out.astype(np.uint8), img.mode)

def torn_poly(w, h, j=10, step=14):
    pts = []
    for x in range(0, w + 1, step): pts.append((x, rng.uniform(0, j)))
    for y in range(0, h + 1, step): pts.append((w - rng.uniform(0, j), y))
    for x in range(w, -1, -step): pts.append((x, h - rng.uniform(0, j)))
    for y in range(h, -1, -step): pts.append((rng.uniform(0, j), y))
    return pts

def paper(w, h, col=CREAM, j=10, shadow=True):
    pad = 30; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    poly = [(x + pad, y + pad) for x, y in torn_poly(w, h, j)]
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 6, y + 9) for x, y in poly], fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    p = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(p).polygon(poly, fill=col + (255,))
    p = grain(p, 10); im = Image.alpha_composite(im, p)
    return im, pad

def strip(txt, size=86, col=CREAM, tcol=INK, fn=PBL, rot=0.0, j=8):
    f = fn(size); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(txt, font=f)
    im, pad = paper(int(tw + 60), int(size * 1.45), col, j)
    ImageDraw.Draw(im).text((pad + 30, pad + size * 0.72), txt, font=f, fill=tcol, anchor="lm")
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)

def hatch_mask(mask, spacing=7, angle=35, width=2):
    """Remplit un masque avec des hachures façon gravure (+ contour)."""
    w, h = mask.size; lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
    L = int(math.hypot(w, h)); ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for k in range(-L, L, spacing):
        x0, y0 = w / 2 + k * sa - L * ca, h / 2 - k * ca - L * sa; x1, y1 = w / 2 + k * sa + L * ca, h / 2 - k * ca + L * sa
        d.line([(x0, y0), (x1, y1)], fill=255, width=width)
    return Image.fromarray(np.minimum(np.asarray(lay), np.asarray(mask)))

def engraving(draw_fn, w, h, bg=CREAM, cut=True, angle=35, spacing=7):
    """draw_fn(d) dessine un masque blanc ; on obtient hachures + contour, sur un papier découpé."""
    m = Image.new("L", (w * SS, h * SS), 0); d = ImageDraw.Draw(m); draw_fn(d, SS)
    m = m.resize((w, h), Image.LANCZOS)
    edge = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3))
    hm = hatch_mask(m, spacing, angle)
    if cut == "shape":  # silhouette découpée dans du papier crème
        pad = 30; im = Image.new("RGBA", (w + 2 * pad + 40, h + 2 * pad + 40), (0, 0, 0, 0))
        big = Image.new("L", im.size, 0); big.paste(m.filter(ImageFilter.MaxFilter(9)), (pad + 20, pad + 20))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(big.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)))
        sh = sh.transform(sh.size, Image.AFFINE, (1, 0, -6, 0, 1, -9)); im = Image.alpha_composite(im, sh)
        pc = Image.new("RGBA", im.size, bg + (0,)); pc.putalpha(big); im = Image.alpha_composite(im, grain(pc, 10))
    elif cut:
        im, pad = paper(w + 40, h + 40, bg, 9)
    else:
        im, pad = Image.new("RGBA", (w + 100, h + 100), (0, 0, 0, 0)), 30
    ox, oy = pad + 20, pad + 20
    ink = Image.new("RGBA", (w, h), INK + (0,)); ink.putalpha(Image.fromarray(np.maximum(np.asarray(hm), np.asarray(edge))))
    im.alpha_composite(ink, (ox, oy))
    return im

def gold_disc(r):
    im = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 20 + 2 * r, 20 + 2 * r], fill=GOLD); return grain(im, 14)

def sunburst(r, n=28):
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + .5) / n
        d.polygon([(r, r), (r + r * math.cos(a0), r + r * math.sin(a0)), (r + r * math.cos(a1), r + r * math.sin(a1))], fill=(255, 200, 40, 70))
    return im

# ---------- illustrations (masques blancs)
def eye_fn(d, k):
    d.ellipse([20 * k, 100 * k, 520 * k, 360 * k], fill=255); d.ellipse([170 * k, 130 * k, 370 * k, 330 * k], fill=0)
    d.ellipse([205 * k, 165 * k, 335 * k, 295 * k], fill=255); d.ellipse([245 * k, 205 * k, 295 * k, 255 * k], fill=0)
def scissors_fn(d, k):
    d.ellipse([20 * k, 300 * k, 180 * k, 460 * k], fill=255); d.ellipse([60 * k, 340 * k, 140 * k, 420 * k], fill=0)
    d.ellipse([220 * k, 330 * k, 380 * k, 490 * k], fill=255); d.ellipse([260 * k, 370 * k, 340 * k, 450 * k], fill=0)
    d.polygon([(150 * k, 320 * k), (200 * k, 300 * k), (480 * k, 20 * k), (460 * k, 10 * k)], fill=255)
    d.polygon([(250 * k, 340 * k), (220 * k, 290 * k), (520 * k, 90 * k), (530 * k, 110 * k)], fill=255)
def envelope_fn(d, k):
    d.rectangle([20 * k, 120 * k, 520 * k, 420 * k], fill=255); d.line([(20 * k, 120 * k), (270 * k, 300 * k), (520 * k, 120 * k)], fill=0, width=10 * k)
    # ailes
    for s in (-1, 1):
        cx = 270 + s * 250
        for i in range(5): d.polygon([(cx * k, (150 + i * 8) * k), ((cx + s * (150 + i * 30)) * k, (40 + i * 40) * k), ((cx + s * (90 + i * 30)) * k, (110 + i * 40) * k)], fill=255)
def frame_fn(d, k):
    d.rectangle([10 * k, 10 * k, 510 * k, 650 * k], fill=255); d.rectangle([60 * k, 60 * k, 460 * k, 600 * k], fill=0)
    d.ellipse([140 * k, 140 * k, 380 * k, 380 * k], fill=255); d.rectangle([170 * k, 390 * k, 350 * k, 600 * k], fill=255)
def watch_fn(d, k):
    d.ellipse([20 * k, 80 * k, 340 * k, 400 * k], fill=255); d.ellipse([50 * k, 110 * k, 310 * k, 370 * k], fill=0)
    d.rectangle([165 * k, 20 * k, 195 * k, 85 * k], fill=255); d.ellipse([150 * k, 0, 210 * k, 40 * k], fill=255)
    d.line([(180 * k, 240 * k), (180 * k, 140 * k)], fill=255, width=12 * k); d.line([(180 * k, 240 * k), (250 * k, 270 * k)], fill=255, width=12 * k)
def pen_fn(d, k):
    d.polygon([(40 * k, 560 * k), (90 * k, 470 * k), (430 * k, 40 * k), (480 * k, 80 * k), (140 * k, 510 * k)], fill=255)
    d.polygon([(40 * k, 560 * k), (60 * k, 520 * k), (80 * k, 540 * k)], fill=0)
def film_fn(d, k):
    d.rectangle([0, 0, 900 * k, 220 * k], fill=255)
    for i in range(14): d.rectangle([(20 + i * 64) * k, 14 * k, (54 + i * 64) * k, 40 * k], fill=0); d.rectangle([(20 + i * 64) * k, 180 * k, (54 + i * 64) * k, 206 * k], fill=0)
    for i in range(4): d.rectangle([(30 + i * 220) * k, 60 * k, (220 + i * 220) * k, 160 * k], fill=0)

def stamp(txt, r=130, col=GOLD):
    im = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 20
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,)); d.ellipse([c - r + 14, c - r + 14, c + r - 14, c + r - 14], outline=INK, width=5)
    d.text((c, c), txt, font=PBL(int(r * .42)), fill=INK, anchor="mm")
    im = grain(im, 16); return im.rotate(-12, resample=Image.BICUBIC, expand=True)

def logo():
    t = "<HM/>"; f = MB(64); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(t, font=f)
    im, pad = paper(int(tw + 70), 110, GOLD, 6); ImageDraw.Draw(im).text((pad + 35, pad + 55), t, font=f, fill=INK, anchor="lm"); return im

def crossed(img, col=GOLD):
    im = img.copy(); d = ImageDraw.Draw(im); w, h = im.size
    d.line([(40, h * .62), (w - 40, h * .38)], fill=col, width=18); return im

def code_note():
    lines = ["for piece in collage:", "    piece.move(word)", "    scissors.cut()"]
    im, pad = paper(700, 230, (244, 238, 222), 8); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((pad + 30, pad + 40 + i * 58), l, font=MB(40), fill=INK)
    return im

# ---------- fond
def background():
    base = Image.new("RGBA", (W, H), (26, 24, 22, 255)); base = grain(base, 12)
    d = ImageDraw.Draw(base)
    for i in range(7):  # papiers déchirés sombres en couches
        w, h = int(rng.uniform(500, 900)), int(rng.uniform(200, 420))
        p, pad = paper(w, h, tuple(int(c) for c in rng.uniform(34, 52, 3)), 18, shadow=True)
        p = p.rotate(rng.uniform(-14, 14), resample=Image.BICUBIC, expand=True)
        base.alpha_composite(p, (int(rng.uniform(-200, W - 300)), int(rng.uniform(-100, H - 200))))
    # trame demi-teinte
    ht = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(ht)
    for y in range(0, H, 22):
        for x in range(0, W, 22):
            r = 4 * (0.5 + 0.5 * math.sin(x * .004 + y * .003))
            hd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 10))
    base = Image.alpha_composite(base, ht)
    return np.asarray(base.convert("RGB")).copy()

# ---------- moteur stop-motion
def paste(dst, spr, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    a = spr
    if abs(scale - 1) > .005 or abs(rot) > .05:
        h, w = a.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        cos, sin = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * sin + w * cos) + 2, int(h * cos + w * sin) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    h, w = a.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s = a[ya - y0:yb - y0, xa - x0:xb - x0]; al = s[..., 3:4].astype(np.float32) / 255 * alpha
    dst[ya:yb, xa:xb] = (dst[ya:yb, xa:xb] * (1 - al) + s[..., :3] * al).astype(np.uint8)

def step(t, fps=12): return math.floor(t * fps) / fps  # quantification « stop-motion »
def jit(seed, t, amp=1.2):
    k = math.floor(t * 12); r = np.random.default_rng(seed * 1000 + k); return r.uniform(-amp, amp)

class E:
    def __init__(s, img, x, y, t, anim="slap", rot=0, dur=0.35, sfx="paper", path=None, wob=1.0):
        s.a = np.asarray(img.convert("RGBA")); s.x, s.y, s.t, s.anim, s.rot, s.dur, s.sfx, s.path, s.wob = x, y, t, anim, rot, dur, sfx, path, wob
        s.seed = int(rng.integers(1, 10 ** 6))
    def draw(s, dst, lt):
        lt = step(lt)
        if lt < s.t: return
        p = min(1, (lt - s.t) / s.dur); x, y, sc, al = s.x, s.y, 1.0, 1.0; r = s.rot + jit(s.seed, lt, s.wob)
        if s.anim == "slap": sc = 1 + (1 - p) * .35; al = min(1, p * 3)
        elif s.anim == "slide": x = s.x + (1 - p) ** 2 * (-W if s.x < W / 2 else W)
        elif s.anim == "drop": y = s.y - (1 - p) ** 2 * 900
        elif s.anim == "fly" and s.path:
            q = min(1, (lt - s.t) / s.dur); (x0, y0), (x1, y1) = s.path; x = x0 + (x1 - x0) * q; y = y0 + (y1 - y0) * q - math.sin(q * math.pi) * 160
        elif s.anim == "swing": r = s.rot + math.sin((lt - s.t) * 3.2 + s.seed % 7) * 16
        elif s.anim == "float": y = s.y + math.sin((lt - s.t) * 2 + s.seed % 5) * 10
        paste(dst, s.a, x + jit(s.seed + 1, lt, 2 * s.wob), y + jit(s.seed + 2, lt, 2 * s.wob), al, sc, r)

class Split:
    """Une image qui se sépare en couches (parallaxe)."""
    def __init__(s, layers, x, y, t, dur=2.5):
        s.L = [np.asarray(l.convert("RGBA")) for l in layers]; s.x, s.y, s.t, s.dur = x, y, t, dur; s.sfx = "whoosh"
        s.off = [(-260, -330), (230, -170), (-200, 160), (240, 330)]
    def draw(s, dst, lt):
        lt = step(lt)
        if lt < s.t: return
        p = min(1, (lt - s.t) / s.dur); e = p * p * (3 - 2 * p)
        for i, a in enumerate(s.L):
            ox, oy = s.off[i % 4]; paste(dst, a, s.x + ox * e, s.y + oy * e, 1, 1 - 0.1 * e * (i % 2), (i - 1.5) * 6 * e)


# ---------- exemple minimal : 2 scènes, sans voix
if __name__ == "__main__":
    S = [[E(gold_disc(300), 540, 760, 0, "slap"), E(engraving(eye_fn, 540, 460), 540, 760, 0.0, "slap"),
          E(strip("TON TITRE", 100, rot=-3), 540, 1200, 0.6, "slide")],
         [E(engraving(scissors_fn, 540, 500, cut="shape"), 540, 700, 0.1, "drop"),
          E(strip("DECOUPE B L CODE", 80, col=GOLD, rot=2), 540, 1150, 0.8, "slide")]]
    cuts = [0, 3, 6]; bg = background(); total = cuts[-1]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "collage_demo.mp4"], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        t = k / FPS; f = bg.copy(); i = max(j for j in range(len(S)) if cuts[j] <= t)
        for e in S[i]: e.draw(f, t - cuts[i])
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print("collage_demo.mp4")
