"""The film's timeline: segment lengths, where each voice line starts, and the subtitles."""
import json, os, re

TOOLS = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(TOOLS)

# (segment id, length in s, [(voice line, start inside the segment)])
SEGMENTS = [
    ("cold", 11.0, [("s01", 1.2)]),
    ("title", 5.0, [("s02", 0.9)]),
    ("ch1", 1.7, []),
    ("problem", 37.0, [("s03", 0.4), ("s04", 14.4), ("s05", 28.9)]),
    ("ch2", 1.7, []),
    ("solution", 21.9, [("s06", 0.3), ("s07", 11.0)]),
    ("ch3", 1.7, []),
    ("features", 28.4, [("s08", 0.3), ("s09", 18.5)]),
    ("ch4", 1.7, []),
    ("tech", 37.0, [("s10", 0.3), ("s11", 15.5), ("s12", 27.8)]),
    ("objection", 16.8, [("s13", 1.8)]),
    ("ch5", 1.7, []),
    ("demo", 78.0, [("s14", 1.6), ("s15", 17.0), ("s16", 26.4), ("s17", 40.6), ("s18", 49.2), ("s19", 67.6)]),
    ("ch6", 1.7, []),
    ("impact", 27.8, [("s20", 0.3), ("s21", 11.8)]),
    ("close", 8.6, [("s22", 0.4)]),
    ("end", 7.0, []),
]

def seg_starts():
    t, out = 0.0, {}
    for sid, d, _ in SEGMENTS:
        out[sid] = t; t += d
    return out, t

def vo_times():
    """Absolute start of every voice line."""
    st, _ = seg_starts()
    return {vid: st[sid] + off for sid, _, lines in SEGMENTS for vid, off in lines}

def vo_at(seg, vid, word=None, nth=0):
    """Time inside a segment of a voice line, or of a word in it (as whisper heard it)."""
    off = dict(next(l for s, _, l in SEGMENTS if s == seg))[vid]
    if word is None: return off
    ws = WORDS[vid]; k = 0
    for w in ws:
        if w["w"].lower().strip(".,?!").startswith(word.lower()):
            if k == nth: return off + w["s"]
            k += 1
    raise KeyError((vid, word))

WORDS = json.load(open(os.path.join(VID, "vo_words.json"), encoding="utf-8"))

# whisper's spelling -> how the subtitles should read
FIX = {"Mira": "Meera", "Mira's": "Meera's", "Gazipur,": "Ghazipur,", "Bondwari,": "Bandhwari,", "Bondwari.": "Bandhwari.",
       "NubKonta.": "Nabhkanta.", "NubKonta": "Nabhkanta", "waybridge": "weighbridge", "tons": "tonnes", "tons.": "tonnes.",
       "ton": "tonne", "PDFS,": "PDFs,", "kilometers,": "kilometres,", "kilometers.": "kilometres.", "meters": "metres",
       "meter.": "metre.", "Program": "programme", "Activity": "Activity,", "said,": "said",
       "says,": "says", "cannot": "Cannot", "consistent": "Consistent", "inconsistent,": "Inconsistent,",
       "dump": "dump", "Boards.": "Boards."}

def _tokens(vid):
    ws = [dict(w) for w in WORDS[vid]]
    out = []
    for w in ws:
        t = w["w"]
        if out and (t[:1] in ",." and out[-1]["w"][-1:].isdigit() or t.startswith("-")):
            out[-1]["w"] += t; out[-1]["e"] = w["e"]; continue
        if t[:1] == "." and t[1:2].isdigit(): t = "0" + t
        w["w"] = t; out.append(w)
    # whole-phrase repairs
    joined = []
    i = 0
    while i < len(out):
        a = out[i]; b = out[i + 1] if i + 1 < len(out) else None
        pair = (a["w"], b["w"]) if b else None
        if pair in {("Ghazi", "Pur"), ("gauzy", "purr.")}:
            joined.append({"w": "Ghazipur" + ("." if pair[1].endswith(".") else ""), "s": a["s"], "e": b["e"]}); i += 2; continue
        if pair in {("Nub", "Konta,"), ("Nub", "Konta")}:
            joined.append({"w": "Nabhkanta,", "s": a["s"], "e": b["e"]}); i += 2; continue
        a["w"] = FIX.get(a["w"], a["w"])
        joined.append(a); i += 1
    for w in joined:
        if w["w"] == "4,00,000": w["w"] = "4 lakh"
        w["w"] = w["w"].replace("NubKonta", "Nabhkanta")
    if vid == "s01" and joined[0]["w"] == "46": joined[0]["w"] = "Forty-six"
    if vid in ("s19", "s05"): joined[0]["w"] = joined[0]["w"].capitalize()
    if vid == "s07":
        for w in joined:
            if w["w"] == "Cannot": w["w"] = "Cannot"
    return joined

def chunks(vid, max_words=7):
    """Each sentence is cut into the fewest balanced pieces of at most max_words, preferring cuts after commas."""
    toks = _tokens(vid); sents, cur = [], []
    for w in toks:
        cur.append(w)
        if w["w"][-1] in ".?!": sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    for sn in sents:
        n = len(sn); k = -(-n // max_words); start = 0
        for j in range(1, k):
            ideal = round(n * j / k); best, score = ideal, 9
            for c in range(max(start + 2, ideal - 2), min(n - 1, ideal + 2) + 1):
                if c - start > max_words: continue
                sc = abs(c - ideal) - (1.6 if sn[c - 1]["w"][-1] in ",:" else 0)
                if sc < score: best, score = c, sc
            out.append(sn[start:best]); start = best
        out.append(sn[start:])
    return [(c[0]["s"], c[-1]["e"], " ".join(w["w"] for w in c)) for c in out]

def subtitles():
    """[(start, end, text)] in film time."""
    vt = vo_times(); items = []
    for vid in sorted(vt, key=vt.get):
        for s, e, txt in chunks(vid):
            items.append([vt[vid] + s - 0.05, vt[vid] + e + 0.3, txt])
    for a, b in zip(items, items[1:]):
        if a[1] > b[0] - 0.04: a[1] = b[0] - 0.04
    return [tuple(x) for x in items]

def srt(path):
    def ts(t):
        ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(path, "w", encoding="utf-8") as f:
        for i, (s, e, t) in enumerate(subtitles(), 1):
            f.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")

if __name__ == "__main__":
    st, total = seg_starts()
    print("total", round(total, 2))
    for k, v in st.items(): print(f"{k:10s} {v:7.2f}")
    for s, e, t in subtitles(): print(f"{s:7.2f} {e:7.2f} {t}")
