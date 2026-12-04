# Krashout motion: anuncios estilo motion graphics (texto cinético, chats, cursor, personajes que rebotan)
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/reels')
import render2 as R2
import voice as VO
W, H, FPS, SR = 1080, 1920, 30, 44100
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def mfont(size, w='Black'):
    f = ImageFont.truetype(MONT, size); f.set_variation_by_name(w); return f
INK = (20, 18, 16); CREAM = (243, 237, 228); RED = (210, 38, 26); GRAY = (120, 112, 104); WA = (37, 211, 102)
STY = {'lead': (mfont(78, 'SemiBold'), GRAY, None), 'big': (mfont(150), INK, None), 'red': (mfont(150), RED, None),
       'hl': (mfont(140), (255, 255, 255), RED), 'mid': (mfont(96, 'ExtraBold'), INK, None), 'white': (mfont(150), (255, 255, 255), None),
       'wlead': (mfont(78, 'SemiBold'), (235, 225, 215), None), 'ink': (mfont(140), INK, (255, 255, 255))}
def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3
def back(k):
    k = max(0, min(1, k)); c = 2.2; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

def word_img(w, sty):
    f, col, box = STY[sty]; tw = int(f.getlength(w)); asc, desc = f.getmetrics(); h = asc + desc
    pad = 18 if box else 4
    im = Image.new('RGBA', (tw + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box: d.rounded_rectangle((0, pad // 2, tw + 2 * pad, h + pad + pad // 2), 22, fill=box)
    d.text((pad, pad), w, font=f, fill=col); return im

class Text:
    """Párrafo con estilos mezclados; cada palabra entra con rebote."""
    def __init__(self, runs, t0, y, stagger=0.09, x=90, maxw=W - 180, align='left'):
        self.words = []; self.t0 = t0; x0 = x; cx = x; cy = y; lh = 0; line = []
        lines = []
        for txt, sty in runs:
            if line:
                lines.append((line, lh)); line = []; cx = x0; lh = 0
            for w in txt.split():
                im = word_img(w, sty); sp = int(STY[sty][0].size * 0.26)
                if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
                if cx + im.width > x0 + maxw and line:
                    lines.append((line, lh)); line = []; cx = x0; lh = 0
                line.append([w, im, cx]); cx += im.width + sp; lh = max(lh, im.height)
        if line: lines.append((line, lh))
        for ln, lh in lines:
            if align == 'center':
                tot = ln[-1][2] + ln[-1][1].width - ln[0][2]; off = (W - tot) // 2 - ln[0][2]
                for it in ln: it[2] += off
            for w, im, xx in ln: self.words.append((im, xx, cy + lh - im.height))
            cy += int(lh * 0.92)
        self.stagger = stagger; self.h = cy - y
    def draw(self, img, t):
        for i, (im, x, y) in enumerate(self.words):
            lt = t - self.t0 - i * self.stagger
            if lt < 0: break
            k = back(lt / 0.32); s = 0.55 + 0.45 * k
            if s < 0.995:
                im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                img.paste(im2, (int(x + (im.width - im2.width) / 2), int(y + (im.height - im2.height) / 2 + (1 - min(1, lt / 0.2)) * 30)), im2)
            else: img.paste(im, (x, y), im)
    def pops(self): return [self.t0 + i * self.stagger for i in range(len(self.words))]

class Sprite:
    def __init__(self, path, t0, cx, cy, w, wobble=True, shadow=True, rot0=0):
        im = Image.open(path).convert('RGBA'); r = w / im.width; im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        self.im = im; self.t0 = t0; self.cx = cx; self.cy = cy; self.wob = wobble; self.rot0 = rot0
        self.sh = None
        if shadow:
            sh = Image.new('RGBA', (im.width, 70), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((im.width * 0.12, 10, im.width * 0.88, 60), fill=(0, 0, 0, 70))
            self.sh = sh.filter(ImageFilter.GaussianBlur(14))
    def draw(self, img, t):
        lt = t - self.t0
        if lt < 0: return
        k = back(lt / 0.45); sy = 0.3 + 0.7 * k; sx = 1 + (1 - k) * 0.25  # squash & stretch
        bob = math.sin(lt * 3.2) * 14 if self.wob else 0; rot = self.rot0 + (math.sin(lt * 2.4) * 3 if self.wob else 0)
        im = self.im.resize((max(1, int(self.im.width * sx * min(1, 0.4 + k))), max(1, int(self.im.height * sy))), Image.BILINEAR)
        if abs(rot) > 0.3: im = im.rotate(rot, Image.BILINEAR, expand=True)
        drop = (1 - min(1, lt / 0.3)) * -200
        if self.sh is not None:
            img.paste(self.sh, (self.cx - self.sh.width // 2, self.cy + self.im.height // 2 - 20), self.sh)
        img.paste(im, (self.cx - im.width // 2, int(self.cy - im.height // 2 + bob + drop)), im)

class Tag:
    def __init__(self, text, t0, x, y, rot=-6, bg=RED, fg=(255, 255, 255), size=52):
        f = mfont(size, 'ExtraBold'); tw = int(f.getlength(text))
        im = Image.new('RGBA', (tw + 60, size + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, fill=bg); d.text((30, 16), text, font=f, fill=fg)
        self.im = im.rotate(rot, Image.BICUBIC, expand=True); self.t0 = t0; self.x = x; self.y = y
    def draw(self, img, t):
        lt = t - self.t0
        if lt < 0: return
        s = back(lt / 0.3)
        im = self.im.resize((max(1, int(self.im.width * s)), max(1, int(self.im.height * s))), Image.BILINEAR)
        img.paste(im, (self.x - im.width // 2, self.y - im.height // 2), im)

class Chat:
    """Burbujas tipo WhatsApp; antes de cada una, puntitos de 'escribiendo'."""
    def __init__(self, msgs, y0, name='Prima'):
        self.msgs = msgs; self.y0 = y0; self.f = mfont(62, 'SemiBold'); self.fn = mfont(36, 'Bold'); self.name = name
        self.ims = []
        for side, txt, t in msgs:
            words = txt.split(); lines = []; cur = ''
            for w in words:
                if self.f.getlength(cur + ' ' + w) > 720 and cur: lines.append(cur); cur = w
                else: cur = (cur + ' ' + w).strip()
            lines.append(cur); bw = int(max(self.f.getlength(l) for l in lines)) + 70; bh = 76 * len(lines) + 56
            im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, bw - 1, bh - 1), 36, fill=(220, 248, 198) if side == 'me' else (255, 255, 255))
            for i, l in enumerate(lines): d.text((35, 26 + 76 * i), l, font=self.f, fill=INK)
            self.ims.append(im)
    def draw(self, img, t):
        d = ImageDraw.Draw(img); y = self.y0
        for (side, txt, t0), im in zip(self.msgs, self.ims):
            if t < t0 - 0.55: break
            x = W - 90 - im.width if side == 'me' else 90
            if t < t0:  # escribiendo...
                bx = W - 90 - 170 if side == 'me' else 90
                d.rounded_rectangle((bx, y, bx + 170, y + 90), 40, fill=(255, 255, 255))
                for j in range(3):
                    a = 0.5 + 0.5 * math.sin((t * 9) - j * 0.9); d.ellipse((bx + 40 + j * 36 - 9, y + 45 - 9 - a * 8, bx + 40 + j * 36 + 9, y + 45 + 9 - a * 8), fill=(150, 150, 150))
                break
            lt = t - t0; s = back(lt / 0.28)
            im2 = im if s > 0.99 else im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            ox = 0 if side != 'me' else im.width - im2.width
            img.paste(im2, (x + ox, y + (im.height - im2.height)), im2)
            y += im.height + 26
    def times(self): return [m[2] for m in self.msgs]

class Button:
    def __init__(self, text, t0, cy, click_t, color=WA):
        f = mfont(64, 'ExtraBold'); tw = int(f.getlength(text)); self.w = tw + 140; self.h = 140
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 8, self.w - 1, self.h - 1), 70, fill=tuple(int(c * 0.75) for c in color))
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 10), 70, fill=color); d.text((70, 28), text, font=f, fill=(255, 255, 255))
        self.im = im; self.t0 = t0; self.cy = cy; self.ct = click_t
    def center(self): return (W // 2, self.cy)
    def draw(self, img, t):
        lt = t - self.t0
        if lt < 0: return
        s = back(lt / 0.35)
        if 0 <= t - self.ct < 0.2: s *= 0.9
        im = self.im.resize((max(1, int(self.w * s)), max(1, int(self.h * s))), Image.BILINEAR)
        img.paste(im, (W // 2 - im.width // 2, self.cy - im.height // 2), im)
        rt = t - self.ct
        if 0 <= rt < 0.5:
            d = ImageDraw.Draw(img); r = 40 + rt * 260; a = int(255 * (1 - rt / 0.5))
            ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((W // 2 - r, self.cy - r, W // 2 + r, self.cy + r), outline=(255, 255, 255, a), width=8)
            img.paste(ov, (0, 0), ov)

def cursor_img():
    im = Image.new('RGBA', (90, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(6, 4), (6, 92), (28, 72), (44, 108), (60, 100), (44, 66), (76, 66)]
    d.polygon([(x + 4, y + 4) for x, y in pts], fill=(0, 0, 0, 90)); d.polygon(pts, fill=(255, 255, 255)); d.line(pts + [pts[0]], fill=INK, width=5)
    return im
CUR = cursor_img()
class Cursor:
    def __init__(self, p0, p1, t0, t1, click_t):
        self.p0 = p0; self.p1 = p1; self.t0 = t0; self.t1 = t1; self.ct = click_t
    def draw(self, img, t):
        if t < self.t0: return
        k = ease((t - self.t0) / (self.t1 - self.t0)); x = self.p0[0] + (self.p1[0] - self.p0[0]) * k; y = self.p0[1] + (self.p1[1] - self.p0[1]) * k - math.sin(k * math.pi) * 120
        s = 0.85 if 0 <= t - self.ct < 0.15 else 1
        c = CUR if s == 1 else CUR.resize((int(90 * s), int(120 * s)))
        img.paste(c, (int(x), int(y)), c)

# ---------- escenas ----------
def bg_img(c):
    if c == 'cream':
        yy = np.linspace(0, 1, H)[:, None, None]; a = np.array(CREAM) * (1 - 0.06 * yy) + np.zeros((H, W, 3))
        return Image.fromarray(a.astype(np.uint8))
    if c == 'red': return Image.new('RGB', (W, H), RED)
    if c == 'ink': return Image.new('RGB', (W, H), (16, 15, 14))
    if c == 'lime': return Image.new('RGB', (W, H), (236, 222, 205))
    return Image.new('RGB', (W, H), tuple(c))

def render(name, spec, out_dir):
    scenes = spec['scenes']; use_vo = spec.get('voice', True)
    # tiempos: cada escena dura lo que diga su spec o lo que tarde la voz
    starts = []; t = 0; vos = []
    for sc in scenes:
        v = VO.say(sc['vo']) if use_vo and sc.get('vo') else None; vos.append(v)
        d = max(sc.get('d', 2.5), (len(v) / SR + 0.5) if v is not None else 0); sc['_d'] = d
        starts.append(t); t += d
    t_end = t; endd = 2.6; total = t_end + endd
    built = []; pops = []; types = []; clicks = []; wh = []
    for i, sc in enumerate(scenes):
        st = starts[i]; els = []; vd = len(vos[i]) / SR if vos[i] is not None else sc['_d'] * 0.7
        nw = sum(len(x.split()) for el in sc['els'] if el[0] == 'text' for x, _ in el[1])
        stg = max(0.06, min(0.22, vd / max(1, nw)))
        for el in sc['els']:
            kind = el[0]; o = el[-1] if isinstance(el[-1], dict) else {}
            if kind == 'text':
                tx = Text(el[1], o.get('t', 0.1), o.get('y', 360), o.get('stagger', stg), align=o.get('align', 'left')); els.append(tx)
                pops += [st + p for p in tx.pops()]
            elif kind == 'sprite':
                els.append(Sprite(el[1], o.get('t', 0.2), o.get('x', W // 2), o.get('y', 1250), o.get('w', 620), rot0=o.get('rot', 0))); pops.append(st + o.get('t', 0.2))
            elif kind == 'tag':
                els.append(Tag(el[1], o.get('t', 0.8), o.get('x', 760), o.get('y', 300), o.get('rot', -6), tuple(o.get('bg', RED)), tuple(o.get('fg', (255, 255, 255))))); pops.append(st + o.get('t', 0.8))
            elif kind == 'chat':
                ch = Chat(el[1], o.get('y', 520)); els.append(ch); types += [(st + tt - 0.5, st + tt) for tt in ch.times()]
            elif kind == 'button':
                b = Button(el[1], o.get('t', 0.6), o.get('y', 1560), o.get('click', 1.6)); els.append(b); clicks.append(st + o.get('click', 1.6)); pops.append(st + o.get('t', 0.6))
                els.append(Cursor((W - 160, H - 140), (W // 2 + 60, o.get('y', 1560) + 10), o.get('t', 0.6) + 0.2, o.get('click', 1.6) - 0.05, o.get('click', 1.6)))
        built.append((bg_img(sc.get('bg', 'cream')), els))
        if i: wh.append(st)
    # audio
    mus = R2.music(spec.get('music', 'house'), spec.get('bpm', 118), total + 0.1, 0, spec.get('key', 'D'), abs(hash(name)) % 777)
    sfx = np.zeros_like(mus); vb = np.zeros_like(mus); rng = np.random.default_rng(1)
    def blip(f):
        n = int(0.07 * SR); tt = np.arange(n) / SR; return 0.35 * np.sin(2 * np.pi * f * tt * (1 + 0.5 * np.exp(-tt / 0.01))) * np.exp(-tt / 0.02)
    for p in pops: R2.add(sfx, blip(rng.choice([880, 990, 1175, 1320])), p, 0.5)
    for a, b in types:
        for k in np.arange(a, b, 0.09): R2.add(sfx, R2.hat(rng) * 2, k, 0.5)
    for c in clicks: R2.add(sfx, R2.shutter(rng), c, 0.8); R2.add(sfx, R2.pluck(1318, 0.4), c + 0.08, 0.9); R2.add(sfx, R2.pluck(1760, 0.4), c + 0.16, 0.9)
    for w_ in wh: R2.add(sfx, R2.whoosh(rng, 0.35), w_ - 0.2, 0.8)
    R2.add(sfx, R2.impact(rng), t_end, 0.9)
    for i, v in enumerate(vos):
        if v is not None: R2.add(vb, v, starts[i] + 0.08, 1.0)
    end_vo = VO.say('Pide la tuya por WhatsApp') if use_vo else None
    if end_vo is not None: R2.add(vb, end_vo, t_end + 0.4, 1.0)
    e = np.abs(vb[:, 0]); k = int(0.12 * SR); e = np.convolve(e, np.ones(k) / k, 'same'); e = np.clip(e / (e.max() + 1e-9) * 4, 0, 1)
    mix = mus / np.max(np.abs(mus)) * 0.4 * (1 - 0.6 * e)[:, None] + sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.45 + vb * 0.95
    wav = f'/tmp/m-{name}.wav'; R2.write_wav(mix, wav)
    tmp = out_dir + name + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    def frame_at(i, lt):
        bg, els = built[i]; img = bg.copy()
        for el in els: el.draw(img, lt)
        return img
    TR = 0.38
    for fr in range(int(total * FPS)):
        t = fr / FPS
        if t >= t_end:
            img = R2.endcard(t - t_end)
        else:
            i = max(j for j in range(len(starts)) if starts[j] <= t + 1e-6); lt = t - starts[i]
            img = frame_at(i, lt)
            if i and lt < TR:  # empuje lateral entre escenas
                k = ease(lt / TR); prev = frame_at(i - 1, scenes[i - 1]['_d'])
                c = Image.new('RGB', (W, H)); dx = int(k * W); c.paste(prev, (-dx, 0)); c.paste(img, (W - dx, 0)); img = c
        if t < t_end: R2.tag(img)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out_dir + name + '.mp4')
    return p.returncode

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1])); od = os.environ.get('OUT', '/home/claude/reels/motion_out/'); os.makedirs(od, exist_ok=True)
    for n in [a for a in sys.argv[2:]] or list(specs):
        print('ok' if render(n, specs[n], od) == 0 else 'FAIL', n, flush=True)
