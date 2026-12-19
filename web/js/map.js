// F05b: India map with one pin per site. Colour AND look show the verdict (halo, white centre, pale dot), so it also works in grey.
// Plain SVG over one saved satellite picture, and no map server, so it works with no internet.
window.NK = window.NK || {};

NK.PINS = {
  inconsistent: { shape: (x, y, r) => NK.svg("g", {}, NK.svg("circle", { class: "halo", cx: x, cy: y, r: r * 1.9 }), NK.svg("circle", { class: "dot", cx: x, cy: y, r: r * 1.05 })) },
  cannot_tell: { shape: (x, y, r) => NK.svg("circle", { class: "dot", cx: x, cy: y, r: r * 0.72 }) },
  consistent: { shape: (x, y, r) => NK.svg("g", {}, NK.svg("circle", { class: "dot", cx: x, cy: y, r: r * 1.15 }), NK.svg("circle", { class: "core", cx: x, cy: y, r: r * 0.42 })) },
};

NK.indiaMap = function (box, sites, { picture = "vendor/india-sat.jpg" } = {}) {
  const I = NK.INDIA, view = { x: 0, y: 0, w: I.width, h: I.height }, shown = new Set(Object.keys(NK.PINS));
  const svg = NK.svg("svg", { viewBox: `0 0 ${I.width} ${I.height}`, role: "group", "aria-label": `Map of India with ${sites.length} dumpsites` });
  const pins = NK.svg("g", { class: "pins" }), tip = NK.el("p", { class: "map-tip", "aria-hidden": "true" });
  svg.append(NK.svg("image", { href: picture, x: 0, y: 0, width: I.width, height: I.height, preserveAspectRatio: "none" }),
    NK.svg("path", { class: "states", d: I.states }), NK.svg("path", { class: "land", d: I.outline }), pins);

  const frame = NK.el("div", { class: "map-frame" });
  const place = (x, y) => { // the label sits just above the pin, kept inside the frame
    const b = frame.getBoundingClientRect(), k = b.width / view.w;
    const left = Math.min(Math.max((x - view.x) * k, 90), b.width - 90), top = (y - view.y) * k;
    tip.style.left = left + "px"; tip.style.top = top + "px"; tip.classList.toggle("below", top < 70);
  };

  // Pins that would overlap are pushed apart a little, so every pin can be reached. They stay near their place
  const spread = (list, r) => {
    const at = list.map((s) => I.place(s.lon, s.lat)), gap = r * 2.15;
    for (let round = 0; round < 40; round++) {
      let moved = false;
      for (let i = 0; i < at.length; i++) for (let j = i + 1; j < at.length; j++) {
        let dx = at[j][0] - at[i][0], dy = at[j][1] - at[i][1], d = Math.hypot(dx, dy);
        if (d >= gap) continue;
        if (d < 1e-6) { dx = Math.cos(i + j); dy = Math.sin(i + j); d = 1; }
        const push = (gap - d) / 2 / d;
        at[i][0] -= dx * push; at[i][1] -= dy * push; at[j][0] += dx * push; at[j][1] += dy * push; moved = true;
      }
      if (!moved) break;
    }
    return at;
  };

  const order = ["cannot_tell", "consistent", "inconsistent"]; // the most important pins are drawn last, on top
  const drawPins = () => {
    const r = 3 * Math.pow(view.w / I.width, 0.8); // pins grow a little when zoomed in, not a lot
    const list = sites.filter((s) => shown.has(s.verdict)).sort((a, b) => order.indexOf(a.verdict) - order.indexOf(b.verdict));
    const at = spread(list, r);
    pins.replaceChildren(...list.map((s, i) => {
      const [x, y] = at[i], v = NK.VERDICTS[s.verdict], near = s.precision === "site" ? "" : "Approximate location";
      const name = `${s.label}, ${s.state}. ${v.label}${near ? ". " + near : ""}`;
      const pin = NK.svg("a", { href: NK.siteUrl(s.slug), class: "pin " + v.css, "aria-label": name }, NK.svg("title", {}, name), NK.PINS[s.verdict].shape(x, y, r));
      const show = () => {
        tip.replaceChildren(NK.el("strong", {}, s.label), NK.el("span", { class: "verdict " + v.css }, `${v.symbol} ${v.label}`), near ? NK.el("small", {}, near) : "");
        tip.hidden = false; place(x, y);
      };
      pin.addEventListener("pointerenter", show); pin.addEventListener("focus", show);
      pin.addEventListener("pointerleave", () => { tip.hidden = true; }); pin.addEventListener("blur", () => { tip.hidden = true; });
      return pin;
    }));
  };

  const setView = () => { svg.setAttribute("viewBox", `${view.x} ${view.y} ${view.w} ${view.h}`); tip.hidden = true; drawPins(); };
  const zoom = (k, cx = view.x + view.w / 2, cy = view.y + view.h / 2) => {
    const w = Math.min(I.width, Math.max(I.width / 12, view.w * k)), h = (w * I.height) / I.width;
    view.x = Math.min(I.width - w, Math.max(0, cx - ((cx - view.x) * w) / view.w));
    view.y = Math.min(I.height - h, Math.max(0, cy - ((cy - view.y) * h) / view.h));
    view.w = w; view.h = h; setView();
  };
  const toMap = (e) => { const b = svg.getBoundingClientRect(); return [view.x + ((e.clientX - b.left) / b.width) * view.w, view.y + ((e.clientY - b.top) / b.height) * view.h]; };
  svg.addEventListener("wheel", (e) => { e.preventDefault(); zoom(e.deltaY < 0 ? 0.8 : 1.25, ...toMap(e)); }, { passive: false });
  let drag = null;
  svg.addEventListener("pointerdown", (e) => { if (!e.target.closest(".pin")) { e.preventDefault(); drag = [e.clientX, e.clientY]; svg.setPointerCapture(e.pointerId); frame.classList.add("dragging"); } });
  svg.addEventListener("pointermove", (e) => {
    if (!drag) return;
    const b = svg.getBoundingClientRect(), k = view.w / b.width;
    view.x = Math.min(I.width - view.w, Math.max(0, view.x - (e.clientX - drag[0]) * k));
    view.y = Math.min(I.height - view.h, Math.max(0, view.y - (e.clientY - drag[1]) * k));
    drag = [e.clientX, e.clientY]; setView();
  });
  const stop = () => { drag = null; frame.classList.remove("dragging"); };
  svg.addEventListener("pointerup", stop); svg.addEventListener("pointercancel", stop);

  const button = (text, name, run) => NK.el("button", { type: "button", "aria-label": name, title: name, onclick: run }, text);
  // The legend is also a switch: press a verdict to hide or show its pins
  const legend = NK.el("div", { class: "map-legend", role: "group", "aria-label": "Show or hide pins" }, ["inconsistent", "cannot_tell", "consistent"].map((k) => {
    const count = sites.filter((s) => s.verdict === k).length;
    const b = NK.el("button", { type: "button", "aria-pressed": "true", class: NK.VERDICTS[k].css },
      NK.svg("svg", { viewBox: "-4 -4 8 8", class: "pin " + NK.VERDICTS[k].css, "aria-hidden": "true" }, NK.PINS[k].shape(0, 0, 2.6)),
      NK.el("span", {}, NK.VERDICTS[k].label), NK.el("b", {}, String(count)));
    b.addEventListener("click", () => {
      shown.has(k) ? shown.delete(k) : shown.add(k);
      b.setAttribute("aria-pressed", String(shown.has(k))); drawPins();
    });
    return b;
  }));
  tip.hidden = true;
  frame.append(svg, tip, NK.el("div", { class: "map-zoom" },
    button("+", "Zoom in", () => zoom(0.6)), button("−", "Zoom out", () => zoom(1 / 0.6)), button("⤢", "Show all of India", () => zoom(99))));
  // The picture credit sits on the map as a small button, and opens only when asked
  frame.append(NK.el("details", { class: "map-credits" }, NK.el("summary", {}, "Credits"),
    NK.el("p", {}, "Satellite picture: ", NK.el("a", { href: "https://cloudless.eox.at" }, "EOxCloudless 2024"),
      " by EOX, contains modified Copernicus Sentinel data 2024, CC BY-NC-SA 4.0. Borders: ",
      NK.el("a", { href: "https://github.com/datameet/maps" }, "DataMeet"), ", CC BY 4.0.")));
  box.replaceChildren(frame, legend, NK.el("p", { class: "map-note" },
    "Press a pin to open that site. Press a verdict above to hide or show its pins. Most pins show the city, not the exact dump."));
  drawPins();
};
