"""Edit the Nabhkanta demo film. Each segment is a list of layers (see fx.py), rendered in parallel.

python edit.py            render every segment, then join them
python edit.py demo 12.5  write one still of segment "demo" at 12.5 s (for review)
"""
import json, os, sys, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw
import fx
from fx import *
from plan import SEGMENTS, seg_starts, subtitles, srt

OUT = os.path.join(VID, "build"); os.makedirs(OUT, exist_ok=True)
LOGO = np.array(Image.open(os.path.join(A, "fonts", "logo.png")).convert("RGBA").resize((150, 150), Image.LANCZOS))

def fit(rect, m=40):
    x, y, w, h = rect
    return x + w / 2, y + h / 2, min(1920 / (w + 2 * m), 1080 / (h + 2 * m))

class S:
    def __init__(self, dur, fade_in=0.3, fade_out=0.3):
        self.L, self.cues, self.dur, self.fi, self.fo = [], [], dur, fade_in, fade_out
    def add(self, layer):
        layer.z = len(self.L); self.L.append(layer); return layer
    def sfx(self, t, name, db=-6.0): self.cues.append((t, name, db))
    def shot(self, path, t0, t1, src_t=0.0, a=(960, 540, 1.0), b=(960, 540, 1.1), grade="doc", fin=0.4, speed=1.0):
        return self.add(Vid(path, t0, t1 - t0, src_t, cam=[(0, *a), (t1 - t0, *b)], grade=grade, fin=fin, speed=speed))
    def img(self, rgba, t0, t1, x, y, **k): return self.add(Img(rgba, t0, t1 - t0, x, y, **k))
    def chip(self, text, t0, t1, x, y, sound=True, **k):
        an = k.pop("anchor", "tl"); enter = k.pop("enter", "rise")
        if sound: self.sfx(t0, "2356", -14)
        return self.img(chip(text, **k), t0, t1, x, y, anchor=an, enter=enter)

def shade_left(fr, lt, a, w=1100):
    g = np.linspace(0.72, 0, w, dtype=np.float32)[None, :, None] * a
    fr[:, :w] = (fr[:, :w] * (1 - g)).astype(np.uint8)

def dark(fr, lt, a, k=0.5):
    fr[:] = (fr * (1 - k * a)).astype(np.uint8)

def indian(v):
    n = int(round(v)); s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail])

# ---------------------------------------------------------------- segments
def cold(d):
    s = S(d, fade_in=0.0, fade_out=0.0); F = 8.6
    s.add(Vid(broll(4526), 0, d, 0.5, cam=[(0, 960, 540, 1.0), (F, 900, 540, 1.16)], grade="red", rect=(0, 0, 958, 1080), freeze=F))
    s.add(Vid(rec("verdict_ghazipur"), 0, d, 0.0, cam=[(0, 760, 560, 1.05), (F, 720, 470, 1.32)], rect=(962, 0, 958, 1080), freeze=F, speed=0.5))
    s.add(Func(lambda fr, lt, a: cv2.rectangle(fr, (958, 0), (962, int(1080 * ease_out(lt / 0.6))), TAPE, -1), 0, d))
    s.chip("THE OLD WAY", 0.3, d, 60, 60, size=30, weight=800, bg=(170, 40, 22, 235))
    s.chip("Spreadsheets, PDFs, a dashboard", 1.6, d, 60, 900, size=26, weight=500, bg=(19, 33, 47, 200))
    s.chip("NABHKANTA", 0.5, d, 1858, 60, anchor="tr", size=30, weight=800, bg=(10, 122, 80, 235))
    s.chip("Checked against other papers, physics and space", 2.0, d, 1858, 900, anchor="tr", size=26, weight=500, bg=(19, 33, 47, 200))
    def clock(fr, lt, a):
        cx, cy, r = 150, 820, 62
        cv2.circle(fr, (cx, cy), r, (245, 225, 220), 3, cv2.LINE_AA)
        for i in range(12):
            an = i * np.pi / 6; cv2.line(fr, (int(cx + 0.8 * r * np.sin(an)), int(cy - 0.8 * r * np.cos(an))), (int(cx + 0.92 * r * np.sin(an)), int(cy - 0.92 * r * np.cos(an))), (245, 225, 220), 2, cv2.LINE_AA)
        sec = int(min(lt, F) * 2) / 2
        an = sec * np.pi / 7.5
        cv2.line(fr, (cx, cy), (int(cx + 0.78 * r * np.sin(an)), int(cy - 0.78 * r * np.cos(an))), (230, 70, 50), 3, cv2.LINE_AA)
        cv2.circle(fr, (cx, cy), 5, (230, 70, 50), -1, cv2.LINE_AA)
    s.add(Func(clock, 0, d))
    s.img(np.array(rounded(1180, 270, 24, (13, 22, 31, 230))), 1.1, d, 960, 600, anchor="tc", enter="pop")
    s.add(Count(1.2, d - 1.2, 960, 612, 0, 46.03, lambda v: f"{v:.2f} lakh tonnes", size=104, anchor="c", run=1.8, fill=WHITE))
    s.img(text_img("officially cleared from Ghazipur, Delhi", 40, 600, TAPE, max_w=1100), 2.9, d, 960, 752, anchor="tc")
    s.img(text_img("Source: DRAP dashboard, saved 17 Dec 2026", 22, 500, (190, 200, 208), max_w=900), 3.6, d, 960, 812, anchor="tc")
    s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.5), F, d - F, fin=0.35))
    s.add(Func(lambda fr, lt, a: fr.__setitem__(slice(None), np.clip(fr.astype(np.int16) + int(200 * (1 - lt / 0.25)), 0, 255).astype(np.uint8)) if lt < 0.25 else None, F, 0.3))
    s.add(Words("Is the waste really gone?", F + 0.25, d - F - 0.25, 960, 330, size=110, anchor="c", accent=({"gone?"}, TAPE)))
    s.sfx(0.0, "1059", -16); s.sfx(1.2, "2867", -12); s.sfx(F, "2909", -5); s.sfx(F, "1133", -8); s.sfx(d - 0.5, "1492", -8)
    return s

