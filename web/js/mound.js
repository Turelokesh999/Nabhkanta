// The mound, then and now: the shape of the dump along one laser line, in 2011-15 and on the day of the pass.
// P4 owns this file. NK.mound(box, passes, claimedM, onPick): passes = the site's height_passes,
// claimedM = the dashboard's height (or null), onPick(pass) is told when the visitor picks another pass.
// Heights are measured from the ground around the site: the median 2011-15 height of the points outside the outline.
window.NK = window.NK || {};

NK.FLOOR_M = 3; // one floor of a building is about 3 m

NK.moundShape = function (pass) {
  const pts = pass.profile.filter((p) => Number.isFinite(p.old_m) && Number.isFinite(p.new_m));
  const outside = pts.filter((p) => !p.on_site).map((p) => p.old_m).sort((a, b) => a - b);
  if (!outside.length || !pts.some((p) => p.on_site)) return null;
  const mid = outside.length >> 1;
  const ground = outside.length % 2 ? outside[mid] : (outside[mid - 1] + outside[mid]) / 2;
  const on = pts.filter((p) => p.on_site).map((p) => p.distance_m);
  const from = Math.min(...on), to = Math.max(...on), pad = Math.max(120, (to - from) * 0.35);
  const near = pts.filter((p) => p.distance_m >= from - pad && p.distance_m <= to + pad)
    .map((p) => ({ x: p.distance_m, old: p.old_m - ground, now: p.new_m - ground, on: p.on_site }));
  const top = (key) => Math.max(...near.filter((p) => p.on).map((p) => p[key]));
  return { ground, from, to, x0: from - pad, x1: to + pad, points: near, peakOld: top("old"), peakNow: top("now") };
};

