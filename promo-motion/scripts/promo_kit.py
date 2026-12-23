"""promo_kit — Reels/Shorts « promo motion design » (fond sombre, halo doré, titres arabes
blanc/or, cartes téléphone, compteurs, faux DM, CTA) rendus entièrement en code.

Usage minimal :
    from promo_kit import *
    V = Video(dur=30)
    V.add(Text([("بغيتي ", "white"), ("تتعلم؟", "gold")], 120), 0, 4, 540, 800, enter="pop")
    V.render("out_video.mp4")          # vidéo muette
    music("music.wav", 30, bpm=120)     # musique synthétisée
    sfx_mix("music.wav", V.sfx, "mix.wav")
Polices : variable d'env PROMO_FONTS (dossier contenant Lalezar-Regular.ttf, Tajawal-ExtraBold.ttf,
Tajawal-Bold.ttf). Texte arabe : Pillow avec libraqm (features.check('raqm') doit être True).
"""
import math, os, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = os.environ.get("PROMO_FONTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))
DISPLAY, UI, UIB = "Lalezar-Regular.ttf", "Tajawal-ExtraBold.ttf", "Tajawal-Bold.ttf"
GOLD_TOP, GOLD_BOT = (255, 226, 140), (214, 150, 46)
PURPLE = ((168, 85, 247), (236, 72, 153))  # dégradé des bulles « moi »

@functools.lru_cache(None)
def font(name, size): return ImageFont.truetype(os.path.join(FD, name), size)

# ---------------------------------------------------------------- sprites (RGBA uint8)
def _grad(h, top, bot):
    t = np.linspace(0, 1, h)[:, None]
    return (np.array(top)[None, :] * (1 - t) + np.array(bot)[None, :] * t).astype(np.uint8)

def _run(text, size, style, fname):
    f = font(fname, size)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    pad = int(size * .35)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    m = np.array(m)
    rgb = np.empty((h, w, 3), np.uint8)
    if style == "gold":
        g = _grad(b - t, GOLD_TOP, GOLD_BOT)
        rgb[:] = GOLD_BOT; rgb[pad:pad + b - t] = g[:, None, :]
    elif style == "white": rgb[:] = (255, 255, 255)
    elif style == "dim": rgb[:] = (170, 165, 190)
    elif style == "red": rgb[:] = (255, 92, 92)
    else: rgb[:] = style
    return np.dstack([rgb, m]), pad

def Text(runs, size=110, fname=DISPLAY, rtl=True, glow=True, shadow=True, gap=0.0):
    """runs = [(texte, 'white'|'gold'|'dim'|(r,g,b)), ...] dans l'ordre de lecture.
    rtl=True : le premier run est placé à droite (arabe)."""
    if isinstance(runs, str): runs = [(runs, "white")]
    parts = [_run(t, size, s, fname) for t, s in runs]
    pad = parts[0][1]
    ws = [p[0].shape[1] - 2 * pad for p in parts]; h = max(p[0].shape[0] for p in parts)
    sp = int(size * gap)
    W_ = sum(ws) + sp * (len(ws) - 1) + 2 * pad
    out = np.zeros((h, W_, 4), np.uint8)
    order = list(range(len(parts)))
    x = W_ - pad if rtl else pad
    for i in order:
        spr = parts[i][0]; w = ws[i]
        x0 = x - w - pad if rtl else x - pad
        y0 = (h - spr.shape[0]) // 2
        _over(out, spr, x0, y0)
        x = x - w - sp if rtl else x + w + sp
    return decorate(out, glow=glow, shadow=shadow)

def decorate(spr, glow=True, shadow=True, blur=18):
    h, w = spr.shape[:2]; m = 26
    out = np.zeros((h + 2 * m, w + 2 * m, 4), np.uint8)
    a = np.zeros((h + 2 * m, w + 2 * m), np.uint8); a[m:m + h, m:m + w] = spr[..., 3]
    if shadow:
        s = cv2.GaussianBlur(np.roll(a, 8, 0), (0, 0), 10)
        out[..., 3] = (s * .75).astype(np.uint8)
    if glow:
        g = cv2.GaussianBlur(a, (0, 0), blur)
        gl = np.zeros_like(out); gl[..., :3] = (255, 190, 80); gl[..., 3] = (g * .28).astype(np.uint8)
        _over(out, gl, 0, 0)
    _over(out, spr, m, m)
    return out

def _over(dst, src, x, y, alpha=1.0):
    """composite src (RGBA) sur dst (RGBA ou RGB) à (x, y), en place."""
    H_, W_ = dst.shape[:2]; h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    sa = s[..., 3:4] / 255 * alpha
    d = dst[y0:y1, x0:x1].astype(np.float32)
    d[..., :3] = s[..., :3] * sa + d[..., :3] * (1 - sa)
    if dst.shape[2] == 4: d[..., 3:4] = sa * 255 + d[..., 3:4] * (1 - sa)
    dst[y0:y1, x0:x1] = d.astype(np.uint8)

def rrect(w, h, r, fill=(255, 255, 255, 255), outline=None, width=2, grad=None):
    """rectangle arrondi antialiasé (suréchantillonné x3)."""
    k = 3; im = Image.new("RGBA", (w * k, h * k))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=fill if not grad else (255, 255, 255, 255),
                        outline=outline, width=width * k)
    a = np.array(im.resize((w, h), Image.LANCZOS))
    if grad:  # dégradé horizontal (gauche→droite)
        t = np.linspace(0, 1, w)[None, :, None]
        a[..., :3] = (np.array(grad[0]) * (1 - t) + np.array(grad[1]) * t).astype(np.uint8)
    return a