def title(d):
    s = S(d, fade_in=0.0, fade_out=0.35)
    s.add(IndiaZoom(0, d, 1.0, 1.18, dim=0.5))
    s.img(LOGO, 0.6, d, 960, 250, anchor="tc", enter="pop")
    s.add(Words("Nabhkanta", 0.9, d - 0.9, 960, 430, size=160, anchor="c", gap=0.0))
    s.add(Words("A weighbridge in the sky", 2.2, d - 2.2, 960, 640, size=58, weight=600, fill=TAPE, anchor="c", gap=0.1))
    s.add(Func(lambda fr, lt, a: cv2.rectangle(fr, (660, 735), (660 + int(600 * ease_out(lt / 0.6)), 741), TAPE, -1), 2.8, d - 2.8))
    s.img(text_img("Base map: EOxCloudless 2024 by EOX · CC BY-NC-SA 4.0", 20, 500, (170, 180, 190), max_w=900), 0.5, d, 1880, 1040, anchor="br", enter="fade")
    s.sfx(0.6, "951", -10); s.sfx(2.2, "175", -12)
    return s

def chapter(num, name):
    def make(d):
        s = S(d, fade_in=0.12, fade_out=0.25)
        s.add(Plate(0, d)); s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.55), 0, d))
        s.img(chip(num, size=60, weight=800, fg=INK, bg=TAPE + (255,), radius=8, padx=20, pady=10), 0.05, d, 300, 470, enter="pop", fin=0.3)
        s.add(Words(name, 0.12, d - 0.12, 470, 455, size=104, gap=0.07))
        s.add(Func(lambda fr, lt, a: cv2.rectangle(fr, (300, 600), (300 + int(1320 * expo_out(lt / 0.8)), 603), (120, 140, 155), -1), 0.25, d))
        s.sfx(0.0, "1490", -9); s.sfx(0.08, "2364", -16)
        return s
    return make

