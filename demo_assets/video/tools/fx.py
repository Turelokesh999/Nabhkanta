"""Small compositor for the Nabhkanta demo film.

Real footage and real screen recordings are read frame by frame (MoviePy's FFmpeg reader),
moved with an eased virtual camera (OpenCV), graded with numpy, and overlaid with text and
graphics drawn by Pillow. Every frame is a function of time, and frames are streamed to FFmpeg.
"""
import math, os, subprocess
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy import VideoFileClip

W, H, FPS = 1920, 1080, 30
TOOLS = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(TOOLS)
A = os.path.join(VID, "assets")
REPO = os.path.dirname(os.path.dirname(VID))

INK = (19, 33, 47); PAPER = (242, 245, 243); TAPE = (255, 212, 0); WHITE = (255, 255, 255)
RED = (200, 54, 27); GREEN = (10, 122, 80); GREY = (95, 111, 128); BLUE = (30, 91, 184); MUTED = (88, 103, 116)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease_io(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def expo_out(x): x = clamp(x); return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def back_out(x, s=1.4): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

# ---------- fonts and text ----------
FONT = os.path.join(A, "fonts", "AnekLatin.ttf")

@lru_cache(None)
def font(size, weight=700):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f

def wrap(text, f, max_w):
    words, lines, cur = text.split(), [], ""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_img(text, size, weight=700, fill=WHITE, max_w=1600, align="left", lh=1.12, shadow=0.0, spans=None):
    """RGBA numpy image of (wrapped) text. spans: {word: color} to colour single words."""
    f = font(size, weight)
    lines = []
    for para in text.split("\n"): lines += wrap(para, f, max_w)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    asc, desc = f.getmetrics()
    lhpx = int(size * lh)
    widths = [int(d.textlength(l, font=f)) for l in lines]
    pad = int(size * 0.35) + (12 if shadow else 0)
    w = max(widths) + pad * 2; h = lhpx * (len(lines) - 1) + asc + desc + pad * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        x = pad if align == "left" else (w - widths[i]) // 2 if align == "center" else w - pad - widths[i]
        y = pad + i * lhpx
        if spans:
            for word in l.split(" "):
                col = spans.get(word.strip(".,:?"), fill)
                dr.text((x, y), word, font=f, fill=col)
                x += d.textlength(word + " ", font=f)
        else:
            dr.text((x, y), l, font=f, fill=fill)
    if shadow:
        a = img.split()[3].filter(ImageFilter.GaussianBlur(size * 0.12))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * shadow)))
        base = Image.new("RGBA", img.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 3)); base.alpha_composite(img)
        img = base
    return np.array(img)

def rounded(w, h, r, fill, outline=None, width=0):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=width)
    return img

