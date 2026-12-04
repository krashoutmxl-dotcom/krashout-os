# Krashout reels v2: transiciones, cortes al ritmo, beat original y efectos de sonido
import sys, subprocess, os, json, math, random, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
W, H, FPS, SR = 1080, 1920, 30, 44100
SHOP = '/home/claude/krashout-os/shop/'
GF = '/usr/share/fonts/truetype/google-fonts/ofl/'
F_TITLE = GF + 'anton/Anton-Regular.ttf'
F_CAP = GF + 'archivoblack/ArchivoBlack-Regular.ttf'
FCAP = ImageFont.truetype(F_CAP, 70)
FTAG = ImageFont.truetype(F_CAP, 40)
LOGO = Image.open(SHOP + 'logo/krashout-metal.png').convert('RGBA')
OUT = '/home/claude/reels/out2/'
os.makedirs(OUT, exist_ok=True)

def ease(k): return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, k)))
def out_back(k):
    k = max(0, min(1, k)); c = 1.9
    return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------- color ----------
def grade(im, g):
    if not g: return im
    a = np.asarray(im).astype(np.float32) / 255
    if g == 'neon':   # Vice City: magentas y cianes, sombras azules
        r, gg, b = a[..., 0], a[..., 1], a[..., 2]
        l = 0.3 * r + 0.59 * gg + 0.11 * b
        r2 = np.clip(r * 1.15 + 0.08 * (1 - l), 0, 1); g2 = np.clip(gg * 0.9, 0, 1); b2 = np.clip(b * 1.2 + 0.12 * (1 - l), 0, 1)
        a = np.stack([r2, g2, b2], -1); a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1)
    elif g == 'bw':
        l = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]); l = np.clip((l - 0.5) * 1.25 + 0.5, 0, 1)
        a = np.stack([l, l, l], -1)
    elif g == 'warm':
        a = np.clip(a * np.array([1.06, 1.0, 0.9]) + np.array([0.02, 0.01, 0]), 0, 1)
    elif g == 'film':
        a = np.clip((a - 0.5) * 1.08 + 0.5, 0.04, 0.97) * np.array([1.03, 1.0, 0.95])
    return Image.fromarray((a * 255).astype(np.uint8))

SCAN = None
def scanlines():
    global SCAN
    if SCAN is None:
        a = np.zeros((H, W, 4), np.uint8); a[::4, :, 3] = 38
        SCAN = Image.fromarray(a, 'RGBA')
    return SCAN

# ---------- fuentes de imagen ----------
Z = 1.18  # margen para zoom/paneo
def load_cover(p, g=None):
    im = Image.open(p).convert('RGB'); tw, th = int(W * Z), int(H * Z)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - tw) // 2; y = (im.height - th) // 2
    return grade(im.crop((x, y, x + tw, y + th)), g)