def problem(d):
    s = S(d)
    s.shot(broll(42656), 0, 7.4, 0.0, (960, 540, 1.0), (960, 500, 1.12), fin=0.0)
    s.add(Func(shade_left, 0, 7.4))
    s.chip("Meera · environment auditor", 0.6, 7.2, 80, 80, size=34, weight=700)
    s.img(text_img("A fictional user. Every site, number and screen in this film is real.", 24, 500, (225, 232, 236), max_w=760, shadow=0.6), 1.2, 7.2, 80, 150)
    s.img(card("Every dumpsite, audited every year", "Solid Waste Management Rules 2026, Rule 15(10)", w=720, source="MoEFCC notification S.O. 388(E), 27 Jan 2026"), 2.8, 7.2, 1840, 330, anchor="tr")
    s.sfx(2.8, "1489", -14)
    s.shot(broll(25551), 7.2, 14.6, 1.0, (960, 540, 1.04), (1000, 560, 1.18))
    s.add(Func(shade_left, 7.4, 7.2))
    s.add(Count(8.0, 6.4, 120, 300, 0, 2607, lambda v: f"{int(v):,}", size=150, label="legacy dumpsites in India", run=1.3))
    s.add(Count(11.2, 3.2, 120, 600, 0, 31.35, lambda v: f"{v:.2f} crore t", size=110, label="of old waste still on them", run=1.2))
    s.img(text_img("Source: The Indian Express, 11 Nov 2026", 22, 500, (200, 208, 214), max_w=800, shadow=0.6), 8.4, 14.4, 120, 870)
    s.sfx(8.0, "3120", -14); s.sfx(11.2, "3120", -14)
    s.shot(broll(4069), 14.4, 18.8, 20.0, (960, 540, 1.0), (930, 540, 1.1))
    s.img(card("Paid by the tonne that leaves the site", "Ghazipur contract: weight of material leaving × rate per tonne", w=760, source="MCD tender (RFP), 2022"), 15.3, 18.6, 1840, 120, anchor="tr")
    s.sfx(15.3, "1489", -14)
    s.shot(broll(25546), 18.6, 22.9, 0.5, (960, 540, 1.02), (990, 540, 1.12))
    s.add(Func(shade_left, 18.8, 4.1))
    s.add(Words("Reported by the city, or its contractor.", 19.4, 3.3, 120, 170, size=72, max_w=900))
    s.shot(broll(4526), 22.7, 28.3, 1.0, (960, 540, 1.05), (1010, 520, 1.16))
    for i, (t, txt) in enumerate([(23.0, "Spreadsheets"), (24.2, "PDFs"), (25.3, "A dashboard")]):
        s.chip(txt, t, 28.0, 1240 + i * 40, 250 + i * 100, size=40, weight=700, bg=(255, 255, 255, 240), fg=INK, dot=RED, enter="pop")
    s.shot(broll(25552), 28.1, 31.6, 0.5, (960, 540, 1.04), (960, 560, 1.14), grade="red")
    s.add(Func(shade_left, 28.3, 3.3))
    s.add(Words("Most claims are simply trusted.", 29.0, 2.5, 120, 180, size=80, max_w=900))
    s.shot(broll(2034), 31.4, 37.0, 3.0, (960, 540, 1.0), (960, 540, 1.12))
    s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.45), 31.6, 5.4, fin=0.5))
    s.add(Words("Nobody outside the system checks where it went.", 31.7, 5.3, 960, 380, size=88, anchor="c", max_w=1500, gap=0.13, accent=({"where", "it", "went."}, TAPE)))
    return s

def solution(d):
    s = S(d)
    s.add(Plate(0, 11.3))
    home = Vid(rec("home"), 0, 11.3, 0.5, cam=[(0, 960, 470, 1.35), (11.3, 980, 460, 1.42)])
    s.add(Window(home, 0, 11.3, "nabhkanta.vercel.app", width=1200, cx=1210, cy=540, yaw=(0.07, 0.02)))
    s.img(text_img("Takes the government's own figures", 40, 800, WHITE, max_w=520, shadow=0.6), 2.9, 11.2, 70, 280)
    s.img(text_img("and tests every claim against", 28, 500, (200, 210, 216), max_w=520, shadow=0.6), 4.3, 11.2, 70, 410)
    for i, (t, txt, col) in enumerate([(6.1, "Other official papers", BLUE), (7.8, "The laws of physics", TAPE), (9.2, "The view from space", GREEN)]):
        s.chip(txt, t, 11.2, 70, 480 + i * 82, size=32, weight=700, bg=(255, 255, 255, 242), fg=INK, dot=col, enter="pop")
    s.sfx(0.0, "3120", -12)
    s.add(Fill(11.2, d - 11.2, PAPER, fin=0.3))
    s.img(text_img("Every site gets one of three answers", 54, 800, INK, max_w=1600), 11.4, d, 100, 40)
    for i, (t, name, cy) in enumerate([(13.3, "kodungaiyur", 262), (14.4, "ghazipur", 262), (15.6, "bhalswa", 272)]):
        y = 150 + i * 270
        s.img(np.array(rounded(1736, 266, 18, (214, 221, 217, 255))), t, d, 92, y - 8, fin=0.45)
        s.add(Vid(rec("verdict_" + name), t, d - t, 0.0, cam=[(0, 960, cy, 5.0)], rect=(100, y, 1720, 250), speed=0.5, fin=0.45))
        s.sfx(t, "2364", -14)
    s.chip("A verdict is about the figures. It never accuses anyone.", 19.4, d, 960, 40, size=28, weight=600, anchor="tc", sound=False)
    return s