def chip(text, size=28, weight=600, fg=WHITE, bg=(19, 33, 47, 215), padx=22, pady=12, radius=None, dot=None, outline=None):
    t = Image.fromarray(text_img(text, size, weight, fg, max_w=1700))
    tp = int(size * 0.35)
    tw, th = t.width - 2 * tp, t.height - 2 * tp
    dw = int(size * 0.75) if dot else 0
    w, h = tw + padx * 2 + dw, int(size * 1.0) + pady * 2
    img = rounded(w, h, radius if radius is not None else h // 2, bg, outline, 2 if outline else 0)
    if dot:
        r = size * 0.22; cx, cy = padx + r, h / 2
        ImageDraw.Draw(img).ellipse((cx - r, cy - r, cx + r, cy + r), fill=dot)
    img.alpha_composite(t, (padx + dw - tp, (h - th) // 2 - tp - int(size * 0.06)))
    return np.array(img)

def card(title, body=None, w=760, accent=TAPE, size=40, body_size=28, bg=(255, 255, 255, 246), fg=INK, sub_fg=MUTED, source=None):
    """A white note card with a coloured bar on the left: the film's callout."""
    pad = 34
    ti = Image.fromarray(text_img(title, size, 800, fg, max_w=w - pad * 2 - 10, lh=1.08))
    parts = [ti]
    if body: parts.append(Image.fromarray(text_img(body, body_size, 500, sub_fg, max_w=w - pad * 2 - 10, lh=1.25)))
    if source: parts.append(Image.fromarray(text_img(source, 21, 500, (120, 132, 142), max_w=w - pad * 2 - 10)))
    hh = pad * 2 + sum(p.height for p in parts) - 18 * (len(parts) - 1)
    img = rounded(w, hh, 16, bg)
    ImageDraw.Draw(img).rounded_rectangle((0, 0, 9, hh - 1), 4, fill=accent)
    y = pad - 12
    for p in parts:
        img.alpha_composite(p, (pad - 6, y)); y += p.height - 18
    sh = Image.new("RGBA", (w + 80, hh + 80), (0, 0, 0, 0))
    m = Image.new("L", (w + 80, hh + 80), 0); ImageDraw.Draw(m).rounded_rectangle((40, 52, 40 + w, 52 + hh), 16, fill=90)
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(18)))
    sh.alpha_composite(img, (40, 40))
    return np.array(sh)

# ---------- blending ----------
def blend(dst, src, x, y, alpha=1.0):
    """Alpha-blend RGBA src onto RGB uint8 dst at (x, y)."""
    if alpha <= 0.002: return
    h, w = src.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4].astype(np.float32) * (alpha / 255.0)
    d = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (d + (s[..., :3].astype(np.float32) - d) * a).astype(np.uint8)

# ---------- grades ----------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.22 * np.clip(_r - 0.45, 0, 1) ** 1.6)[..., None].astype(np.float32)
del _yy, _xx, _r

def grade(img, kind):
    if not kind: return img
    f = img.astype(np.float32) * (1 / 255)
    g = f.mean(2, keepdims=True)
    if kind == "red":      # the old way: drained, hot, hard
        f = g * 0.7 + f * 0.3; f = f * np.array([1.16, 0.80, 0.72], np.float32); f = (f - 0.05) * 1.18
    elif kind == "doc":    # documentary: a little drained, warm highlights, firm blacks
        f = g * 0.22 + f * 0.78; f = (f - 0.035) * 1.07; f = f * np.array([1.03, 1.0, 0.95], np.float32)
    elif kind == "cool":   # technology: cool shadows
        f = g * 0.25 + f * 0.75; f = (f - 0.03) * 1.06; f = f * np.array([0.93, 1.0, 1.07], np.float32)
    elif kind == "dusk":   # impact: warm and hopeful
        f = g * 0.15 + f * 0.85; f = (f - 0.02) * 1.05; f = f * np.array([1.06, 1.0, 0.92], np.float32)
    elif kind == "dim":    # under big type
        f = (g * 0.35 + f * 0.65) * 0.5
    f = f * VIG
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

# ---------- sources ----------
class Src:
    _open = {}
    def __init__(self, path):
        self.path = path
        c = VideoFileClip(path, audio=False)
        self.c, self.dur, (self.w, self.h) = c, c.duration, c.size
    @classmethod
    def get(cls, path):
        if path not in cls._open: cls._open[path] = Src(path)
        return cls._open[path]
    def frame(self, t):
        return self.c.get_frame(clamp(t, 0, self.dur - 1.5 / FPS))

class Still:
    """A picture used like footage (screenshots, full pages)."""
    _open = {}
    def __init__(self, path):
        im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        self.img, self.dur, self.h, self.w = im, 1e9, im.shape[0], im.shape[1]
    @classmethod
    def get(cls, path):
        if path not in cls._open: cls._open[path] = Still(path)
        return cls._open[path]
    def frame(self, t): return self.img

def rec(name): return os.path.join(A, "rec", name + ".mp4")
def broll(i): return os.path.join(A, "broll", f"{i}.mp4")

