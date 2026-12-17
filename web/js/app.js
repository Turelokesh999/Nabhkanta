// The frame every page uses: it loads data and plugs in the parts of P1, P2 and P3.
window.NK = window.NK || {};

// Load a file from web/data/, for example NK.load("sites.json")
NK.load = async function (path) {
  const answer = await fetch("data/" + path);
  if (!answer.ok) throw new Error(path + ": " + answer.status);
  return answer.json();
};

// Plug in a part: NK.use("totals-bar", box, totals). A missing or broken part is hidden with its heading,
// so the rest of the page still works. Returns true if the part drew something.
NK.use = function (name, box, ...data) {
  const draw = NK[{ "download-csv": "downloadButton" }[name] || name.replace(/-./g, (x) => x[1].toUpperCase())];
  box.classList.add(name);
  box.replaceChildren();
  try { if (draw) draw(box, ...data); } catch (e) { box.replaceChildren(); console.warn("Part " + name + " is hidden:", e); }
  box.hidden = !box.hasChildNodes();
  const group = box.closest("[data-group]"); // a heading with one or more parts
  if (group) group.hidden = [...group.querySelectorAll("[data-part-box]")].every((b) => b.hidden);
  return !box.hidden;
};

// What the visitor sees when the data cannot be loaded
NK.problem = function (text) {
  document.querySelector("main").replaceChildren(NK.el("h1", {}, "This page could not load its data"), NK.el("p", { class: "lead" }, text),
    NK.el("p", {}, NK.el("a", { href: "index.html" }, "Go to the map")));
};

// Run a page. NK.start(async () => { ... })
NK.start = async function (page) {
  try { await page(); } catch (e) {
    console.warn(e);
    NK.problem(location.protocol === "file:" ? "Open the website with the start script. Double-clicking this file does not work." : "Reload the page. If that does not help, the data files may be missing.");
  }
};

// Samples must never look like real results
NK.showSampleNote = function (data) {
  if (data.is_sample) document.querySelector("main").prepend(NK.el("p", { class: "sample" }, "Sample data, not real results"));
};

NK.$ = (id) => document.getElementById(id);