def features(d):
    s = S(d)
    ROWS = [[392, 190, 1136, 97], [392, 299, 1136, 97], [392, 408, 1136, 97], [392, 517, 1136, 97], [392, 625, 1136, 119]]
    T = [2.8, 5.0, 8.4, 12.1, 13.6, 18.4]
    keys = [(0, 960, 470, 1.38), (2.5, 960, 470, 1.38)]
    for i, r in enumerate(ROWS):
        cy = r[1] + r[3] / 2
        keys += [(T[i] + 0.55, 960, cy, 1.62), (T[i + 1] - 0.05, 960, cy, 1.62)]
    v = s.add(Vid(rec("checks"), 0, 18.4, 0.0, cam=keys, fin=0.0))
    for i, r in enumerate(ROWS):
        s.add(Spot(v, r, T[i], T[i + 1] - T[i], dim=0.5)); s.sfx(T[i], "2568", -12)
    s.chip("Five checks on every claim", 0.4, 2.7, 60, 50, size=34, weight=700)
    s.add(Vid(rec("near"), 18.4, 3.9, 1.4, cam=[(0, 960, 293, 1.55), (3.9, 900, 293, 1.78)], fin=0.3))
    s.chip("Who lives next to it", 18.6, 22.2, 60, 40, size=32, weight=700)
    s.add(Vid(rec("gone"), 22.2, 2.7, 2.0, cam=[(0, 744, 267, 2.1), (2.7, 744, 267, 2.3)], fin=0.3))
    s.chip("Where did the waste go?", 22.3, 24.9, 60, 40, size=32, weight=700)
    s.add(Plate(24.8, d - 24.8, fin=0.3))
    sheet = Vid(rec("extras"), 24.8, d - 24.8, 9.2, cam=[(0, 960, 600, 1.15), (d - 24.8, 960, 640, 1.35)])
    s.add(Window(sheet, 24.8, d - 24.8, "nabhkanta.vercel.app/site.html?site=ghazipur", width=1280, cx=960, cy=590, yaw=(-0.04, 0.02)))
    s.chip("One-page evidence sheet", 24.9, d, 60, 30, size=30, weight=700)
    s.chip("A source behind every number", 26.0, d, 1860, 30, size=30, weight=700, anchor="tr", bg=TAPE + (245,), fg=INK)
    s.sfx(24.8, "1490", -12)
    return s

