// F05c: one site. The picture and the verdict first, then the claim, the checks and the evidence sheet.
window.NK = window.NK || {};

// Draw the site outline on every picture in `box`, and again if a part redraws its pictures.
NK.drawOutline = function (box, site) {
  const [west, south, east, north] = site.image_bounds, parts = site.outline.type === "Polygon" ? [site.outline.coordinates] : site.outline.coordinates;
  const d = parts.map((p) => "M" + p[0].map(([lon, lat]) => `${((lon - west) / (east - west)) * 1000},${((north - lat) / (north - south)) * 1000}`).join("L") + "Z").join("");
  const add = () => {
    for (const frame of new Set([...box.querySelectorAll("img")].map((i) => i.parentElement))) {
      if (frame.querySelector(":scope > .outline")) continue;
      if (getComputedStyle(frame).position === "static") frame.style.position = "relative";
      frame.append(NK.svg("svg", { class: "outline", viewBox: "0 0 1000 1000", preserveAspectRatio: "none", "aria-hidden": "true" }, NK.svg("path", { d })));
    }
  };
  add();
  new MutationObserver(add).observe(box, { childList: true, subtree: true });
};

// If a teammate's part is missing, the page still shows the essentials in plain form.
NK.plain = {
  pictures: (box, years) => {
    const last = years[years.length - 1];
    box.replaceChildren(NK.el("div", {}, NK.el("img", { src: "data/" + last.image, alt: "Satellite image, " + last.season })), NK.el("p", {}, `${last.season}, from images taken ${last.dates[0]} to ${last.dates[last.dates.length - 1]}`));
  },
  checks: (box, checks) => box.replaceChildren(NK.el("ul", { class: "plain-checks" }, checks.map((c) => NK.el("li", {}, NK.el("strong", {}, c.code + " " + c.name + ": "), NK.verdict(c.result), " ", c.headline)))),
};

NK.claimTable = function (box, s) {
  const row = (name, value) => NK.el("tr", {}, NK.el("th", { scope: "row" }, name), NK.el("td", {}, value));
  const unit = (v, u) => (v === null ? "Not recorded" : v.toLocaleString("en-IN") + " " + u);
  const day = (d) => (d ? new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }) : "Not recorded");
  const share = (part, whole) => { const p = NK.percent(part, whole); return p === null ? "" : ` (${p}%)`; };
  box.replaceChildren(NK.el("table", { class: "claim" }, NK.el("tbody", {},
    row("Old waste at the start", NK.tonnes(s.legacy_t)),
    row("Cleared so far", NK.tonnes(s.remediated_t) + share(s.remediated_t, s.legacy_t)),
    row("Area of the site", unit(s.area_acres, "acres")),
    row("Land reclaimed", unit(s.reclaimed_acres, "acres") + share(s.reclaimed_acres, s.area_acres)),
    row("Height of the dump", unit(s.height_m, "m")),
    row("Work status", s.status || "Not recorded"),
    row("Last log entry", day(s.last_update)))),
    NK.el("p", { class: "small" }, "Source: ", NK.el("a", { href: "https://sbmurban.org/drap/" }, "DRAP dashboard"), ", saved " + day(s.snapshot_date) + "."));
};

NK.start(async () => {
  const slug = new URLSearchParams(location.search).get("site") || "";
  const list = await NK.load("sites.json");
  if (!list.sites.some((s) => s.slug === slug)) {
    document.title = "Site not found · Nabhkanta";
    document.querySelector("main").replaceChildren(NK.el("h1", {}, "We have no site called “" + slug + "”"),
      NK.el("p", { class: "lead" }, "The address may be mistyped. ", NK.el("a", { href: "list.html" }, "See all sites")));
    return;
  }
  const s = await NK.load(`sites/${slug}.json`);
  document.title = s.label + " · Nabhkanta";
  NK.showSampleNote(s);
  NK.$("name").textContent = s.label;
  NK.$("where").textContent = [s.site_name, s.city + ", " + s.state].filter(Boolean).join(". ") + (s.precision === "site" ? "" : ". Map position is approximate.");
  NK.$("verdict").replaceChildren(NK.verdict(s.verdict));
  NK.$("reason").textContent = s.reason;
  NK.claimTable(NK.$("claim"), s);

  if (s.years.length) {
    if (!NK.use("image-slider", NK.$("pictures"), s.years, "data/")) NK.plain.pictures(NK.$("pictures"), s.years);
    NK.$("pictures").hidden = false;
    if (s.outline) NK.drawOutline(NK.$("pictures"), s);
    NK.$("picture-note").replaceChildren("Each pixel is 10 m on the ground. ", s.outline ? "Yellow line: the mapped outline of the site. " : "",
      "Images: Copernicus Sentinel-2, via Microsoft Planetary Computer.");
  } else {
    NK.$("no-pictures").hidden = false;
    NK.$("pictures-group").classList.add("without");
  }

  if (!NK.use("checks-panel", NK.$("checks"), s.checks)) { NK.plain.checks(NK.$("checks"), s.checks); NK.$("checks").hidden = false; }
  if (s.years.some((y) => y.waste_acres !== null)) NK.use("waste-chart", NK.$("waste"), s.years); else NK.$("waste").closest("[data-group]").hidden = true;
  const pass = s.height_passes.find((p) => !p.weak) || s.height_passes[0] || null;
  if (pass) NK.use("height-chart", NK.$("height"), pass); else NK.$("height").closest("[data-group]").hidden = true;
  NK.use("evidence-sheet", NK.$("sheet"), s);
  NK.$("download").href = `data/sites/${slug}.json`;
  NK.$("download").download = `nabhkanta-${slug}.json`;
});
