"""Real screen recordings of the running Nabhkanta site.

Chrome's own screencast (CDP Page.startScreencast) streams every repainted frame of a real
1920x1080 browser while Playwright moves a real mouse, types and drags. A small cursor and
click ring are drawn inside the page, because a headless browser has no system cursor.
Frames are timed by their own timestamps and turned into a constant 30 fps MP4 with FFmpeg.
"""
import base64, os, subprocess, sys, time, math, shutil
from playwright.sync_api import sync_playwright

B = "http://localhost:8765/"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "rec")
os.makedirs(OUT, exist_ok=True)
DPR = float(os.environ.get("DPR", "1"))
SLOW = float(os.environ.get("SLOW", "2"))  # actions and CSS animations run this many times slower; the video is sped back up

CURSOR = r"""
(() => {
  if (window.__nkCursor) return; window.__nkCursor = 1;
  const add = () => {
    const c = document.createElement('div');
    c.id = '__cur';
    c.innerHTML = '<svg width="30" height="40" viewBox="0 0 30 40"><path d="M2 2 L2 31 L9.5 24 L14.5 36 L19 34 L14 22.5 L24 22.5 Z" fill="#111" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, {position:'fixed', left:'0', top:'0', zIndex:2147483647, pointerEvents:'none',
      transform:'translate(-100px,-100px)', filter:'drop-shadow(0 3px 4px rgba(0,0,0,.35))'});
    document.documentElement.appendChild(c);
    const pos = JSON.parse(sessionStorage.getItem('__cur') || '[-100,-100]');
    c.style.transform = `translate(${pos[0]-2}px,${pos[1]-2}px)`;
    addEventListener('mousemove', e => { c.style.transform = `translate(${e.clientX-2}px,${e.clientY-2}px)`;
      sessionStorage.setItem('__cur', JSON.stringify([e.clientX, e.clientY])); }, true);
    addEventListener('mousedown', e => {
      const r = document.createElement('div');
      Object.assign(r.style, {position:'fixed', left:(e.clientX-22)+'px', top:(e.clientY-22)+'px', width:'44px', height:'44px',
        borderRadius:'50%', border:'3px solid #f2c200', background:'rgba(242,194,0,.18)', zIndex:2147483646,
        pointerEvents:'none', transform:'scale(.3)', opacity:'1', transition:'transform .45s cubic-bezier(.2,.8,.2,1), opacity .45s ease-out'});
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => requestAnimationFrame(() => { r.style.transform = 'scale(1.5)'; r.style.opacity = '0'; }));
      setTimeout(() => r.remove(), 600);
    }, true);
  };
  if (document.documentElement) add(); else addEventListener('DOMContentLoaded', add);
})();
"""


class Recorder:
    def __init__(self, page, name):
        self.page, self.name = page, name
        self.dir = os.path.join(OUT, name + "_frames")
        shutil.rmtree(self.dir, ignore_errors=True); os.makedirs(self.dir)
        self.frames = []
        self.stopped = False
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Page.screencastFrame", self._frame)

    def _frame(self, f):
        if self.stopped: return
        n = len(self.frames)
        p = os.path.join(self.dir, f"{n:05d}.jpg")
        with open(p, "wb") as fh: fh.write(base64.b64decode(f["data"]))
        self.frames.append((f["metadata"]["timestamp"], p))
        self.cdp.send("Page.screencastFrameAck", {"sessionId": f["sessionId"]})

    def start(self):
        w, h = int(1920 * DPR), int(1080 * DPR)
        self.cdp.send("Animation.enable"); self.cdp.send("Animation.setPlaybackRate", {"playbackRate": 1 / SLOW})
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 95, "maxWidth": w, "maxHeight": h, "everyNthFrame": 1})
        self.t0 = time.time()

    def stop(self, tail=0.6):
        hold(self.page, tail)
        self.stopped = True
        self.cdp.send("Page.stopScreencast")
        end = time.time()
        if not self.frames: raise SystemExit("no frames")
        # concat list with real durations; last frame held to the end of the take
        lst = os.path.join(self.dir, "list.txt")
        with open(lst, "w") as fh:
            for i, (t, p) in enumerate(self.frames):
                nxt = self.frames[i + 1][0] if i + 1 < len(self.frames) else self.frames[-1][0] + max(0.04, end - self.t0 - (self.frames[-1][0] - self.frames[0][0]))
                fh.write(f"file '{os.path.abspath(p)}'\nduration {max(0.001, (nxt - t) / SLOW):.4f}\n")
            fh.write(f"file '{os.path.abspath(self.frames[-1][1])}'\n")
        out = os.path.join(OUT, self.name + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-vf", f"fps=30,scale={int(1920*DPR)}:{int(1080*DPR)}:flags=lanczos,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "12", out], check=True)
        span = self.frames[-1][0] - self.frames[0][0]
        print(f"{self.name}: {len(self.frames)} frames, {span/SLOW:.1f}s of video = {len(self.frames)*SLOW/max(span,0.01):.1f} fps -> {out}", flush=True)
        shutil.rmtree(self.dir, ignore_errors=True)


def hold(page, s):
    s *= SLOW
    # keep the page repainting so the screencast keeps sending frames while nothing moves
    end = time.time() + s
    while time.time() < end:
        try: page.evaluate("document.documentElement.style.setProperty('--tick', Math.random())")
        except Exception: pass  # a page is loading
        page.wait_for_timeout(33)


def ease(t): return 0.5 - 0.5 * math.cos(math.pi * t)


def move(page, x, y, dur=0.8, state={}):
    dur *= SLOW
    x0, y0 = state.get("p", (960, 900))
    steps = max(2, int(dur * 30))
    for i in range(1, steps + 1):
        e = ease(i / steps)
        page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e)
        page.wait_for_timeout(1000 * dur / steps)
    state["p"] = (x, y)


def move_to(page, locator, dur=0.8, dx=0.5, dy=0.5):
    bb = locator.bounding_box()
    move(page, bb["x"] + bb["width"] * dx, bb["y"] + bb["height"] * dy, dur)


def click(page, hold_s=0.25):
    page.mouse.down(); page.wait_for_timeout(90 * SLOW); page.mouse.up(); hold(page, hold_s)


def scroll_by(page, dy, dur=1.2):
    """Smooth scroll with eased steps (like a trackpad)."""
    dur *= SLOW
    start = page.evaluate("scrollY"); steps = max(2, int(dur * 30))
    for i in range(1, steps + 1):
        page.evaluate(f"scrollTo(0, {start + dy * ease(i / steps)})")
        page.wait_for_timeout(1000 * dur / steps)


def scroll_to(page, selector, y=60, dur=1.2):
    top = page.evaluate("([s,y]) => document.querySelector(s).getBoundingClientRect().top - y", [selector, y])
    scroll_by(page, top, dur)


def drag(page, x0, y0, x1, y1, dur=1.2):
    move(page, x0, y0, 0.6)
    page.mouse.down(); hold(page, 0.12)
    move(page, x1, y1, dur)
    page.mouse.up(); hold(page, 0.1)


def new_page(browser):
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=DPR, accept_downloads=True)
    ctx.add_init_script(CURSOR)
    return ctx.new_page()


def goto(page, url):
    page.goto(B + url); page.wait_for_load_state("networkidle"); page.wait_for_timeout(500)