def tech(d):
    s = S(d)
    s.shot(broll(1728), 0, 3.4, 2.0, (960, 540, 1.05), (960, 540, 1.2), grade="cool", fin=0.0)
    s.add(Words("Under the hood", 0.2, 3.0, 960, 440, size=110, anchor="c"))
    s.add(Plate(3.2, 12.4, fin=0.3)); s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.35), 3.2, 12.4))
    NODES = [(3.3, 270, "Official dashboard", "DRAP, saved with a date"), (4.9, 730, "Python pipeline", "5 checks · 192 unit tests"),
             (6.2, 1190, "Plain data files", "81 sites, 207 files fingerprinted"), (8.3, 1650, "Website", "Plain HTML. Works offline.")]
    for t, x, a, b in NODES:
        s.img(card(a, b, w=400, size=36, body_size=26), t, 15.6, x, 300, anchor="tc", enter="pop")
        s.sfx(t, "2364", -14)
    def arrow(x0, x1, y=395):
        def f(fr, lt, a):
            e = x0 + (x1 - x0) * ease_out(lt / 0.45)
            cv2.line(fr, (x0, y), (int(e), y), TAPE, 4, cv2.LINE_AA)
            if lt > 0.3: cv2.fillPoly(fr, [np.array([[int(e) + 2, y], [int(e) - 14, y - 10], [int(e) - 14, y + 10]], np.int32)], TAPE, cv2.LINE_AA)
        return f
    for (t, x, *_), (t2, x2, *_) in zip(NODES, NODES[1:]):
        s.add(Func(arrow(x + 205, x2 - 215), t2 - 0.35, 15.6 - t2 + 0.35))
    for i, txt in enumerate(["Court and CPCB papers", "Sentinel-2 pictures", "ICESat-2 laser", "WorldPop"]):
        s.chip(txt, 5.3 + i * 0.15, 15.6, 520 + (i % 2) * 250, 560 + (i // 2) * 64, size=22, weight=600, sound=False, bg=(255, 255, 255, 225), fg=INK)
    for t, txt in [(10.8, "No server"), (11.7, "No login"), (13.5, "Works with the internet off")]:
        x = {10.8: 520, 11.7: 790, 13.5: 1060}[t]
        s.chip(txt, t, 15.6, x, 760, size=34, weight=800, bg=TAPE + (250,), fg=INK, enter="pop")
    s.shot(broll(21606), 15.5, 19.8, 1.0, (960, 540, 1.04), (980, 540, 1.16), grade="cool")
    s.chip("Our AI: LightGBM on yearly Sentinel-2 pictures", 16.6, 19.7, 60, 50, size=32, weight=700)
    s.add(Plate(19.6, 8.4, fin=0.3))
    mv = Vid(rec("model"), 19.6, 8.4, 3.0, cam=[(0, 960, 415, 1.5), (8.4, 960, 430, 1.62)], speed=0.8)
    s.add(Window(mv, 19.6, 8.4, "nabhkanta.vercel.app/site.html?site=ghazipur", width=1080, cx=600, cy=520, yaw=(0.05, 0.0)))
    s.add(Bars(21.8, 6.0, 1220, 330, [("Our AI (LightGBM)", 0.879, BLUE, "0.88"), ("Bare-soil index", 0.668, GREY, "0.67")], 1.0, w=620, title="Score on 20 whole sites it never saw"))
    s.img(text_img("AUC, higher is better · leave-one-whole-site-out · 135,761 pixels", 21, 500, (210, 218, 224), max_w=620, shadow=0.6), 23.0, 27.9, 1190, 620)
    s.sfx(21.8, "3120", -13)
    tv = s.add(Vid(rec("tests"), 27.8, 3.6, 1.0, cam=[(0, 960, 608, 1.3), (3.6, 960, 600, 1.4)], fin=0.3))
    s.add(Func(shade_left, 27.8, 3.6))
    s.add(Count(28.3, 3.0, 110, 330, 0, 192, lambda v: f"{int(v)}", size=200, label="unit tests · all OK", label_size=40, run=1.0))
    s.chip("15 page test suites: all checks pass", 29.4, 31.3, 110, 640, size=28, weight=600)
    s.add(Fill(31.2, d - 31.2, (10, 16, 24), fin=0.3))
    man = json.load(open(os.path.join(REPO, "web", "data", "manifest.json"), encoding="utf-8"))["files"]
    lines = [f"{h}  {p}" for p, h in list(man.items())]
    mono = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 24)
    wall = Image.new("RGBA", (1920, 34 * len(lines)), (0, 0, 0, 0)); dw = ImageDraw.Draw(wall)
    for i, l in enumerate(lines): dw.text((60, i * 34), l, font=mono, fill=(90, 150, 120, 150))
    wall = np.array(wall)
    s.add(Func(lambda fr, lt, a: blend(fr, wall, 0, -lt * 70, a), 31.2, d - 31.2, fin=0.4))
    s.img(card("207 files · SHA-256 fingerprints", "Listed in manifest.json, time-stamped with OpenTimestamps.", w=820, source="Any later change to a file would show."), 31.3, d, 960, 330, anchor="tc", enter="pop")
    s.chip("Time-stamped", 33.4, d, 960, 610, size=34, weight=800, anchor="tc", bg=TAPE + (250,), fg=INK, enter="pop")
    s.sfx(31.3, "2995", -10)
    return s

def objection(d):
    s = S(d)
    s.add(Plate(0, 5.1)); s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.5), 0, 5.1))
    s.img(chip("THE JUDGE'S OBJECTION", size=34, weight=800, fg=INK, bg=TAPE + (255,), radius=8), 0.15, 5.0, 960, 280, anchor="tc", enter="pop")
    s.add(Words("What if the data is missing, or a check isn't good enough?", 0.4, 4.6, 960, 400, size=82, anchor="c", max_w=1500, gap=0.08))
    s.sfx(0.1, "2903", -8)
    nv = s.add(Vid(rec("notrun"), 5.0, 5.8, 0.0, cam=[(0, 960, 560, 1.4), (2.2, 960, 560, 1.4), (2.9, 960, 688, 1.58)], fin=0.25))
    s.add(Spot(nv, [392, 517, 1136, 342], 7.6, 3.1, dim=0.5))
    s.chip("Activity (radar) failed our own test: switched off at all 81 sites", 6.8, 10.7, 60, 40, size=30, weight=700)
    s.sfx(7.0, "2568", -12)
    lv = s.add(Vid(rec("listpage"), 10.7, d - 10.7, 7.9, cam=[(0, 960, 480, 1.5), (d - 10.7, 960, 470, 1.6)], speed=0.8, fin=0.25))
    s.sfx(10.7 + (8.8 - 7.9) / 0.8, "2568", -12)
    s.chip("49 of 81 sites: Cannot tell", 11.0, d, 60, 40, size=32, weight=700, bg=(95, 111, 128, 240))
    s.img(card("We never loosen a threshold", "to get a nicer answer.", w=760, size=46, body_size=32), 13.3, d, 960, 640, anchor="tc", enter="pop")
    s.sfx(13.3, "2995", -10)
    return s