def glass(w, h, r=36, tint=(255, 255, 255), op=0.07, border=0.18):
    a = rrect(w, h, r, fill=tint + (int(255 * op),), outline=tint + (int(255 * border),), width=2)
    return a

def chip(text, size=40, fg="white", bg=(255, 255, 255, 34), border=(255, 255, 255, 60), fname=UI,
         padx=None, pady=None, grad=None, icon=None):
    t, _ = _run(text, size, fg, fname); t = _trim(t)
    padx = padx or int(size * .7); pady = pady or int(size * .38)
    iw = 0
    if icon is not None: iw = icon.shape[1] + int(size * .3)
    w, h = t.shape[1] + 2 * padx + iw, t.shape[0] + 2 * pady
    c = rrect(w, h, h // 2, fill=bg, outline=border, width=2, grad=grad)
    if icon is not None: _over(c, icon, padx, (h - icon.shape[0]) // 2)
    _over(c, t, padx + iw, pady)
    return c

def _trim(a):
    ys, xs = np.where(a[..., 3] > 8)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else a

def avatar(d=64, letter="H"):
    k = 3; im = Image.new("RGBA", (d * k, d * k)); dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d * k - 1, d * k - 1), fill=(214, 150, 46, 255))
    dr.ellipse((5 * k, 5 * k, d * k - 5 * k, d * k - 5 * k), fill=(25, 18, 38, 255))
    f = font(DISPLAY, int(d * k * .55)); l, t, r, b = dr.textbbox((0, 0), letter, font=f)
    dr.text(((d * k - (r - l)) / 2 - l, (d * k - (b - t)) / 2 - t), letter, font=f, fill=GOLD_TOP + (255,))
    return np.array(im.resize((d, d), Image.LANCZOS))

def row(sprites, cx, gap=24, rtl=True):
    """positions x centrées d'une rangée de sprites (1er à droite si rtl)."""
    ws = [s.shape[1] for s in sprites]; tot = sum(ws) + gap * (len(ws) - 1)
    xs, x = [], cx + tot / 2 if rtl else cx - tot / 2
    for w in ws:
        xs.append(x - w / 2 if rtl else x + w / 2); x = x - w - gap if rtl else x + w + gap
    return xs

def handle_chip(handle, letter="H"):
    return chip(handle, 34, fg="white", icon=avatar(46, letter), bg=(255, 255, 255, 22), border=(255, 255, 255, 40))

def gold_disc(d=110, symbol="+", sym_size=None):
    k = 3; im = Image.new("RGBA", (d * k, d * k)); dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d * k - 1, d * k - 1), fill=(236, 186, 70, 255))
    dr.ellipse((6 * k, 6 * k, d * k - 6 * k, d * k - 6 * k), fill=(248, 206, 96, 255))
    f = font(DISPLAY, sym_size or int(d * k * .6)); l, t, r, b = dr.textbbox((0, 0), symbol, font=f)
    dr.text(((d * k - (r - l)) / 2 - l, (d * k - (b - t)) / 2 - t), symbol, font=f, fill=(40, 26, 10, 255))
    return decorate(np.array(im.resize((d, d), Image.LANCZOS)), shadow=True, glow=True, blur=24)

