// F05b: India map with one pin per site. Colour AND shape show the verdict, so it also works in grey.
// Plain SVG and no map server, so it works with no internet.
window.NK = window.NK || {};

NK.PINS = {
  inconsistent: { shape: (x, y, r) => NK.svg("rect", { x: x - r * 0.9, y: y - r * 0.9, width: r * 1.8, height: r * 1.8, transform: `rotate(45 ${x} ${y})` }) },
  cannot_tell: { shape: (x, y, r) => NK.svg("circle", { cx: x, cy: y, r: r * 0.85 }) },
  consistent: { shape: (x, y, r) => NK.svg("circle", { cx: x, cy: y, r }) },
};

NK.indiaMap = function (box, sites) {
  const I = NK.INDIA, view = { x: 0, y: 0, w: I.width, h: I.height };
  const svg = NK.svg("svg", { viewBox: `0 0 ${I.width} ${I.height}`, role: "group", "aria-label": `Map of India with ${sites.length} dumpsites` });
  const pins = NK.svg("g", { class: "pins" }), label = NK.el("p", { class: "map-label", "aria-hidden": "true" });
  svg.append(NK.svg("path", { class: "land", d: I.outline }), NK.svg("path", { class: "states", d: I.states }), pins);

  const order = ["cannot_tell", "consistent", "inconsistent"]; // the most important pins are drawn last, on top
  const drawPins = () => {
    const r = 3 * Math.pow(view.w / I.width, 0.8); // pins grow a little when zoomed in, not a lot
    pins.replaceChildren(...[...sites].sort((a, b) => order.indexOf(a.verdict) - order.indexOf(b.verdict)).map((s) => {
      const [x, y] = I.place(s.lon, s.lat), v = NK.VERDICTS[s.verdict];
      const name = `${s.label}, ${s.state}. ${v.label}${s.precision === "site" ? "" : ". Approximate location"}`;
      const pin = NK.svg("a", { href: NK.siteUrl(s.slug), class: "pin " + v.css, "aria-label": name }, NK.svg("title", {}, name), NK.PINS[s.verdict].shape(x, y, r));
      const show = () => { label.textContent = `${s.label}: ${v.symbol} ${v.label}`; label.hidden = false; };
      pin.addEventListener("pointerenter", show); pin.addEventListener("focus", show);
      pin.addEventListener("pointerleave", () => { label.hidden = true; }); pin.addEventListener("blur", () => { label.hidden = true; });
      return pin;
    }));
  };

  const setView = () => { svg.setAttribute("viewBox", `${view.x} ${view.y} ${view.w} ${view.h}`); drawPins(); };
  const zoom = (k, cx = view.x + view.w / 2, cy = view.y + view.h / 2) => {
    const w = Math.min(I.width, Math.max(I.width / 12, view.w * k)), h = (w * I.height) / I.width;
    view.x = Math.min(I.width - w, Math.max(0, cx - ((cx - view.x) * w) / view.w));
    view.y = Math.min(I.height - h, Math.max(0, cy - ((cy - view.y) * h) / view.h));
    view.w = w; view.h = h; setView();
  };
  const toMap = (e) => { const b = svg.getBoundingClientRect(); return [view.x + ((e.clientX - b.left) / b.width) * view.w, view.y + ((e.clientY - b.top) / b.height) * view.h]; };
  svg.addEventListener("wheel", (e) => { e.preventDefault(); zoom(e.deltaY < 0 ? 0.8 : 1.25, ...toMap(e)); }, { passive: false });
  let drag = null;
  svg.addEventListener("pointerdown", (e) => { if (!e.target.closest(".pin")) { e.preventDefault(); drag = [e.clientX, e.clientY]; svg.setPointerCapture(e.pointerId); } });
  svg.addEventListener("pointermove", (e) => {
    if (!drag) return;
    const b = svg.getBoundingClientRect(), k = view.w / b.width;
    view.x = Math.min(I.width - view.w, Math.max(0, view.x - (e.clientX - drag[0]) * k));
    view.y = Math.min(I.height - view.h, Math.max(0, view.y - (e.clientY - drag[1]) * k));
    drag = [e.clientX, e.clientY]; setView();
  });
  svg.addEventListener("pointerup", () => { drag = null; });

  const button = (text, name, run) => NK.el("button", { type: "button", "aria-label": name, onclick: run }, text);
  const legend = NK.el("ul", { class: "map-legend" }, ["inconsistent", "cannot_tell", "consistent"].map((k) => NK.el("li", {},
    NK.svg("svg", { viewBox: "-4 -4 8 8", class: "pin " + NK.VERDICTS[k].css, "aria-hidden": "true" }, NK.PINS[k].shape(0, 0, 2.6)), NK.VERDICTS[k].label)));
  label.hidden = true;
  box.replaceChildren(NK.el("div", { class: "map-frame" }, svg, label, NK.el("div", { class: "map-zoom" },
    button("+", "Zoom in", () => zoom(0.6)), button("−", "Zoom out", () => zoom(1 / 0.6)), button("All", "Show all of India", () => zoom(99)))),
    legend, NK.el("p", { class: "map-note" }, "Choose a pin to open that site. Most pins show the city, not the exact site. Map outline: ",
      NK.el("a", { href: "https://github.com/datameet/maps" }, "DataMeet"), " (CC BY 4.0)."));
  drawPins();
};