def demo(d):
    s = S(d)
    sv = s.add(Vid(rec("search"), 0, 9.0, 0.0, cam=[(0, 960, 540, 1.3), (0.7, 660, 560, 2.0), (5.6, 660, 560, 2.0), (6.3, 890, 330, 1.75)], fin=0.0))
    s.add(Spot(sv, [392, 276, 992, 82], 6.4, 2.6, dim=0.45))
    s.sfx(0.8, "2568", -10); s.sfx(2.4, "2531", -14); s.sfx(5.3, "2568", -10)
    s.add(Vid(rec("records"), 9.0, 8.0, 3.2, cam=[(0, 960, 520, 1.5), (1.6, 960, 400, 1.63)], fin=0.25))
    s.img(card("140.00 lakh t", "Original waste, in a CPCB report to the NGT", w=700, size=50, accent=RED, source="NGT case OA 481/2024"), 10.6, 17.0, 170, 700, enter="pop")
    s.img(card("111.83 lakh t", "What the DRAP dashboard says now", w=700, size=50, accent=BLUE, source="DRAP dashboard, saved 17 Dec 2026"), 13.1, 17.0, 1010, 700, enter="pop")
    s.sfx(10.6, "2364", -12); s.sfx(13.1, "2364", -12)
    s.add(Vid(rec("slider"), 17.0, 5.9, 1.0, cam=[(0, 760, 640, 1.25), (0.9, 694, 780, 1.69)], fin=0.25))
    s.chip("2018-19: 57.1 acres of open dump", 21.4, 26.3, 60, 40, size=30, weight=700, bg=(255, 255, 255, 240), fg=INK, dot=BLUE)
    s.add(Vid(rec("waste"), 22.8, 3.6, 2.0, cam=[(0, 960, 420, 1.58), (3.6, 960, 420, 1.7)], fin=0.25))
    s.chip("2026-27: 57.4 acres, ± 7.2  →  Cannot tell", 24.0, 26.3, 60, 112, size=30, weight=700, bg=(95, 111, 128, 240))
    mv = s.add(Vid(rec("mound"), 26.4, 10.2, 0.4, cam=[(0, 960, 434, 1.6), (6.9, 960, 434, 1.6), (7.7, 640, 330, 2.5)], fin=0.25))
    s.add(Spot(mv, [1235, 131, 272, 100], 30.0, 3.0, dim=0.45))
    s.chip("NASA ICESat-2, 27 May 2025: 0.1 m lower, error ± 2.9 m", 30.1, 36.5, 60, 40, size=30, weight=700)
    nv = s.add(Vid(rec("near"), 36.6, 4.0, 1.2, cam=[(0, 900, 293, 1.75), (4.0, 820, 290, 2.05)], fin=0.25))
    s.add(Spot(nv, [392, 137, 1136, 313], 37.0, 3.6, dim=0.35, ring=False))
    s.chip("About 4,02,000 people within 2 km · WorldPop 2020 estimate", 37.0, 40.5, 60, 40, size=30, weight=700)
    gv = s.add(Vid(rec("gone"), 40.6, 8.6, 0.4, cam=[(0, 744, 265, 2.2), (8.6, 744, 270, 2.45)], fin=0.25))
    s.add(Spot(gv, [392, 136, 704, 56], 41.1, 4.6, dim=0.45))
    s.img(card("No public record of where it went", "35.45 to 43.73 lakh t of soil and stones", w=780, accent=RED), 46.6, 49.2, 960, 690, anchor="tc", enter="pop")
    s.sfx(46.6, "2995", -10)
    s.add(Vid(rec("bandhwari"), 49.2, 18.4, 0.0, cam=[(0, 960, 560, 1.45), (18.4, 960, 540, 1.62)], speed=0.978, fin=0.25))
    s.img(card("Official joint inspection, 20 June 2025", "HSPCB and the Mines Department found waste buried in pits at Dhauj, Faridabad", w=700, source="NGT case OA 323/2025"), 51.8, 58.3, 1860, 40, anchor="tr", enter="pop")
    s.sfx(51.8, "1489", -14)
    s.chip("From space: more change than 97 to 100% of 300 nearby fields", 59.8, 67.5, 60, 40, size=30, weight=700)
    s.img(chip("Consistent with the record", size=60, weight=800, bg=(10, 122, 80, 245), padx=40, pady=22, dot=WHITE), 65.2, 67.5, 960, 470, anchor="tc", enter="pop")
    s.sfx(65.2, "2867", -8)
    ndv = s.add(Vid(rec("nanded"), 67.6, 3.4, 2.6, cam=[(0, 960, 575, 1.63)], fin=0.25))
    s.add(Spot(ndv, [413, 421, 1094, 309], 68.4, 2.6, dim=0.45))
    s.add(Plate(70.9, d - 70.9, fin=0.3))
    s.add(Bars(71.0, d - 71.0, 560, 330, [("Nanded's figures need", 23.5, RED, "23.5 t"), ("Solid rock weighs about", 2.65, GREY, "2.65 t")], 25.0, w=800, title="Tonnes in every cubic metre"))
    s.img(text_img("7.14 lakh t on 2.5 acres, 3 m high (DRAP dashboard)", 24, 500, (210, 218, 224), max_w=900, shadow=0.6), 71.6, d, 960, 660, anchor="tc")
    s.sfx(71.0, "3120", -12)
    return s