def play_icon(s=34, col=(255, 255, 255, 255)):
    k = 3; im = Image.new("RGBA", (s * k, s * k)); ImageDraw.Draw(im).polygon(
        [(4 * k, 2 * k), (s * k - 3 * k, s * k / 2), (4 * k, s * k - 2 * k)], fill=col)
    return np.array(im.resize((s, s), Image.LANCZOS))

def arrow_down(w=120, col=(255, 206, 96, 255)):
    k = 3; im = Image.new("RGBA", (w * k, w * k)); d = ImageDraw.Draw(im)
    d.line([(w * k * .2, w * k * .35), (w * k * .5, w * k * .65), (w * k * .8, w * k * .35)], fill=col, width=int(w * k * .12), joint="curve")
    return decorate(np.array(im.resize((w, w), Image.LANCZOS)), shadow=False, glow=True)

def phone_card(img_path, w=300, label=None, rot=0.0, badge=None):
    """vignette 9:16 arrondie avec bord + chip en bas (ex. vues / format)."""
    h = int(w * 16 / 9); im = Image.open(img_path).convert("RGB")
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
    b = 8; card = rrect(w + 2 * b, h + 2 * b, 34, fill=(245, 240, 255, 255))
    mask = rrect(w, h, 28)[..., 3]
    card[b:b + h, b:b + w, :3] = (np.array(im) * (mask[..., None] / 255) + card[b:b + h, b:b + w, :3] * (1 - mask[..., None] / 255)).astype(np.uint8)
    out = np.zeros((card.shape[0] + 60, card.shape[1], 4), np.uint8); _over(out, card, 0, 0)
    if label:
        c = chip(label, 34, fg="white", bg=(14, 10, 24, 235), border=(255, 255, 255, 70), icon=play_icon(26))
        _over(out, c, (out.shape[1] - c.shape[1]) // 2, out.shape[0] - c.shape[0] - 4)
    if badge:
        g = gold_disc(96, badge)
        big = np.zeros((out.shape[0] + 60, out.shape[1], 4), np.uint8); _over(big, out, 0, 60)
        _over(big, g, (big.shape[1] - g.shape[1]) // 2, 0); out = big
    out = decorate(out, glow=False, shadow=True)
    if rot:
        im = Image.fromarray(out).rotate(rot, Image.BICUBIC, expand=True); out = np.array(im)
    return out

def bubble(text, me=False, size=44, maxw=640):
    t, _ = _run(text, size, "white", UIB); t = _trim(t)
    px, py = 34, 24
    w, h = min(maxw, t.shape[1] + 2 * px), t.shape[0] + 2 * py
    if me: c = rrect(w, h, 30, grad=PURPLE)
    else: c = rrect(w, h, 30, fill=(48, 44, 62, 255))
    _over(c, t, (w - t.shape[1]) // 2, py); return c

def button_bubble(text, size=40, w=520):
    t, _ = _run(text, size, "white", UIB); t = _trim(t)
    c = rrect(w, t.shape[0] + 50, 22, fill=(70, 66, 88, 255))
    _over(c, t, (w - t.shape[1]) // 2, 25); return c

# ---------------------------------------------------------------- animation
def ease_out_back(x, s=1.7): x -= 1; return 1 + x * x * ((s + 1) * x + s)
def ease_out(x): return 1 - (1 - x) ** 3
def clamp(x): return max(0.0, min(1.0, x))

class El:
    """un élément affiché entre t0 et t1, centré en (x, y).
    enter : pop | rise | drop | fade | left | right | zoom | none ; exit : fade | none."""
    def __init__(self, spr, t0, t1, x, y, enter="pop", dur=0.45, exit="fade", float_amp=0, sfx=None, z=0):
        self.spr, self.t0, self.t1, self.x, self.y = spr, t0, t1, x, y
        self.enter, self.dur, self.exit, self.float_amp, self.z = enter, dur, exit, float_amp, z
        self.sfx = sfx
    def sprite(self, t): return self.spr(t) if callable(self.spr) else self.spr
    def draw(self, frame, t):
        if t < self.t0 or t >= self.t1: return
        p = clamp((t - self.t0) / self.dur); a, sc, dx, dy = 1.0, 1.0, 0, 0
        e = self.enter
        if e == "pop": sc = 0.35 + 0.65 * ease_out_back(p); a = clamp(p * 3)
        elif e == "zoom": sc = 1.6 - 0.6 * ease_out(p); a = clamp(p * 2)
        elif e == "rise": dy = 90 * (1 - ease_out(p)); a = clamp(p * 2)
        elif e == "drop": dy = -90 * (1 - ease_out(p)); a = clamp(p * 2)
        elif e == "left": dx = -700 * (1 - ease_out(p)); a = clamp(p * 2)
        elif e == "right": dx = 700 * (1 - ease_out(p)); a = clamp(p * 2)
        elif e == "fade": a = p
        q = clamp((self.t1 - t) / 0.25)
        if self.exit == "fade" and q < 1: a *= q; sc *= 0.9 + 0.1 * q
        if self.float_amp: dy += self.float_amp * math.sin((t - self.t0) * 2.2 + self.x * .01)
        spr = self.sprite(t)
        if abs(sc - 1) > 1e-3:
            nw, nh = max(1, int(spr.shape[1] * sc)), max(1, int(spr.shape[0] * sc))
            spr = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        _over(frame, spr, int(self.x + dx - spr.shape[1] / 2), int(self.y + dy - spr.shape[0] / 2), a)

def Counter(t0, t1, v0, v1, size=230, style="gold", fmt="{:,}", suffix="", ticks=True):
    """sprite dynamique : nombre qui défile de v0 à v1 entre t0 et t1."""
    cache = {}
    def f(t):
        p = ease_out(clamp((t - t0) / (t1 - t0)))
        s = fmt.format(int(round(v0 + (v1 - v0) * p))) + suffix
        if s not in cache: cache[s] = Text([(s, style)], size, rtl=False)
        return cache[s]
    f.ticks = [(t0 + (t1 - t0) * i / 14) for i in range(14)] if ticks else []
    return f

def Progress(t0, t1, w=820, h=26, col0=(255, 226, 140), col1=(214, 150, 46)):
    base = rrect(w, h, h // 2, fill=(255, 255, 255, 30))
    full = rrect(w, h, h // 2, grad=(col1, col0))
    def f(t):
        p = ease_out(clamp((t - t0) / (t1 - t0))); o = base.copy(); k = int(w * p)
        if k > h:  # remplit de droite à gauche (RTL)
            seg = full.copy(); seg[:, :w - k, 3] = 0; _over(o, seg, 0, 0)
        return decorate(o, shadow=False, glow=True, blur=10)
    return f

def Typing(t0, d=0.6):
    """bulle « … » qui pulse."""
    def f(t):
        c = rrect(150, 76, 34, fill=(48, 44, 62, 255))
        for i in range(3):
            k = 0.5 + 0.5 * math.sin((t - t0) * 9 - i * 1.1)
            cv2.circle(c, (45 + i * 30, 38), 8, (200, 196, 220, int(120 + 135 * k)), -1, cv2.LINE_AA)
        return c
    return f

# ---------------------------------------------------------------- fond
def background(seed=3):
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    base = np.zeros((H, W, 3), np.float32)
    top, bot = np.array([18, 14, 34]), np.array([9, 7, 18])
    base[:] = (top * (1 - y) + bot * y)[..., None, :][:, 0][:, None, :]
    vig = 1 - 0.55 * (((x - .5) ** 2) * 1.6 + ((y - .45) ** 2)) ** .9
    base *= np.clip(vig, 0.35, 1)[..., None]
    # stries diagonales très légères
    yy, xx = np.mgrid[0:H, 0:W]
    stripes = (np.sin((xx * .7 + yy) * 0.035) > 0.985).astype(np.float32) * 4
    base += stripes[..., None]
    grains = [np.clip(base + rng.normal(0, 3.2, (H, W, 1)), 0, 255).astype(np.uint8) for _ in range(4)]
    return grains

def glow_layer():
    s = 4; g = np.zeros((H // s, W // s), np.float32)
    cv2.circle(g, (W // s // 2, H // s // 2), int(W / s * .30), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), W / s * .22)
    g = cv2.resize(g, (W * 2, H * 2)); g /= g.max()
    col = np.array([220, 150, 55], np.float32)  # or chaud
    return (g[..., None] * col * 0.26).astype(np.uint8)

class Video:
    def __init__(self, dur=30, bg_seed=3, glow_path=None):
        self.dur, self.els, self.sfx = dur, [], []
        self.bgs = background(bg_seed); self.glow = glow_layer()
        # trajectoire du halo : liste de (t, x, y) interpolée
        self.glow_path = glow_path or [(0, 540, 820), (dur, 540, 820)]
        self.flashes = []
    def add(self, spr, t0, t1, x, y, enter="pop", sfx="auto", **kw):
        e = El(spr, t0, t1, x, y, enter=enter, **kw); self.els.append(e)
        s = {"pop": "pop", "zoom": "whoosh", "left": "whoosh", "right": "whoosh", "rise": "swish", "drop": "swish"}.get(enter) if sfx == "auto" else sfx
        if s: self.sfx.append((t0, s))
        if callable(spr) and getattr(spr, "ticks", None): self.sfx += [(tt, "tick") for tt in spr.ticks]
        return e
    def flash(self, t, d=0.18): self.flashes.append((t, d)); self.sfx.append((t, "hit"))
    def _glow_pos(self, t):
        P = self.glow_path
        for (a, x0, y0), (b, x1, y1) in zip(P, P[1:]):
            if a <= t <= b:
                p = (t - a) / max(1e-6, b - a); p = p * p * (3 - 2 * p)
                return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        return P[-1][1], P[-1][2]
    def frame(self, t):
        f = self.bgs[int(t * 12) % 4].copy()
        gx, gy = self._glow_pos(t); br = 0.85 + 0.15 * math.sin(t * 1.3)
        x0, y0 = int(W - gx), int(H - gy)
        g = self.glow[y0:y0 + H, x0:x0 + W]
        f = cv2.add(f, (g * br).astype(np.uint8))
        for e in sorted(self.els, key=lambda e: e.z): e.draw(f, t)
        for ft, d in self.flashes:
            if ft <= t < ft + d:
                k = 1 - (t - ft) / d; f = cv2.addWeighted(f, 1, np.full_like(f, 255), 0.25 * k, 0)
        return f
    def still(self, t, path): Image.fromarray(self.frame(t)).save(path, quality=92)
    def render(self, path, crf=19):
        tmp = path[:-4] + ".part.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(self.dur * FPS)): p.stdin.write(self.frame(i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(tmp, path)

# ---------------------------------------------------------------- audio (synthèse)
SR = 48000
def _env(L, a=0.005, r=0.2):
    t = np.arange(L) / SR; return (np.minimum(1, t / a) * np.exp(-t / r)).astype(np.float32)

def music(path, dur, bpm=120, seed=7, chords=((57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)), drop=4.0):
    """musique « promo » sombre : pad + sub-basse + kick/clap/hats avec sidechain. drop = début des drums."""
    import soundfile as sf
    rng = np.random.default_rng(seed); n = int(dur * SR); out = np.zeros(n, np.float32)
    beat = 60 / bpm; bar = 4 * beat; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    t_all = np.arange(n) / SR
    for i in range(int(dur / bar) + 1):
        ch = chords[i % len(chords)]; s0 = int(i * bar * SR); L = min(n - s0, int(bar * SR))
        if L <= 0: break
        t = np.arange(L) / SR; e = np.minimum(1, t / 0.3) * np.minimum(1, (bar - t) / 0.2)
        pad = sum(np.sin(2 * np.pi * hz(m + 12) * t * (1 + d)) for m in ch for d in (-0.003, 0.003)) / 6
        pad += 0.35 * sum(np.sin(2 * np.pi * hz(m + 24) * t) for m in ch) / 3
        out[s0:s0 + L] += (pad * e * 0.16).astype(np.float32)
        sub = np.sin(2 * np.pi * hz(ch[0] - 12) * t) * e
        out[s0:s0 + L] += (sub * 0.22 * (t_all[s0:s0 + L] >= drop)).astype(np.float32)
    duck = np.ones(n, np.float32)
    k = 0
    while k * beat < dur:
        tb = k * beat; i = int(tb * SR)
        if tb >= drop:
            L = min(n - i, int(0.45 * SR)); t = np.arange(L) / SR
            f = 50 + 110 * np.exp(-t * 28)
            out[i:i + L] += (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(L, .001, .22) * 0.55)
            dl = min(n - i, int(0.25 * SR)); duck[i:i + dl] = np.minimum(duck[i:i + dl], 0.45 + 0.55 * np.linspace(0, 1, dl))
            if k % 2 == 1:  # clap
                L = min(n - i, int(0.25 * SR)); x = rng.standard_normal(L).astype(np.float32)
                x -= np.convolve(x, np.ones(6) / 6, "same"); out[i:i + L] += x * _env(L, .001, .07) * 0.22
            for h in (0, 0.5):  # hats
                j = int((tb + h * beat) * SR); L = min(n - j, int(0.05 * SR))
                if L > 0:
                    x = rng.standard_normal(L).astype(np.float32); x -= np.convolve(x, np.ones(3) / 3, "same")
                    out[j:j + L] += x * _env(L, .0005, .015) * (0.09 if h else 0.06)
        k += 1
    out *= duck
    fade = np.ones(n, np.float32); fade[:int(.4 * SR)] = np.linspace(0, 1, int(.4 * SR)); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
    sf.write(path, out * fade, SR)

def _sfx(kind, rng):
    if kind == "pop":
        L = int(.1 * SR); t = np.arange(L) / SR; f = 1100 - 700 * t / .1
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(L, .002, .03) * .32
    if kind in ("whoosh", "swish"):
        d = .5 if kind == "whoosh" else .3; L = int(d * SR); x = rng.standard_normal(L)
        y = np.convolve(x, np.ones(30) / 30, "same") - np.convolve(x, np.ones(300) / 300, "same")
        return y * np.sin(np.linspace(0, np.pi, L)) ** 2 * (.7 if kind == "whoosh" else .45)
    if kind == "tick":
        L = int(.03 * SR); t = np.arange(L) / SR; return np.sin(2 * np.pi * 2400 * t) * _env(L, .0005, .006) * .18
    if kind == "ding":
        L = int(.8 * SR); t = np.arange(L) / SR
        return (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1976 * t)) * _env(L, .003, .28) * .2
    if kind == "msg":  # notif message (deux notes)
        L = int(.12 * SR); t = np.arange(L) / SR; a = np.sin(2 * np.pi * 880 * t) * _env(L, .002, .05)
        b = np.sin(2 * np.pi * 1320 * t) * _env(L, .002, .07)
        return np.concatenate([a, b]) * .25
    if kind == "hit":
        L = int(.6 * SR); t = np.arange(L) / SR; f = 130 * np.exp(-t * 6) + 38
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(L, .002, .2) + rng.standard_normal(L) * _env(L, .001, .03) * .3) * .6
    if kind == "riser":
        L = int(1.0 * SR); x = rng.standard_normal(L); y = x - np.convolve(x, np.ones(12) / 12, "same")
        return y * np.linspace(0, 1, L) ** 2 * .25
    raise ValueError(kind)

def sfx_mix(music_path, events, out_path, voice=None, music_gain=0.8):
    """mixe la musique + effets (events = [(t, kind)]) (+ voix optionnelle avec ducking), loudnorm -14 LUFS."""
    import soundfile as sf
    rng = np.random.default_rng(11)
    m, _ = sf.read(music_path, dtype="float32"); n = len(m); out = m * music_gain
    for t, k in events:
        s = _sfx(k, rng).astype(np.float32); i = int(t * SR); j = min(n, i + len(s))
        if i < n: out[i:j] += s[:j - i]
    if voice:
        tmpv = out_path + ".v.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-ar", str(SR), "-ac", "1", tmpv], check=True)
        v, _ = sf.read(tmpv, dtype="float32"); v = v[:n]; os.remove(tmpv)
        va = np.convolve(np.abs(np.pad(v, (0, n - len(v)))), np.ones(4800) / 4800, "same")
        duck = np.convolve(np.where(va > .01, .4, 1.0), np.ones(9600) / 9600, "same")
        out = out * duck; out[:len(v)] += v
    out /= max(1.0, np.abs(out).max() / .97)
    tmp = out_path + ".raw.wav"; sf.write(tmp, out, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), out_path], check=True)
    os.remove(tmp)

def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
