"""Measure where things sit on screen in each take's resting state (CSS px in a 1920x1080 view).
Replays the same scroll targets as takes.py without recording, and writes rects.json."""
import json, os
from playwright.sync_api import sync_playwright
B = "http://localhost:8765/"
out = {}

def r(page, sel, n=0):
    loc = page.locator(sel)
    if loc.count() <= n: return None
    b = loc.nth(n).bounding_box()
    return [round(b["x"]), round(b["y"]), round(b["width"]), round(b["height"])] if b else None

def go(page, url):
    page.goto(B + url); page.wait_for_load_state("networkidle"); page.wait_for_timeout(600)

def scroll_to(page, sel, y):
    page.evaluate("([s,y]) => scrollTo(0, document.querySelector(s).getBoundingClientRect().top + scrollY - y)", [sel, y]); page.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    go(pg, "index.html")
    out["home"] = {"search": r(pg, "#search input"), "map": r(pg, "#map .map-frame"), "totals": r(pg, "#totals"), "h1": r(pg, "h1")}
    pg.fill("#search input", "Ghazi"); pg.wait_for_timeout(300); out["home"]["sugg"] = r(pg, "#search button")
    go(pg, "site.html?site=ghazipur")
    out["gz_top"] = {"banner": r(pg, "#banner"), "stage": r(pg, "#pictures .stage"), "claim": r(pg, "#claim"), "name": r(pg, "#name")}
    scroll_to(pg, "#checks", 170); pg.locator("#checks details").nth(0).locator("summary").click(); pg.wait_for_timeout(300)
    pg.evaluate("scrollBy(0,120)"); pg.wait_for_timeout(200)
    out["records"] = {"t1": r(pg, "#checks details", 0), "finding": r(pg, "#checks details:nth-of-type(1) article", 0), "summary": r(pg, "#checks details:nth-of-type(1) summary")}
    go(pg, "site.html?site=ghazipur"); scroll_to(pg, "#waste", 150)
    out["waste"] = {"chart": r(pg, "#waste"), "head": r(pg, "#waste p, #waste strong, #waste b", 0)}
    scroll_to(pg, "#mound", 110)
    out["mound"] = {"mound": r(pg, "#mound"), "big": r(pg, ".mound-big"), "peaks": r(pg, ".mound-peaks"), "svg": r(pg, ".mound-svg"), "words": r(pg, ".mound-words")}
    scroll_to(pg, ".near h2", 90)
    out["near"] = {"near": r(pg, "#near"), "h2": r(pg, ".near h2"), "note": r(pg, "#near + p, .near p", 0)}
    scroll_to(pg, ".gone h2", 90)
    out["gone"] = {"gone": r(pg, "#gone"), "p0": r(pg, "#gone p", 0), "p1": r(pg, "#gone p", 1), "p2": r(pg, "#gone p", 2), "card": r(pg, "#gone .card, #gone .none, #gone p", 2)}
    scroll_to(pg, "#checks", 190)
    out["checks"] = {"rows": [r(pg, "#checks details", i) for i in range(5)]}
    pg.locator("#checks details").nth(3).locator("summary").click(); pg.wait_for_timeout(300)
    out["notrun"] = {"t4": r(pg, "#checks details", 3)}
    pg.locator("#checks details").nth(3).locator("summary").click()
    go(pg, "site.html?site=ghazipur"); scroll_to(pg, "#waste", 140); pg.locator("#model-title summary").click(); pg.wait_for_timeout(300); scroll_to(pg, "#model-title", 110)
    out["model"] = {"card": r(pg, "#model-title"), "model": r(pg, "#model")}
    go(pg, "site.html?site=bandhwari"); scroll_to(pg, ".gone h2", 40); pg.evaluate("scrollBy(0,330)"); pg.wait_for_timeout(200)
    arts = pg.locator("#gone > *")
    out["bw1"] = {"items": [r(pg, "#gone > *", i) for i in range(arts.count())]}
    pg.evaluate("scrollBy(0,720)"); pg.wait_for_timeout(200)
    out["bw2"] = {"items": [r(pg, "#gone > *", i) for i in range(arts.count())]}
    go(pg, "site.html?site=nanded-waghala"); scroll_to(pg, "#checks", 160); pg.locator("#checks details").nth(1).locator("summary").click(); pg.wait_for_timeout(300)
    out["nanded"] = {"t2": r(pg, "#checks details", 1), "finding": r(pg, "#checks details:nth-of-type(2) article", 0)}
    go(pg, "list.html")
    out["list"] = {"quick": [r(pg, "#quick button", i) for i in range(4)], "table": r(pg, "#table")}
    for s in ("kodungaiyur", "ghazipur", "bhalswa"):
        go(pg, f"site.html?site={s}"); out["v_" + s] = {"banner": r(pg, "#banner")}
    go(pg, "shared/all-tests.html"); pg.wait_for_timeout(2000)
    out["tests"] = {"table": r(pg, "table"), "h1": r(pg, "h1")}
    b.close()
json.dump(out, open(os.path.join(os.path.dirname(__file__), "rects.json"), "w"), indent=1)
print(json.dumps(out)[:3000])
