"""Record every screen take of the real site. Run: python takes.py [take ...]"""
import sys
from rec import *

TAKES = {}
def take(fn): TAKES[fn.__name__] = fn; return fn

def pin(page, slug): return page.locator(f'#map a.pin[href*="site={slug}"]').first

@take
def home(b):  # s06: the product, calm
    pg = new_page(b); goto(pg, "index.html"); move(pg, 1500, 900, 0.01)
    r = Recorder(pg, "home"); r.start()
    hold(pg, 0.8)
    move_to(pg, pin(pg, "ghazipur"), 1.6); hold(pg, 1.6)
    move_to(pg, pin(pg, "kodungaiyur"), 1.4); hold(pg, 1.4)
    move_to(pg, pin(pg, "bandhwari"), 1.2); hold(pg, 1.4)
    move(pg, 520, 820, 1.4); hold(pg, 1.5)
    r.stop()

@take
def search(b):  # s14 a: search, pick, land on the verdict
    pg = new_page(b); goto(pg, "index.html"); move(pg, 900, 980, 0.01)
    r = Recorder(pg, "search"); r.start()
    hold(pg, 0.4)
    box = pg.locator("#search input").first
    move_to(pg, box, 0.9, 0.3); click(pg, 0.2)
    for ch in "Ghazi":
        pg.keyboard.type(ch); hold(pg, 0.16)
    hold(pg, 0.7)
    move_to(pg, pg.locator("#search button").first, 0.7, 0.35); click(pg, 0.05)
    pg.wait_for_load_state("networkidle"); hold(pg, 0.6)
    move_to(pg, pg.locator("#verdict"), 0.9); hold(pg, 1.6)
    r.stop()

@take
def records(b):  # s14 b: open the Records check
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); move(pg, 1200, 700, 0.01)
    r = Recorder(pg, "records"); r.start()
    hold(pg, 0.3)
    scroll_to(pg, "#checks", 170, 1.3)
    t1 = pg.locator("#checks details").nth(0).locator("summary")
    move_to(pg, t1, 0.8, 0.25); click(pg, 0.5)
    scroll_by(pg, 120, 0.8)
    move(pg, 760, 560, 0.9); hold(pg, 3.2)
    r.stop()

@take
def slider(b):  # s15 a: drag the before/after slider
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); move(pg, 1300, 760, 0.01)
    r = Recorder(pg, "slider"); r.start()
    rng = pg.locator("#pictures input[type=range]").first
    bb = pg.locator("#pictures .stage").first.bounding_box()
    cx, cy = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    hold(pg, 0.3)
    drag(pg, cx, cy, bb["x"] + bb["width"] * 0.1, cy, 1.4)
    hold(pg, 0.3)
    drag(pg, bb["x"] + bb["width"] * 0.1, cy, bb["x"] + bb["width"] * 0.9, cy, 1.9)
    hold(pg, 0.3)
    drag(pg, bb["x"] + bb["width"] * 0.9, cy, cx, cy, 1.0)
    hold(pg, 0.6)
    r.stop()

@take
def waste(b):  # s15 b: acres by year
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#gone-title", 60, 0.01); move(pg, 1500, 600, 0.01)
    r = Recorder(pg, "waste"); r.start()
    scroll_to(pg, "#waste", 150, 1.4)
    pts = pg.locator("#waste circle")
    if pts.count():
        move_to(pg, pts.first, 0.9); hold(pg, 0.9)
        move_to(pg, pts.last, 1.4); hold(pg, 1.2)
    else:
        hold(pg, 3)
    r.stop()

@take
def mound(b):  # s16 a: laser height, then and now
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#waste", 120, 0.01); move(pg, 1400, 500, 0.01)
    r = Recorder(pg, "mound"); r.start()
    scroll_to(pg, "#mound", 110, 1.3)
    s = pg.locator(".mound-slider").first; bb = s.bounding_box()
    y = bb["y"] + bb["height"] / 2
    drag(pg, bb["x"] + bb["width"] - 4, y, bb["x"] + 6, y, 1.8); hold(pg, 0.3)
    drag(pg, bb["x"] + 6, y, bb["x"] + bb["width"] - 4, y, 1.6); hold(pg, 0.3)
    move_to(pg, pg.locator(".mound-big").first, 0.9); hold(pg, 1.6)
    r.stop()

@take
def near(b):  # s16 b / s09: who lives next to it
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); move(pg, 1400, 400, 0.01)
    r = Recorder(pg, "near"); r.start()
    scroll_to(pg, ".near h2", 90, 1.3)
    move_to(pg, pg.locator("#near").first, 0.9, 0.35, 0.4); hold(pg, 2.6)
    r.stop()

@take
def gone(b):  # s17: where did the waste go (Ghazipur)
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#checks", 100, 0.01); move(pg, 1500, 400, 0.01)
    r = Recorder(pg, "gone"); r.start()
    scroll_to(pg, ".gone h2", 90, 1.3)
    move_to(pg, pg.locator("#gone p").first, 1.0, 0.62, 0.5); hold(pg, 1.6)
    move_to(pg, pg.locator("#gone .card, #gone .none, #gone p").nth(2), 1.0, 0.5, 0.5); hold(pg, 2.6)
    r.stop()