# ---------- layers ----------
class Layer:
    def __init__(self, start, dur, fin=0.0, fout=0.0, z=0):
        self.start, self.dur, self.fin, self.fout, self.z = start, dur, fin, fout, z
    def alpha(self, lt):
        a = 1.0
        if self.fin: a *= clamp(lt / self.fin)
        if self.fout: a *= clamp((self.dur - lt) / self.fout)
        return a
    def active(self, t): return self.start <= t < self.start + self.dur

class Fill(Layer):
    def __init__(self, start, dur, color=INK, **k): super().__init__(start, dur, **k); self.color = color
    def draw(self, fr, lt):
        a = self.alpha(lt)
        if a >= 0.999: fr[:] = self.color
        else: fr[:] = (fr * (1 - a) + np.array(self.color) * a).astype(np.uint8)

class Vid(Layer):
    """Footage or a recording through an eased camera.
    cam: [(t, cx, cy, zoom)] in the source's own 1920x1080 frame (CSS px for recordings)."""
    def __init__(self, path, start, dur, src_t=0.0, cam=None, grade=None, speed=1.0, freeze=None, clampcam=True, rect=None, unit=None, **k):
        super().__init__(start, dur, **k)
        self.src = (Still.get(path) if path.lower().endswith((".jpg", ".png")) else Src.get(path)); self.src_t, self.speed, self.freeze = src_t, speed, freeze
        self.cam = cam or [(0, 960, 540, 1.0)]; self.grade_kind = grade; self.clampcam = clampcam
        self.rect = rect  # (x, y, w, h) on the frame, default full frame
        self.unit = unit or self.src.w / 1920.0
    def cam_at(self, lt):
        ks = self.cam
        if lt <= ks[0][0]: return ks[0][1:]
        for a, b in zip(ks, ks[1:]):
            if lt <= b[0]:
                e = ease_io((lt - a[0]) / max(1e-6, b[0] - a[0]))
                return tuple(a[i] + (b[i] - a[i]) * e for i in (1, 2, 3))
        return ks[-1][1:]
    def view(self, lt, ow=W, oh=H):
        """Camera: (cx, cy) in source CSS px, zoom = 1080 / visible CSS height. Returns left, top, out px per CSS px."""
        cx, cy, z = self.cam_at(lt)
        s = z * oh / 1080.0
        vw, vh = ow / s, oh / s
        left, top = cx - vw / 2, cy - vh / 2
        if self.clampcam:
            sw, sh = self.src.w / self.unit, self.src.h / self.unit
            left = clamp(left, 0, max(0, sw - vw)); top = clamp(top, 0, max(0, sh - vh))
        return left, top, s
    def to_out(self, lt, x, y, ow=W, oh=H):
        left, top, s = self.view(lt, ow, oh)
        ox, oy = (self.rect[0], self.rect[1]) if self.rect else (0, 0)
        return ox + (x - left) * s, oy + (y - top) * s, s
    def render(self, lt, size=(W, H)):
        if self.freeze is not None and lt >= self.freeze: lt_src = self.freeze
        else: lt_src = lt
        img = self.src.frame(self.src_t + lt_src * self.speed)
        left, top, s = self.view(lt, size[0], size[1])
        k = s / self.unit  # source px -> out px
        x0f, y0f = left * self.unit, top * self.unit
        cw, ch = size[0] / k, size[1] / k
        ix0, iy0 = max(0, int(x0f) - 2), max(0, int(y0f) - 2)
        ix1, iy1 = min(self.src.w, int(x0f + cw) + 3), min(self.src.h, int(y0f + ch) + 3)
        crop = img[iy0:iy1, ix0:ix1]
        if k < 0.999:
            nw, nh = max(1, int(round(crop.shape[1] * k))), max(1, int(round(crop.shape[0] * k)))
            small = cv2.resize(crop, (nw, nh), interpolation=cv2.INTER_AREA)
            kx, ky = nw / crop.shape[1], nh / crop.shape[0]
            M = np.float32([[1, 0, -(x0f - ix0) * kx], [0, 1, -(y0f - iy0) * ky]])
            out = cv2.warpAffine(small, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else:
            M = np.float32([[k, 0, -(x0f - ix0) * k], [0, k, -(y0f - iy0) * k]])
            out = cv2.warpAffine(crop, M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if self.grade_kind and size == (W, H): out = grade(out, self.grade_kind)
        return out
    def draw(self, fr, lt):
        a = self.alpha(lt)
        if self.rect:
            x, y, w, h = self.rect
            img = self.render(lt, (w, h))
            if self.grade_kind: img = grade_small(img, self.grade_kind)
            rgba = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
            blend(fr, rgba, x, y, a)
        else:
            img = self.render(lt)
            if a >= 0.999: fr[:] = img
            else: fr[:] = (fr * (1 - a) + img * a).astype(np.uint8)

def grade_small(img, kind):
    h, w = img.shape[:2]
    f = img.astype(np.float32) / 255; g = f.mean(2, keepdims=True)
    if kind == "red": f = g * 0.7 + f * 0.3; f = f * np.array([1.16, 0.8, 0.72], np.float32); f = (f - 0.05) * 1.18
    elif kind == "doc": f = g * 0.22 + f * 0.78; f = (f - 0.035) * 1.07
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

class Img(Layer):
    """A still RGBA overlay with an entrance: fade, rise, blur, wipe or pop."""
    def __init__(self, rgba, start, dur, x, y, enter="rise", fin=0.45, fout=0.3, anchor="tl", dy=26, **k):
        super().__init__(start, dur, fin=fin, fout=fout, **k)
        self.rgba = rgba; self.enter = enter; self.dy = dy
        h, w = rgba.shape[:2]
        if anchor == "c": x, y = x - w / 2, y - h / 2
        elif anchor == "tc": x = x - w / 2
        elif anchor == "bc": x, y = x - w / 2, y - h
        elif anchor == "tr": x = x - w
        elif anchor == "br": x, y = x - w, y - h
        elif anchor == "bl": y = y - h
        self.x, self.y = x, y
    def draw(self, fr, lt):
        a = self.alpha(lt); p = clamp(lt / self.fin) if self.fin else 1
        img, x, y = self.rgba, self.x, self.y
        if self.enter == "rise": y += self.dy * (1 - expo_out(p))
        elif self.enter == "blur" and p < 1:
            r = int(10 * (1 - ease_out(p))) * 2 + 1
            if r > 1: img = cv2.GaussianBlur(img, (r, r), 0)
        elif self.enter == "pop" and p < 1:
            s = 0.86 + 0.14 * back_out(p)
            h, w = img.shape[:2]
            img = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR)
            x += (w - img.shape[1]) / 2; y += (h - img.shape[0]) / 2
        elif self.enter == "wipe" and p < 1:
            img = img.copy(); cut = int(img.shape[1] * ease_out(p)); img[:, cut:, 3] = 0
            a = 1.0 if self.fout == 0 else clamp((self.dur - lt) / self.fout)
        blend(fr, img, x, y, a)

class Words(Layer):
    """A line of big type revealed word by word (blur to sharp, no slide)."""
    def __init__(self, text, start, dur, x, y, size=84, weight=800, fill=WHITE, times=None, gap=0.09, max_w=1500, accent=None, anchor="l", shadow=0.55, **k):
        super().__init__(start, dur, fout=k.pop("fout", 0.3), **k)
        f = font(size, weight); self.words = text.split()
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        self.imgs, self.pos = [], []
        lines = wrap(text, f, max_w); lh = int(size * 1.08)
        widths = [d.textlength(l, font=f) for l in lines]
        wi = 0
        for li, l in enumerate(lines):
            cx = x - (widths[li] / 2 if anchor == "c" else 0)
            for w in l.split():
                col = (accent[1] if accent and w.strip(".,?") in accent[0] else fill)
                im = text_img(w, size, weight, col, max_w=4000, shadow=shadow)
                self.imgs.append(im); self.pos.append((cx - int(size * 0.35) - (12 if shadow else 0), y + li * lh - int(size * 0.35) - (12 if shadow else 0)))
                cx += d.textlength(w + " ", font=f); wi += 1
        self.times = times or [i * gap for i in range(len(self.imgs))]
    def draw(self, fr, lt):
        a = self.alpha(lt)
        for im, (x, y), t0 in zip(self.imgs, self.pos, self.times):
            p = clamp((lt - t0) / 0.22)
            if p <= 0: continue
            if p < 1:
                r = int(8 * (1 - p)) * 2 + 1
                im = cv2.GaussianBlur(im, (r, r), 0) if r > 1 else im
            blend(fr, im, x, y, a * ease_out(p))

class Spot(Layer):
    """Dim everything but one rectangle of a recording; follows the camera."""
    def __init__(self, vid, rect, start, dur, pad=14, dim=0.55, ring=True, **k):
        super().__init__(start, dur, fin=k.pop("fin", 0.35), fout=k.pop("fout", 0.3), **k)
        self.vid, self.rect, self.pad, self.dim, self.ring = vid, rect, pad, dim, ring
    def draw(self, fr, lt):
        a = self.alpha(lt)
        if a <= 0: return
        vt = self.start + lt - self.vid.start
        x, y, w, h = self.rect
        ox, oy, s = self.vid.to_out(vt, x - self.pad, y - self.pad)
        ow, oh = (w + 2 * self.pad) * s, (h + 2 * self.pad) * s
        q = 4
        m = np.full((H // q, W // q), 255, np.uint8)
        cv2.rectangle(m, (int(ox / q), int(oy / q)), (int((ox + ow) / q), int((oy + oh) / q)), 0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 3)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] * (self.dim * a / 255)
        fr[:] = (fr.astype(np.float32) * (1 - m)).astype(np.uint8)
        if self.ring:
            col = (TAPE[0], TAPE[1], TAPE[2])
            ov = fr.copy()
            cv2.rectangle(ov, (int(ox), int(oy)), (int(ox + ow), int(oy + oh)), col, 4, cv2.LINE_AA)
            cv2.addWeighted(ov, a, fr, 1 - a, 0, fr)

class Count(Layer):
    """A number that counts up inside a chip or as big type."""
    def __init__(self, start, dur, x, y, v0, v1, fmt, size=96, weight=800, fill=WHITE, run=1.4, label=None, label_size=34, anchor="l", **k):
        super().__init__(start, dur, fin=0.25, fout=k.pop("fout", 0.3), **k)
        self.x, self.y, self.v0, self.v1, self.fmt, self.size, self.weight, self.fill, self.run = x, y, v0, v1, fmt, size, weight, fill, run
        self.label = text_img(label, label_size, 600, (225, 232, 236), max_w=900, shadow=0.5) if label else None
        self.anchor = anchor; self.cache = {}
    def draw(self, fr, lt):
        v = self.v0 + (self.v1 - self.v0) * ease_out(lt / self.run)
        s = self.fmt(v)
        if s not in self.cache: self.cache[s] = text_img(s, self.size, self.weight, self.fill, max_w=3000, shadow=0.55)
        im = self.cache[s]; a = self.alpha(lt)
        x = self.x - (im.shape[1] / 2 if self.anchor == "c" else 0)
        blend(fr, im, x, self.y, a)
        if self.label is not None:
            lx = self.x - (self.label.shape[1] / 2 if self.anchor == "c" else 0)
            blend(fr, self.label, lx, self.y + im.shape[0] - self.size * 0.3, a * clamp((lt - 0.2) / 0.3))

class Bars(Layer):
    """Horizontal bars that grow to their values: a comparison the eye reads at once."""
    def __init__(self, start, dur, x, y, rows, vmax, w=760, title=None, unit="", **k):
        super().__init__(start, dur, fin=0.3, fout=k.pop("fout", 0.3), **k)
        self.x, self.y, self.rows, self.vmax, self.w, self.unit = x, y, rows, vmax, w, unit
        self.title = text_img(title, 32, 700, INK, max_w=w) if title else None
        self.labels = [text_img(r[0], 28, 600, INK, max_w=w) for r in rows]
        self.cache = {}
        self.hh = 110 + 92 * len(rows)
    def draw(self, fr, lt):
        a = self.alpha(lt)
        bg = self.cache.get("bg")
        if bg is None:
            bg = self.cache["bg"] = np.array(rounded(self.w + 60, self.hh, 18, (255, 255, 255, 245)))
        blend(fr, bg, self.x - 30, self.y - 30, a)
        if self.title is not None: blend(fr, self.title, self.x - 10, self.y - 16, a)
        for i, (lab, val, col, txt) in enumerate(self.rows):
            yy = self.y + 54 + i * 92
            blend(fr, self.labels[i], self.x - 10, yy - 14, a)
            p = ease_out((lt - 0.25 - i * 0.25) / 1.1)
            bw = max(4, int((self.w - 150) * val / self.vmax * p))
            ov = fr.copy()
            cv2.rectangle(ov, (int(self.x), int(yy + 34)), (int(self.x + self.w - 150), int(yy + 58)), (232, 237, 234), -1)
            cv2.rectangle(ov, (int(self.x), int(yy + 34)), (int(self.x + bw), int(yy + 58)), col, -1)
            cv2.addWeighted(ov, a, fr, 1 - a, 0, fr)
            key = (i, txt if p > 0.98 else None)
            if p > 0.05:
                if txt not in self.cache: self.cache[txt] = text_img(txt, 34, 800, col, max_w=400)
                blend(fr, self.cache[txt], self.x + bw + 6, yy + 18, a * clamp(p * 1.5))

class Captions(Layer):
    def __init__(self, items, **k):
        super().__init__(0, 1e9, **k); self.items = items; self.cache = {}
    def draw(self, fr, t):
        for s, e, txt in self.items:
            if s <= t < e:
                if txt not in self.cache:
                    ti = Image.fromarray(text_img(txt, 36, 600, WHITE, max_w=1500, align="center"))
                    bg = rounded(ti.width + 36, ti.height + 4, 18, (12, 20, 28, 178))
                    bg.alpha_composite(ti, (18, 0)); self.cache[txt] = np.array(bg)
                im = self.cache[txt]
                a = clamp((t - s) / 0.12) * clamp((e - t) / 0.12)
                blend(fr, im, (W - im.shape[1]) / 2, H - 62 - im.shape[0], a)

# ---------- browser window in perspective ----------
def chrome_bar(w, url, scale=1.0):
    bh = int(46 * scale)
    img = Image.new("RGBA", (w, bh), (232, 236, 233, 255))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(236, 106, 94), (244, 191, 79), (98, 196, 84)]):
        cx = int((24 + i * 22) * scale); cy = bh // 2; r = int(6.5 * scale)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    pw = int(w * 0.46); px = (w - pw) // 2
    d.rounded_rectangle((px, int(9 * scale), px + pw, bh - int(9 * scale)), int(12 * scale), fill=(255, 255, 255, 255))
    t = Image.fromarray(text_img(url, int(19 * scale), 500, (70, 82, 92), max_w=pw))
    img.alpha_composite(t, (px + (pw - t.width) // 2, (bh - t.height) // 2))
    return np.array(img)

class Window(Layer):
    """A recording inside a clean browser window, floating with a slow 3D drift."""
    def __init__(self, vid, start, dur, url, width=1380, cx=960, cy=555, yaw=(0.05, 0.02), pitch=(0.0, 0.0), rise=40, **k):
        super().__init__(start, dur, fin=k.pop("fin", 0.5), fout=k.pop("fout", 0.3), **k)
        self.vid, self.width, self.cx, self.cy, self.yaw, self.pitch, self.rise = vid, width, cx, cy, yaw, pitch, rise
        self.cw = 1600; self.ch = 900
        self.bar = chrome_bar(self.cw, url, 1.3)
        bh = self.bar.shape[0]
        m = Image.new("L", (self.cw, self.ch + bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, self.cw - 1, self.ch + bh - 1), 22, fill=255)
        self.mask = np.array(m)
    def draw(self, fr, lt):
        a = self.alpha(lt); p = lt / self.dur
        content = self.vid.render(self.start + lt - self.vid.start, (self.cw, self.ch))
        bh = self.bar.shape[0]
        win = np.zeros((self.ch + bh, self.cw, 4), np.uint8)
        win[:bh] = self.bar; win[bh:, :, :3] = content; win[bh:, :, 3] = 255
        win[..., 3] = np.minimum(win[..., 3], self.mask)
        yaw = self.yaw[0] + (self.yaw[1] - self.yaw[0]) * ease_io(p)
        pit = self.pitch[0] + (self.pitch[1] - self.pitch[0]) * ease_io(p)
        w = self.width; h = w * win.shape[0] / win.shape[1]
        cy = self.cy + self.rise * (1 - expo_out(lt / 0.9))
        x0, x1 = self.cx - w / 2, self.cx + w / 2
        lh, rh = h * (1 + yaw), h * (1 - yaw)
        dst = np.float32([[x0 + w * yaw * 0.25 + h * pit * 0.3, cy - lh / 2], [x1 - w * yaw * 0.25 - h * pit * 0.3, cy - rh / 2],
                          [x1 - w * yaw * 0.25, cy + rh / 2], [x0 + w * yaw * 0.25, cy + lh / 2]])
        srcq = np.float32([[0, 0], [win.shape[1], 0], [win.shape[1], win.shape[0]], [0, win.shape[0]]])
        M = cv2.getPerspectiveTransform(srcq, dst)
        warped = cv2.warpPerspective(win, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
        # soft contact shadow
        sh = cv2.resize(warped[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        sh = cv2.GaussianBlur(sh, (0, 0), 9)
        sh = cv2.resize(sh, (W, H)); sh = np.roll(sh, 34, axis=0).astype(np.float32)[..., None] * (0.55 * a / 255)
        fr[:] = (fr.astype(np.float32) * (1 - sh)).astype(np.uint8)
        blend(fr, warped, 0, 0, a)

class Phone(Layer):
    """A still phone screenshot in a simple dark phone body."""
    def __init__(self, png, start, dur, x, y, h=760, **k):
        super().__init__(start, dur, fin=k.pop("fin", 0.5), fout=k.pop("fout", 0.3), **k)
        im = Image.open(png).convert("RGB"); sw = int(h * im.width / im.height)
        im = im.resize((sw, h), Image.LANCZOS)
        b = 16; body = rounded(sw + 2 * b, h + 2 * b, 46, (18, 22, 26, 255))
        m = Image.new("L", (sw, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, h - 1), 32, fill=255)
        scr = im.convert("RGBA"); scr.putalpha(m); body.alpha_composite(scr, (b, b))
        sh = Image.new("RGBA", (body.width + 100, body.height + 100), (0, 0, 0, 0))
        mm = Image.new("L", sh.size, 0); ImageDraw.Draw(mm).rounded_rectangle((50, 70, 50 + body.width, 70 + body.height), 46, fill=120)
        sh.putalpha(mm.filter(ImageFilter.GaussianBlur(22))); sh.alpha_composite(body, (50, 50))
        self.rgba = np.array(sh); self.x, self.y = x - 50, y - 50
    def draw(self, fr, lt):
        p = expo_out(lt / 0.8)
        blend(fr, self.rgba, self.x, self.y + 50 * (1 - p), self.alpha(lt))

# ---------- backgrounds ----------
@lru_cache(None)
def space_plate():
    """India from space (EOxCloudless 2024, the site's own base map), dark and soft, as a stage."""
    im = cv2.cvtColor(cv2.imread(os.path.join(REPO, "web", "vendor", "india-sat.jpg")), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]; s = 2400 / w
    im = cv2.resize(im, (2400, int(h * s)), interpolation=cv2.INTER_AREA)
    im = cv2.GaussianBlur(im, (0, 0), 7)
    f = im.astype(np.float32) / 255; g = f.mean(2, keepdims=True); f = (g * 0.4 + f * 0.6) * 0.42
    f = f * np.array([0.9, 0.97, 1.08], np.float32)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

class Plate(Layer):
    def __init__(self, start, dur, drift=(0.0, 0.0, 0.0, 120.0), **k):
        super().__init__(start, dur, **k); self.drift = drift
    def draw(self, fr, lt):
        im = space_plate(); x0, y0, x1, y1 = self.drift
        p = lt / max(self.dur, 1e-3)
        x = int(200 + (x1 - x0) * p); y = int(500 + (y1 - y0) * p)
        crop = im[y:y + H, x:x + W]
        if crop.shape[0] < H or crop.shape[1] < W: crop = cv2.resize(im, (W, H))
        a = self.alpha(lt)
        fr[:] = crop if a >= 0.999 else (fr * (1 - a) + crop * a).astype(np.uint8)

@lru_cache(None)
def sat_full():
    im = cv2.cvtColor(cv2.imread(os.path.join(REPO, "web", "vendor", "india-sat.jpg")), cv2.COLOR_BGR2RGB)
    return im

class IndiaZoom(Layer):
    """The real EOxCloudless India picture, a slow push towards Delhi."""
    def __init__(self, start, dur, z0=1.0, z1=1.35, dim=0.62, **k):
        super().__init__(start, dur, **k); self.z0, self.z1, self.dim = z0, z1, dim
    def draw(self, fr, lt):
        im = sat_full(); h, w = im.shape[:2]
        p = ease_io(lt / self.dur); z = self.z0 + (self.z1 - self.z0) * p
        # Delhi is at about (0.32, 0.27) of this picture
        cx, cy = w * (0.5 + (0.335 - 0.5) * p), h * (0.45 + (0.29 - 0.45) * p)
        vw = w / z; vh = vw * H / W
        s = W / vw
        M = np.float32([[s, 0, -(cx - vw / 2) * s], [0, s, -(cy - vh / 2) * s]])
        out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(6, 10, 18))
        f = out.astype(np.float32) * (self.dim / 255) * VIG
        a = self.alpha(lt)
        res = (np.clip(f, 0, 1) * 255).astype(np.uint8)
        fr[:] = res if a >= 0.999 else (fr * (1 - a) + res * a).astype(np.uint8)

class Func(Layer):
    """Any drawing function f(frame, local_t, alpha)."""
    def __init__(self, fn, start, dur, **k): super().__init__(start, dur, **k); self.fn = fn
    def draw(self, fr, lt): self.fn(fr, lt, self.alpha(lt))

# ---------- render ----------
def render(layers, dur, out, captions=None, offset=0.0, preview_times=None):
    """Write a segment. captions use absolute film time: t + offset."""
    n = int(round(dur * FPS))
    if preview_times is not None:
        for t in preview_times:
            fr = frame_at(layers, t, captions, offset)
            Image.fromarray(fr).save(out.replace(".mp4", f"_{t:06.2f}.jpg"), quality=88)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_at(layers, i / FPS, captions, offset).tobytes())
    p.stdin.close(); p.wait()

def frame_at(layers, t, captions=None, offset=0.0):
    fr = np.zeros((H, W, 3), np.uint8); fr[:] = INK
    for L in sorted(layers, key=lambda l: l.z):
        if L.active(t): L.draw(fr, t - L.start)
    if captions: captions.draw(fr, t + offset)
    return fr