NK.mound = function (box, passes, claimedM, onPick) {
  const usable = passes.filter((p) => NK.moundShape(p));
  if (!usable.length) return;
  const used = [...usable].reverse().find((p) => !p.weak) || null; // the pass the Height check used
  let pass = used || usable.at(-1), t = 1, played = false, playing = 0;
  const day = (d) => new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  const m = (x) => (Math.abs(x) < 9.95 ? x.toFixed(1) : Math.round(x).toString()) + " m";
  const floors = (x) => Math.max(1, Math.round(Math.abs(x) / NK.FLOOR_M));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const picker = NK.el("div", { class: "mound-passes", role: "group", "aria-label": "Laser passes" });
  const head = NK.el("div", { class: "mound-head" });
  const drawing = NK.el("div", { class: "mound-drawing" });
  const slider = NK.el("input", { type: "range", min: "0", max: "100", value: "100", class: "mound-slider" });
  const ends = [NK.el("span", {}), NK.el("span", {})];
  const scrub = NK.el("label", { class: "mound-scrub" }, NK.el("span", { class: "sr" }, "Move between the two heights"), ends[0], slider, ends[1]);
  const words = NK.el("p", { class: "mound-words" });
  const key = NK.el("ul", { class: "mound-key" },
    NK.el("li", { class: "k-old" }, "The mound in 2011-15"), NK.el("li", { class: "k-added" }, "Higher now"),
    NK.el("li", { class: "k-removed" }, "Lower now"), NK.el("li", { class: "k-line" }, "Laser height on the day"));
  box.replaceChildren(picker, head, drawing, scrub, key, words);

  function headline() {
    const c = pass.change_m, noise = pass.noise_m;
    const clear = Math.abs(c) >= 2 * noise;
    const kind = pass.weak ? "weak" : !clear ? "same" : c > 0 ? "higher" : "lower";
    const big = kind === "weak" ? "Too few points" : kind === "same" ? "No clear change" : (c > 0 ? "+" : "\u2212") + Math.abs(c).toFixed(1) + " m";
    const small = { weak: `Only ${pass.points_on_site} point${pass.points_on_site > 1 ? "s" : ""} on the site, so this pass decides nothing. Change seen: ${c > 0 ? "+" : "\u2212"}${Math.abs(c).toFixed(1)} m.`,
      same: `Difference ${Math.abs(c).toFixed(1)} m, smaller than the error of \u00b1${noise.toFixed(1)} m.`,
      higher: `higher than in 2011-15, about ${floors(c)} floor${floors(c) > 1 ? "s" : ""} of a building`,
      lower: `lower than in 2011-15, about ${floors(c)} floor${floors(c) > 1 ? "s" : ""} of a building` }[kind];
    const s = NK.moundShape(pass);
    head.replaceChildren(
      NK.el("div", { class: "mound-big " + kind }, NK.el("b", {}, big), NK.el("span", {}, small)),
      NK.el("dl", { class: "mound-peaks" },
        NK.el("div", { class: "then" }, NK.el("dt", {}, "2011-15"), NK.el("dd", {}, m(s.peakOld))),
        NK.el("div", { class: "now" }, NK.el("dt", {}, day(pass.date)), NK.el("dd", {}, m(s.peakNow))),
        NK.el("p", {}, "Highest point where the laser crossed, above the ground around the site")));
    ends[0].textContent = "2011-15";
    ends[1].textContent = day(pass.date);
    words.replaceChildren(`On ${day(pass.date)} NASA's ICESat-2 laser satellite crossed this site. At ${pass.points_on_site} point${pass.points_on_site > 1 ? "s" : ""} inside the outline the surface was `,
      NK.el("strong", {}, `${Math.abs(pass.change_m).toFixed(1)} m ${pass.change_m >= 0 ? "higher" : "lower"}`),
      ` than on the 2011-15 height map, give or take ${pass.noise_m.toFixed(1)} m. This is one line across the site, not the whole site. Heights are stretched up so the shape is easy to see; a floor is taken as about ${NK.FLOOR_M} m.`);
  }

  function draw() {
    const s = NK.moundShape(pass);
    const W = Math.max(320, Math.round(drawing.clientWidth || 640)), small = W < 520;
    const tickX = small ? 34 : 48, bw = small ? 22 : 28, bx = tickX + 10, L = bx + bw + 12, H = small ? 260 : 330, R = 14, T = 18, B = 30;
    const most = Math.max(s.peakOld, s.peakNow, claimedM || 0, 30);
    const least = Math.min(0, ...s.points.map((p) => Math.min(p.old, p.now)));
    const y0 = least - 3, y1 = most * 1.12 + 2;
    const X = (x) => L + ((x - s.x0) / (s.x1 - s.x0)) * (W - L - R);
    const Y = (h) => T + (1 - (h - y0) / (y1 - y0)) * (H - T - B);
    const line = (key) => s.points.map((p, i) => (i ? "L" : "M") + X(p.x).toFixed(1) + " " + Y(typeof key === "function" ? key(p) : p[key]).toFixed(1)).join(" ");
    const first = X(s.points[0].x).toFixed(1), last = X(s.points.at(-1).x).toFixed(1); // close shapes under the first and last laser point
    const down = (d) => `${d} L${last} ${Y(y0)} L${first} ${Y(y0)} Z`;
    const up = (d) => `${d} L${last} ${T} L${first} ${T} Z`;
    const mix = (p) => p.old + (p.now - p.old) * t;
    const step = most > 70 ? 20 : 10, sv = NK.svg;
    const grid = [];
    for (let h = 0; h <= y1; h += step) grid.push(sv("line", { x1: L, x2: W - R, y1: Y(h), y2: Y(h), class: h ? "grid" : "ground" }),
      sv("text", { x: tickX, y: Y(h) + 4, class: "tick" }, h + " m"));
    if (!small) grid.push(sv("text", { x: W - R - 4, y: Y(0) - 6, class: "ground-label" }, "ground around the site"));
    // A building of 10 floors, drawn to the same height scale, so a height in metres means something
    const bh = 10 * NK.FLOOR_M;
    const windows = [];
    for (let f = 0; f < 10; f++) for (let c = 0; c < 2; c++) windows.push(sv("rect", { x: bx + 5 + c * (bw / 2 - 2), y: Y((f + 0.35) * NK.FLOOR_M) - 3, width: bw / 2 - 8, height: 3, class: "window" }));
    const id = "mound" + Math.random().toString(36).slice(2, 8);
    const svg = sv("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: "mound-svg", role: "img",
      "aria-label": `Shape of the mound along the laser line: highest point ${m(s.peakOld)} in 2011-15 and ${m(s.peakNow)} on ${day(pass.date)}` },
      sv("defs", {},
        sv("clipPath", { id: id + "site" }, sv("rect", { x: X(s.from) - 4, y: 0, width: X(s.to) - X(s.from) + 8, height: H })),
        sv("clipPath", { id: id + "above" }, sv("path", { d: up(line("old")) })),
        sv("clipPath", { id: id + "below" }, sv("path", { d: down(line("old")) }))),
      sv("rect", { x: X(s.from) - 4, y: T, width: X(s.to) - X(s.from) + 8, height: H - T - B, class: "site-band" }),
      ...grid,
      sv("path", { d: down(line("old")), class: "old-fill" }),
      sv("g", { "clip-path": `url(#${id}site)`, class: "change", style: `opacity:${t}` },
        sv("path", { d: down(line(mix)), "clip-path": `url(#${id}above)`, class: "added" }),
        sv("path", { d: up(line(mix)), "clip-path": `url(#${id}below)`, class: "removed" })),
      sv("path", { d: line("old"), class: "old-line" }),
      sv("path", { d: line(mix), class: "now-line" }),
      claimedM ? sv("g", { class: "claimed" }, sv("line", { x1: L, x2: W - R, y1: Y(claimedM), y2: Y(claimedM) }),
        sv("text", { x: W - R - 4, y: Y(claimedM) - 7 }, `Dashboard says ${claimedM} m`)) : null,
      sv("g", { class: "building" }, sv("rect", { x: bx, y: Y(bh), width: bw, height: Y(0) - Y(bh), class: "block" }), ...windows,
        sv("text", { x: bx + bw / 2, y: Y(bh) - 6 }, "10 floors")),
      sv("text", { x: (X(s.from) + X(s.to)) / 2, y: H - 10, class: "band-label" }, "inside the site outline"));
    drawing.replaceChildren(svg);
  }

  function choose(p) {
    pass = p; t = 1; slider.value = "100"; played = true; playing++; // a choice stops the opening motion
    picker.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-pressed", String(usable[i] === p)));
    headline(); draw();
    if (onPick) onPick(p);
  }

  picker.append(...usable.map((p) => NK.el("button", { type: "button", class: p.weak ? "weak" : "", onclick: () => choose(p) },
    NK.el("b", {}, day(p.date)), NK.el("small", {}, p === used ? "used for the verdict" : p.weak ? `only ${p.points_on_site} point${p.points_on_site > 1 ? "s" : ""}` : `${p.points_on_site} points`))));
  if (usable.length < 2) picker.hidden = true;
  slider.addEventListener("input", () => { played = true; playing++; t = slider.value / 100; draw(); });
  new ResizeObserver(() => draw()).observe(drawing);
  // One moment of motion: the first time the drawing is seen, the mound grows from 2011-15 to the pass
  if (!reduce && "IntersectionObserver" in window) {
    t = 0; slider.value = "0";
    const watch = new IntersectionObserver((seen) => {
      if (played || !seen[0].isIntersecting) return;
      played = true; watch.disconnect();
      const me = ++playing, start = performance.now(), run = (now) => {
        if (me !== playing) return;
        const k = Math.min(1, (now - start) / 1600); t = 1 - Math.pow(1 - k, 3); slider.value = String(Math.round(t * 100)); draw();
        if (k < 1) requestAnimationFrame(run);
      };
      setTimeout(() => requestAnimationFrame(run), 250);
    }, { threshold: 0.6 });
    watch.observe(drawing);
  }
  picker.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-pressed", String(usable[i] === pass)));
  headline(); draw();
};