def impact(d):
    s = S(d)
    s.add(Vid(rec("listpage"), 0, 6.8, 0.3, cam=[(0, 960, 480, 1.5), (6.8, 960, 470, 1.62)], fin=0.0))
    s.sfx(1.3, "2568", -12)
    s.chip("81 dumpsites screened", 1.8, 6.7, 60, 40, size=34, weight=700)
    s.chip("30 don't add up", 4.9, 6.7, 60, 116, size=34, weight=800, bg=(200, 54, 27, 240))
    s.shot(broll(44644), 6.6, 12.0, 2.0, (960, 540, 1.02), (960, 540, 1.12), grade="dusk")
    s.chip("Where to send a drone or a field team first", 8.3, 11.9, 60, 40, size=32, weight=700)
    s.shot(broll(41375), 11.8, 19.4, 1.0, (960, 540, 1.02), (990, 540, 1.14), grade="dusk")
    s.add(Func(shade_left, 11.8, 7.6))
    s.img(card("Built for the people who run the audits", "MoHUA's national legacy-waste programme (DRAP) and State Pollution Control Boards", w=820), 12.8, 19.3, 80, 160)
    s.sfx(12.8, "1489", -14)
    s.shot(broll(44708), 19.2, d, 0.5, (960, 540, 1.02), (960, 540, 1.12), grade="dusk")
    s.add(Func(shade_left, 19.2, d - 19.2))
    s.img(chip("NEXT", size=34, weight=800, fg=INK, bg=TAPE + (255,), radius=8), 19.3, d, 80, 120, enter="pop")
    for i, (t, txt) in enumerate([(20.1, "All 2,607 dumpsites"), (22.5, "A scan for new dumps nearby"), (24.6, "A fresh check after every official update")]):
        s.img(card(f"{i + 1}   {txt}", w=820, size=38), t, d, 80, 200 + i * 140, enter="rise")
        s.sfx(t, "2364", -14)
    return s

def close(d):
    s = S(d, fade_out=0.0)
    s.shot(broll(42664), 0, 5.4, 0.5, (960, 540, 1.02), (980, 520, 1.14), grade="dusk")
    s.add(Func(shade_left, 0, 5.4))
    s.add(Words("Now she knows which ones.", 2.4, 3.0, 120, 200, size=80, max_w=900))
    s.add(IndiaZoom(5.2, d - 5.2, 1.18, 1.0, dim=0.42, fin=0.5))
    s.img(LOGO, 5.6, d, 960, 250, anchor="tc", enter="pop")
    s.add(Words("Nabhkanta", 5.9, d - 5.9, 960, 430, size=160, anchor="c", gap=0.0))
    s.add(Words("A weighbridge in the sky", 6.5, d - 6.5, 960, 640, size=58, weight=600, fill=TAPE, anchor="c", gap=0.09))
    s.sfx(5.6, "951", -10)
    return s

