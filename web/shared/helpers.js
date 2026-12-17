// Small helpers everyone may use. P4 owns this file. Do not edit it.
window.NK = window.NK || {};

// Make an element. Text is always safe: NK.el("p", {class: "note"}, "Hello ", NK.el("b", {}, "you"))
// A property that starts with "on" is an event: {onclick: () => ...}
NK.el = function (tag, props, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined));
  return node;
};

// The same for drawings: NK.svg("circle", {cx: 5, cy: 5, r: 3})
NK.svg = function (tag, props, ...children) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(props || {})) node.setAttribute(name, value);
  node.append(...children.flat());
  return node;
};

// 880000 -> "8.80 lakh t", 60000 -> "60,000 t", null -> "Not recorded"
NK.tonnes = function (t) {
  if (t === null || t === undefined) return "Not recorded";
  if (t >= 100000) return (t / 100000).toFixed(2) + " lakh t";
  return Math.round(t).toLocaleString("en-IN") + " t";
};

// NK.percent(450000, 500000) -> 90. Gives null if a number is missing or the whole is 0.
NK.percent = function (part, whole) {
  if (part === null || part === undefined || !whole) return null;
  return Math.round((part / whole) * 100);
};

// The order here is the order to show verdicts in.
NK.VERDICTS = {
  consistent: { label: "Consistent", symbol: "✓", css: "consistent" },
  inconsistent: { label: "Inconsistent", symbol: "✕", css: "inconsistent" },
  cannot_tell: { label: "Cannot tell", symbol: "?", css: "cannot-tell" },
  not_run: { label: "Not run", symbol: "–", css: "cannot-tell" },
};

// Verdict as symbol + word + colour, for example "✓ Consistent"
NK.verdict = function (key) {
  const v = NK.VERDICTS[key];
  return NK.el("span", { class: "verdict " + v.css }, v.symbol + " " + v.label);
};

// Address of one site's page
NK.siteUrl = (slug) => "site.html?site=" + encodeURIComponent(slug);