@take
def bandhwari(b):  # s18: a place a record names, checked from space
    pg = new_page(b); goto(pg, "site.html?site=bandhwari"); scroll_to(pg, "#checks", 100, 0.01); move(pg, 1500, 400, 0.01)
    r = Recorder(pg, "bandhwari"); r.start()
    scroll_to(pg, ".gone h2", 40, 1.3); hold(pg, 0.8)
    scroll_by(pg, 330, 1.4)
    move(pg, 700, 640, 1.0); hold(pg, 1.6)
    move(pg, 1240, 640, 1.0); hold(pg, 1.6)
    scroll_by(pg, 720, 1.6); hold(pg, 0.6)
    move(pg, 1500, 330, 1.0); hold(pg, 2.2)
    r.stop()

@take
def nanded(b):  # s19: physics
    pg = new_page(b); goto(pg, "site.html?site=nanded-waghala"); move(pg, 1400, 800, 0.01)
    r = Recorder(pg, "nanded"); r.start()
    hold(pg, 0.4)
    scroll_to(pg, "#checks", 160, 1.3)
    t2 = pg.locator("#checks details").nth(1).locator("summary")
    move_to(pg, t2, 0.8, 0.25); click(pg, 0.5)
    move(pg, 900, 560, 0.9); hold(pg, 3.4)
    r.stop()

@take
def checks(b):  # s08: the five checks, hovered as they are named
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#checks", 190, 0.01); move(pg, 1500, 300, 0.01)
    r = Recorder(pg, "checks"); r.start()
    rows = pg.locator("#checks details summary")
    hold(pg, 1.6)
    for i, wait in enumerate([1.6, 1.8, 3.0, 1.2, 3.4]):
        move_to(pg, rows.nth(i), 0.6, 0.18); hold(pg, wait)
    r.stop()

@take
def extras(b):  # s09: neighbours, where it went, evidence sheet
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, ".near h2", 90, 0.01); move(pg, 1400, 500, 0.01)
    r = Recorder(pg, "extras"); r.start()
    hold(pg, 1.6)
    scroll_to(pg, ".gone h2", 90, 1.2); hold(pg, 1.2)
    scroll_to(pg, ".sheet-box", 120, 1.4)
    move_to(pg, pg.locator(".sheet-box summary"), 0.7, 0.2); click(pg, 0.4)
    scroll_by(pg, 260, 1.0); hold(pg, 1.6)
    r.stop()

@take
def verdicts(b):  # s07: one site per verdict
    for slug in ("kodungaiyur", "ghazipur", "bhalswa"):
        pg = new_page(b); goto(pg, f"site.html?site={slug}"); move(pg, 1500, 900, 0.01)
        r = Recorder(pg, "verdict_" + slug); r.start()
        move_to(pg, pg.locator("#verdict"), 1.1); hold(pg, 2.2)
        r.stop(); pg.context.close()

@take
def model(b):  # s11: the AI and how good it is
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#waste", 140, 0.01); move(pg, 1400, 700, 0.01)
    r = Recorder(pg, "model"); r.start()
    hold(pg, 0.5)
    move_to(pg, pg.locator("#model-title summary"), 0.9, 0.2); click(pg, 0.4)
    scroll_to(pg, "#model-title", 110, 1.2)
    move(pg, 1180, 420, 0.9); hold(pg, 3.6)
    r.stop()

@take
def tests(b):  # s12: every part's own checks pass
    pg = new_page(b); goto(pg, "shared/all-tests.html"); pg.wait_for_timeout(2500); move(pg, 1500, 700, 0.01)
    r = Recorder(pg, "tests"); r.start()
    hold(pg, 0.6); move(pg, 1180, 300, 1.0)
    scroll_by(pg, 260, 2.0); hold(pg, 1.6)
    r.stop()

@take
def notrun(b):  # s13: a check that failed its own test is switched off
    pg = new_page(b); goto(pg, "site.html?site=ghazipur"); scroll_to(pg, "#checks", 190, 0.01); move(pg, 1500, 300, 0.01)
    r = Recorder(pg, "notrun"); r.start()
    t4 = pg.locator("#checks details").nth(3).locator("summary")
    move_to(pg, t4, 0.9, 0.2); click(pg, 0.5); hold(pg, 3.2)
    r.stop()

@take
def listpage(b):  # s13 / s20: the list, by verdict
    pg = new_page(b); goto(pg, "list.html"); move(pg, 1300, 900, 0.01)
    r = Recorder(pg, "listpage"); r.start()
    q = pg.locator("#quick button")
    hold(pg, 0.6)
    move_to(pg, q.nth(1), 1.0); click(pg, 0.9)
    move(pg, 1100, 760, 0.9); scroll_by(pg, 380, 1.8); hold(pg, 0.8)
    scroll_by(pg, -380, 1.0)
    move_to(pg, q.nth(2), 1.0); click(pg, 1.6)
    r.stop()

if __name__ == "__main__":
    names = sys.argv[1:] or list(TAKES)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in names:
            TAKES[n](b)
        b.close()