def end(d):
    s = S(d, fade_in=0.0, fade_out=0.9)
    s.add(IndiaZoom(0, d, 1.0, 0.97, dim=0.42))
    s.add(Func(lambda fr, lt, a: dark(fr, lt, a, 0.25), 0, d, fin=0.6))
    s.img(LOGO, 0, d, 960, 150, anchor="tc", fin=0.0)
    s.img(text_img("Nabhkanta", 120, 800, WHITE, max_w=1400, shadow=0.5), 0, d, 960, 300, anchor="tc", fin=0.0)
    s.img(text_img("A weighbridge in the sky", 50, 600, TAPE, max_w=1400), 0, d, 960, 455, anchor="tc", fin=0.0)
    s.img(chip("nabhkanta.vercel.app", size=40, weight=800, fg=INK, bg=TAPE + (255,)), 0.3, d, 960, 560, anchor="tc", enter="pop")
    s.img(text_img("No More Hacks  ·  Parallax Hackathon 2026", 34, 700, WHITE, max_w=1400, shadow=0.5), 0.6, d, 960, 670, anchor="tc")
    s.img(text_img("Abhay Hanchate  ·  Lokesh Ture  ·  Parth Patil  ·  Shraddha Pawade", 30, 500, (215, 224, 230), max_w=1600, shadow=0.5), 0.8, d, 960, 730, anchor="tc")
    s.img(text_img("Footage, music and sound: Mixkit (free licences) · Narration: synthetic voice (Kokoro-82M) · Base map: EOxCloudless 2024 by EOX, CC BY-NC-SA 4.0 · "
                   "Data: DRAP dashboard, Copernicus Sentinel-2, NASA ICESat-2, WorldPop, OpenStreetMap", 20, 500, (165, 176, 186), max_w=1500, align="center"), 1.0, d, 960, 900, anchor="tc", enter="fade")
    return s

MAKERS = {"cold": cold, "title": title, "problem": problem, "solution": solution, "features": features, "tech": tech,
          "objection": objection, "demo": demo, "impact": impact, "close": close, "end": end,
          "ch1": chapter("01", "THE PROBLEM"), "ch2": chapter("02", "THE SOLUTION"), "ch3": chapter("03", "KEY FEATURES"),
          "ch4": chapter("04", "HOW IT WORKS"), "ch5": chapter("05", "LIVE DEMO"), "ch6": chapter("06", "IMPACT AND WHAT'S NEXT")}

# ---------------------------------------------------------------- render
CAPS = None
def caption_layer():
    global CAPS
    if CAPS is None: CAPS = Captions(subtitles())
    return CAPS

def frame(seg, s, t, off):
    fr = frame_at(s.L, t)
    a = 1.0
    if s.fi and t < s.fi: a = t / s.fi
    if s.fo and t > s.dur - s.fo: a = min(a, (s.dur - t) / s.fo)
    if a < 1: fr = (fr * max(0.0, a)).astype(np.uint8)
    caption_layer().draw(fr, t + off)
    return fr

def render_seg(seg):
    st, _ = seg_starts(); d = dict((k, v) for k, v, _ in SEGMENTS)[seg]
    s = MAKERS[seg](d); out = os.path.join(OUT, f"{seg}.mp4")
    n = int(round(d * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(seg, s, i / FPS, st[seg]).tobytes())
    p.stdin.close(); p.wait()
    return seg, [(st[seg] + t, nme, db) for t, nme, db in s.cues]

if __name__ == "__main__":
    if len(sys.argv) >= 3:
        seg = sys.argv[1]; st, _ = seg_starts(); d = dict((k, v) for k, v, _ in SEGMENTS)[seg]; s = MAKERS[seg](d)
        for t in map(float, sys.argv[2:]):
            Image.fromarray(frame(seg, s, t, st[seg])).save(os.path.join(OUT, f"still_{seg}_{t:05.1f}.jpg"), quality=90)
        sys.exit()
    segs = sys.argv[1:] or [k for k, _, _ in SEGMENTS]
    with Pool(min(6, len(segs))) as pool:
        res = pool.map(render_seg, sorted(segs, key=lambda k: -dict((a, b) for a, b, _ in SEGMENTS)[k]))
    cues = json.load(open(os.path.join(OUT, "cues.json"))) if os.path.exists(os.path.join(OUT, "cues.json")) else {}
    for seg, c in res: cues[seg] = c
    json.dump(cues, open(os.path.join(OUT, "cues.json"), "w"), indent=1)
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for k, _, _ in SEGMENTS: f.write(f"file '{k}.mp4'\n")
    srt(os.path.join(REPO, "demo_video.srt"))
    print("done", res and len(res))