def load_blurfit(p, g=None):
    im = Image.open(p).convert('RGB'); tw, th = int(W * Z), int(H * Z)
    r = max(tw / im.width, th / im.height)
    bg = im.resize((int(im.width * r) + 1, int(im.height * r) + 1)).crop((0, 0, tw, th)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    r2 = tw * 0.98 / im.width; fg = im.resize((int(im.width * r2), int(im.height * r2)), Image.LANCZOS)
    bg.paste(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
    return grade(bg, g)

def load_solid(color):
    return Image.new('RGB', (int(W * Z), int(H * Z)), tuple(color))

def motion(base, u, mv, beat_pulse=0.0):
    # u 0..1 dentro de la escena
    f = 1.0; dx = dy = 0
    if mv == 'zin': f = 1 + 0.15 * ease(u)
    elif mv == 'zout': f = 1.15 - 0.15 * ease(u)
    elif mv == 'left': f = 1.06; dx = (0.5 - u) * 0.1
    elif mv == 'right': f = 1.06; dx = (u - 0.5) * 0.1
    elif mv == 'up': f = 1.06; dy = (0.5 - u) * 0.1
    elif mv == 'down': f = 1.06; dy = (u - 0.5) * 0.1
    elif mv == 'still': f = 1.0
    f *= 1 + beat_pulse
    cw, ch = int(W * Z / f), int(H * Z / f)
    x = int((base.width - cw) / 2 + dx * base.width); y = int((base.height - ch) / 2 + dy * base.height)
    x = max(0, min(base.width - cw, x)); y = max(0, min(base.height - ch, y))
    return base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)

# ---------- recortes (cutout sobre fondo) ----------
def prep_fg(p, width_frac):
    fg = Image.open(p).convert('RGBA'); w = int(W * width_frac)
    fg = fg.resize((w, int(fg.height * w / fg.width)), Image.LANCZOS)
    if fg.height > H * 0.62:
        h = int(H * 0.62); fg = fg.resize((int(fg.width * h / fg.height), h), Image.LANCZOS)
    sh = Image.new('RGBA', (fg.width + 120, fg.height + 120), (0, 0, 0, 0))
    a = fg.split()[3].point(lambda v: int(v * 0.55))
    blk = Image.new('RGBA', fg.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.paste(blk, (60, 90), blk); sh = sh.filter(ImageFilter.GaussianBlur(28))
    return fg, sh

def comp_fg(img, fg, sh, lt, u):
    k = out_back(lt / 0.35); s = 0.55 + 0.45 * k
    bob = math.sin(u * math.pi * 2) * 18
    rot = math.sin(u * math.pi * 1.5) * 3
    f2 = fg.resize((max(1, int(fg.width * s)), max(1, int(fg.height * s))), Image.BILINEAR).rotate(rot, Image.BILINEAR, expand=True)
    s2 = sh.resize((max(1, int(sh.width * s)), max(1, int(sh.height * s))), Image.BILINEAR)
    cx, cy = W // 2, int(H * 0.52 + bob)
    img.paste(s2, (cx - s2.width // 2, cy - s2.height // 2 + 30), s2)
    img.paste(f2, (cx - f2.width // 2, cy - f2.height // 2), f2)

# ---------- texto ----------
def fit_font(path, text, maxw, size):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if max(f.getlength(l) for l in text.split('\n')) <= maxw: return f
        size -= 6
    return ImageFont.truetype(path, size)

def title_img(text, color=(255, 255, 255), box=None, size=170):
    f = fit_font(F_TITLE, text, W - 120, size)
    lines = text.split('\n'); lh = int(f.size * 1.08)
    wmax = int(max(f.getlength(l) for l in lines)) + 80
    im = Image.new('RGBA', (wmax, lh * len(lines) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = f.getlength(l); x = (wmax - lw) / 2; y = 20 + i * lh
        if box:
            d.rectangle((x - 22, y + f.size * 0.08, x + lw + 22, y + f.size * 1.12), fill=box)
            d.text((x, y), l, font=f, fill=color)
        else:
            d.text((x, y), l, font=f, fill=color, stroke_width=10, stroke_fill=(0, 0, 0))
    return im

def draw_title(img, timg, lt, y, style='punch'):
    if style == 'punch':
        k = lt / 0.18; s = 1.6 - 0.6 * out_back(k) if k < 1 else 1.0
    else:
        s = 1.0
    t = timg if abs(s - 1) < 0.01 else timg.resize((max(1, int(timg.width * s)), max(1, int(timg.height * s))), Image.BILINEAR)
    img.paste(t, ((W - t.width) // 2, int(y - t.height / 2)), t)

def caption(img, text, prog, y):
    d = ImageDraw.Draw(img); words = text.split(); k = min(len(words) - 1, int(prog * len(words)))
    lines = []; cur = []
    for i, w in enumerate(words):
        test = ' '.join(x for x, _ in cur + [(w, i)])
        if cur and d.textlength(test, font=FCAP) > W - 160: lines.append(cur); cur = []
        cur.append((w, i))
    lines.append(cur); yy = y
    for ln in lines:
        lw = d.textlength(' '.join(w for w, _ in ln), font=FCAP); x = (W - lw) / 2
        for w, i in ln:
            ww = d.textlength(w, font=FCAP)
            if i == k:
                d.rounded_rectangle((x - 12, yy - 4, x + ww + 12, yy + 96), 12, fill=(210, 38, 26))
                d.text((x, yy), w, font=FCAP, fill=(255, 255, 255))
            elif i < k:
                d.text((x, yy), w, font=FCAP, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
            x += ww + d.textlength(' ', font=FCAP)
        yy += 104

def tag(img):
    d = ImageDraw.Draw(img); t = '@krashoutco'
    d.text(((W - d.textlength(t, font=FTAG)) / 2, H - 200), t, font=FTAG, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))

# ---------- transiciones ----------
def hblur(im, amt):
    if amt < 0.05: return im
    w = max(8, int(W / (1 + amt * 30)))
    return im.resize((w, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
def vblur(im, amt):
    if amt < 0.05: return im
    h = max(8, int(H / (1 + amt * 30)))
    return im.resize((W, h), Image.BILINEAR).resize((W, H), Image.BILINEAR)

TRD = {'whip': 0.24, 'slide': 0.26, 'zoom': 0.22, 'flash': 0.2, 'glitch': 0.22, 'cut': 0, 'spin': 0.28, 'shake': 0.25}
def transition(tr, prev, cur, k, seed):
    e = ease(k); b = math.sin(math.pi * k)
    if tr == 'whip':
        c = Image.new('RGB', (W, H)); dx = int(e * W)
        c.paste(prev, (-dx, 0)); c.paste(cur, (W - dx, 0)); return hblur(c, b)
    if tr == 'slide':
        c = Image.new('RGB', (W, H)); dy = int(e * H)
        c.paste(prev, (0, -dy)); c.paste(cur, (0, H - dy)); return vblur(c, b)
    if tr == 'zoom':
        s = 1.45 - 0.45 * e; cw, ch = int(W / s), int(H / s)
        z = cur.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        if k < 0.35: z = Image.blend(z, Image.new('RGB', (W, H), 'white'), 0.7 * (1 - k / 0.35))
        return z
    if tr == 'flash':
        return Image.blend(cur, Image.new('RGB', (W, H), 'white'), 0.9 * (1 - e))
    if tr == 'glitch':
        rnd = random.Random(seed + int(k * 10)); src = prev if k < 0.4 else cur
        a = np.asarray(src).copy(); off = int(40 * (1 - k)) + 6
        a[..., 0] = np.roll(a[..., 0], off, 1); a[..., 2] = np.roll(a[..., 2], -off, 1)
        for _ in range(7):
            y0 = rnd.randint(0, H - 120); hh = rnd.randint(20, 140); a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], rnd.randint(-160, 160), 1)
        return Image.fromarray(a)
    if tr == 'spin':
        ang = (1 - e) * 30 * (1 if seed % 2 else -1); ra = math.radians(abs(ang))
        s = math.cos(ra) + (H / W) * math.sin(ra) + 0.02
        c = cur.rotate(ang, Image.BILINEAR); cw, ch = int(W / s), int(H / s)
        c = c.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        return hblur(c, b * 0.6)
    if tr == 'shake':
        rnd = random.Random(seed + int(k * 30)); amp = int(40 * (1 - k))
        c = cur.copy(); return ImageOps.expand(c, 60).crop((60 + rnd.randint(-amp, amp), 60 + rnd.randint(-amp, amp), 60 + W + rnd.randint(-amp, amp), 60 + H + rnd.randint(-amp, amp))).resize((W, H))
    return cur

# ---------- endcard ----------
ENDBG = None
def endcard(t, glow=(150, 20, 20)):
    global ENDBG
    if ENDBG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.42) ** 2) / (H * 0.55)
        g = np.clip(1 - r, 0, 1)[..., None] ** 2
        a = np.array([12, 11, 10]) + g * np.array(glow); ENDBG = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = ENDBG.copy(); k = t / 0.2; s = 1.7 - 0.7 * out_back(k) if k < 1 else 1.0
    lw = int(820 * s); lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    img.paste(lg, ((W - lw) // 2, (H - lg.height) // 2 - 160), lg)
    d = ImageDraw.Draw(img)
    if t > 0.35:
        al = min(1, (t - 0.35) / 0.25)
        for i, (s_, f) in enumerate([('PIDE POR WHATSAPP', ImageFont.truetype(F_TITLE, 96)), ('@krashoutco · link en bio', FTAG)]):
            tw = d.textlength(s_, font=f); col = tuple(int(240 * al) for _ in range(3))
            d.text(((W - tw) / 2, H // 2 + 150 + i * 130), s_, font=f, fill=col)
    if k < 1:
        img = Image.blend(img, Image.new('RGB', (W, H), 'white'), 0.6 * (1 - k))
    return img

# ---------- audio ----------
def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def kick(): n = int(0.45 * SR); t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t / 0.04); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16))
def clap(rng):
    n = int(0.22 * SR); x = rng.standard_normal(n); x = np.diff(x, prepend=0)
    e = env(n, 0.001, 0.06) + 0.6 * np.concatenate([np.zeros(int(0.012 * SR)), env(n - int(0.012 * SR), 0.001, 0.05)])
    return 0.5 * x * e
def hat(rng, open_=False):
    n = int((0.22 if open_ else 0.05) * SR); x = np.diff(rng.standard_normal(n), 2, prepend=[0, 0]); return 0.18 * x * env(n, 0.0005, 0.07 if open_ else 0.012)
def b808(freq, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = freq * (1 + 0.6 * np.exp(-t / 0.02))
    return 0.75 * np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.003, dur * 0.55)
def bell(freq, dur=0.18):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * freq * t)) + 0.7 * np.sign(np.sin(2 * np.pi * freq * 1.48 * t))
    lp = np.convolve(x, np.ones(6) / 6, 'same'); return 0.16 * lp * env(n, 0.001, 0.07)
def pluck(freq, dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * h * t) / h for h in (1, 2, 3, 4)); return 0.16 * x * env(n, 0.002, 0.12)
def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t) for f in freqs)
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.1).clip(0, 1); return 0.05 * x * a

def add(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i]
    buf[i:i + len(x), 0] += x * gain * (1 - max(0, pan)); buf[i:i + len(x), 1] += x * gain * (1 + min(0, pan))

def whoosh(rng, dur=0.35, rev=False):
    n = int(dur * SR); x = rng.standard_normal(n); t = np.linspace(0, 1, n)
    out = np.zeros(n); y1 = 0
    for i in range(n):  # lowpass con corte que sube
        a = 0.02 + 0.5 * t[i] ** 2 if not rev else 0.52 - 0.5 * t[i] ** 2
        y1 += a * (x[i] - y1); out[i] = y1
    e = np.sin(np.pi * t) ** 2; return 0.9 * out * e
def boom():
    n = int(0.9 * SR); t = np.arange(n) / SR; f = 38 + 60 * np.exp(-t / 0.08)
    return 0.9 * np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.35))
def impact(rng):
    n = int(0.5 * SR); x = rng.standard_normal(n); return boom()[:n] * 0.7 + 0.35 * x * env(n, 0.0005, 0.05)
def shutter(rng):
    n = int(0.12 * SR); x = rng.standard_normal(n) * (env(n, 0.0003, 0.008) + np.roll(env(n, 0.0003, 0.01), int(0.06 * SR)) * 0.8)
    return 0.6 * np.diff(x, prepend=0)
def glitchs(rng):
    out = np.zeros(int(0.22 * SR))
    for j in range(5):
        f = rng.choice([220, 440, 880, 1320, 1760]); n = int(0.03 * SR); t = np.arange(n) / SR
        s = 0.2 * np.sign(np.sin(2 * np.pi * f * t)); i = int(j * 0.04 * SR); out[i:i + n] += s[:len(out) - i]
    return out
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = 200 + 1600 * (t / dur) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.12 + np.random.default_rng(3).standard_normal(n) * 0.08 * (t / dur)
    return x * (t / dur) ** 1.5

KEYS = {'A': 55.0, 'C': 65.41, 'D': 73.42, 'E': 82.41, 'F': 87.31, 'G': 98.0}
def music(style, bpm, total, drop_at, key, seed):
    rng = np.random.default_rng(seed); b = 60 / bpm; n = int(total * SR); buf = np.zeros((n, 2))
    root = KEYS.get(key, 55.0); prog = [1, 1.2, 0.8909, 1.0]  # i, iii-ish, vii, i
    minor = [1, 1.1892, 1.3348, 1.4983, 1.7818, 2.0]
    beats = int(total / b) + 2
    for i in range(beats):
        at = i * b; full = at >= drop_at - 1e-3; bar = i // 4; pos = i % 4
        g = 1.0 if full else 0.35
        if style == 'house':
            add(buf, kick(), at, 0.9 * g)
            if pos in (1, 3) and full: add(buf, clap(rng), at, 0.7)
            add(buf, hat(rng, True), at + b / 2, 0.8 * g)
            if full: add(buf, b808(root * 2 * prog[bar % 4], b * 0.45), at + b / 2, 0.55)
            if pos == 0: add(buf, pad([root * 4 * prog[bar % 4], root * 4 * prog[bar % 4] * 1.1892, root * 4 * prog[bar % 4] * 1.4983], b * 4), at, 1.0 * (1 if full else 0.6))
        elif style == 'trap':
            if pos in (0,) or (pos == 2 and bar % 2 == 1): add(buf, kick(), at, 0.9 * g)
            if pos == 2 and full: add(buf, clap(rng), at, 0.8)
            for s in range(4 if not (pos == 3 and bar % 2) else 8):
                add(buf, hat(rng), at + s * b / (4 if not (pos == 3 and bar % 2) else 8), 0.9 * g, pan=0.2)
            if pos == 0 and full: add(buf, b808(root * prog[bar % 4], b * 3.5), at, 0.9)
            if pos in (0, 2): add(buf, pluck(root * 8 * minor[(bar + pos) % 6]), at + b / 2, 0.7 * g, pan=-0.3)
        else:  # phonk
            if pos in (0,) or (pos == 1 and i % 8 == 5): add(buf, kick(), at + (b / 2 if pos == 1 else 0), 0.9 * g)
            if pos in (1, 3) and full: add(buf, clap(rng), at, 0.75)
            for s in range(2): add(buf, hat(rng), at + s * b / 2, 0.7 * g)
            mel = [0, 0, 3, 0, 2, 0, 4, 3]
            for s in range(4):
                if (i * 4 + s) % 3 != 2: add(buf, bell(root * 8 * minor[mel[(i * 4 + s) % 8]], 0.16), at + s * b / 4, 0.9 * g, pan=0.25)
            if pos == 0 and full: add(buf, b808(root * prog[bar % 4], b * 1.8), at, 0.9)
    if drop_at > 0:  # intro con filtro (lowpass)
        j = int(drop_at * SR); k = 40
        for c in range(2):
            buf[:j, c] = np.convolve(buf[:j, c], np.ones(k) / k, 'same') * 1.6
    return buf

def write_wav(buf, path):
    m = np.max(np.abs(buf)) or 1; buf = np.tanh(buf / m * 1.3) * 0.89
    a = (buf * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

# ---------- render ----------
def render(name, spec):
    bpm = spec.get('bpm', 128); b = 60 / bpm; g = spec.get('grade')
    scenes = spec['scenes']; t0 = 0; tl = []
    for s in scenes:
        d = s.get('beats', 2) * b; tl.append((t0, d)); t0 += d
    endd = spec.get('end_beats', 4) * b; total = t0 + endd
    bases, fgs, titles = [], [], []
    for s in scenes:
        mode = s.get('mode', 'cover'); sg = s.get('grade', g)
        if mode == 'blurfit': bases.append(load_blurfit(s['img'], sg))
        elif mode == 'cutout': bases.append(load_cover(s['bg'], sg) if 'bg' in s else load_solid(s.get('color', (14, 13, 12))))
        else: bases.append(load_cover(s['img'], sg))
        fgs.append(prep_fg(s['fg'], s.get('fgw', 0.82)) if mode == 'cutout' else None)
        titles.append(title_img(s['title'], box=tuple(s['box']) if s.get('box') else None, size=s.get('tsize', 170)) if s.get('title') else None)
    rng = np.random.default_rng(abs(hash(name)) % 9999)
    drop = tl[1][0] if len(tl) > 1 and spec.get('intro_filter', True) else 0
    aud = music(spec.get('music', 'house'), bpm, total + 0.1, drop, spec.get('key', 'A'), abs(hash(name)) % 777)
    # efectos de sonido en cada transición
    for i, s in enumerate(scenes):
        at = tl[i][0]; tr = s.get('tr', 'cut') if i else s.get('tr0', 'none')
        if tr in ('whip', 'slide', 'spin'): add(aud, whoosh(rng, 0.38), at - 0.2, 0.9, pan=0.3 if i % 2 else -0.3)
        elif tr == 'zoom': add(aud, impact(rng), at, 0.75); add(aud, whoosh(rng, 0.3), at - 0.25, 0.5)
        elif tr == 'flash': add(aud, shutter(rng), at, 0.9)
        elif tr == 'glitch': add(aud, glitchs(rng), at, 0.9)
        elif tr == 'shake': add(aud, boom(), at, 0.8)
        if i == 1 and drop: add(aud, boom(), at, 0.6)
        if s.get('title') and s.get('tstyle', 'punch') == 'punch': add(aud, impact(rng), at + 0.02, 0.35)
    add(aud, riser(min(2 * b, 1.2)), t0 - min(2 * b, 1.2), 0.8)
    add(aud, impact(rng), t0, 1.0); add(aud, boom(), t0, 0.7)
    wav = f'/tmp/{name}.wav'; write_wav(aud, wav)

    tmp = OUT + name + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    N = int(total * FPS); prev_end = None; cur_i = -1
    for fr in range(N):
        t = fr / FPS
        if t >= t0:
            img = endcard(t - t0, tuple(spec.get('glow', (150, 20, 20))))
            p.stdin.write(img.tobytes()); continue
        i = max(j for j in range(len(tl)) if tl[j][0] <= t + 1e-6)
        if i != cur_i:
            if cur_i >= 0: prev_end = motion(bases[cur_i], 1.0, scenes[cur_i].get('move', 'zin'))
            cur_i = i
        s = scenes[i]; st, d = tl[i]; lt = t - st; u = lt / d
        bt = (t % b) / b; pulse = 0.035 * math.exp(-bt * 7) if s.get('pulse', spec.get('pulse', False)) else 0
        img = motion(bases[i], u, s.get('move', 'zin' if i % 2 == 0 else 'zout'), pulse)
        if fgs[i]: comp_fg(img, fgs[i][0], fgs[i][1], lt, u)
        tr = s.get('tr', 'cut') if i else s.get('tr0', 'none'); trd = TRD.get(tr, 0)
        if i and trd and lt < trd: img = transition(tr, prev_end, img, lt / trd, i * 7)
        elif i == 0 and tr in TRD and trd and lt < trd: img = transition(tr, img, img, lt / trd, 3)
        if g == 'neon' or s.get('scan'):
            img = img.convert('RGBA'); img.alpha_composite(scanlines()); img = img.convert('RGB')
        if titles[i] is not None:
            draw_title(img, titles[i], lt, s.get('ty', 0.24) * H, s.get('tstyle', 'punch'))
        if s.get('cap'):
            caption(img, s['cap'], min(1, lt / (d * 0.75)) * 1.0 + 0.001, int(s.get('cy', 0.66) * H))
        if not s.get('notag'): tag(img)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, OUT + name + '.mp4'); os.remove(wav)
    return p.returncode

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(specs)
    for n in names:
        if n.startswith('_'): continue
        if os.path.exists(OUT + n + '.mp4') and '--force' not in sys.argv: print('skip', n, flush=True); continue
        rc = render(n, specs[n]); print('ok' if rc == 0 else 'FAIL', n, flush=True)
