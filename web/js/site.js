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

// A date as "11 Dec 2026"
NK.day = (d) => (d ? new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }) : "Not recorded");

// If a teammate's part is missing, the page still shows the essentials in plain form.
NK.plain = {
  pictures: (box, years) => {
    const first = years[0], last = years[years.length - 1];
    const fig = (y) => NK.el("figure", {}, NK.el("div", { class: "frame" }, NK.el("img", { src: "data/" + y.image, alt: "Satellite picture of the site, " + y.season })),
      NK.el("figcaption", {}, NK.el("strong", {}, y.season), ` ${NK.day(y.dates[0])} to ${NK.day(y.dates[y.dates.length - 1])}`));
    box.replaceChildren(NK.el("div", { class: "plain-pictures" }, fig(first), last === first ? null : fig(last)));
  },
  checks: (box, checks) => box.replaceChildren(NK.el("ul", { class: "plain-checks" }, checks.map((c) => NK.el("li", { class: NK.VERDICTS[c.result].css },
    NK.el("span", { class: "code" }, c.code), NK.el("div", {}, NK.el("strong", {}, c.name), " ", NK.verdict(c.result), NK.el("p", {}, c.headline)))))),
};

// The official claim as big numbers, each with the share where it makes sense
NK.claimTable = function (box, s) {
  const unit = (v, u) => (v === null ? null : v.toLocaleString("en-IN") + " " + u);
  const fact = (name, value, part, whole) => {
    const p = NK.percent(part, whole);
    return NK.el("div", { class: "fact" + (value === null ? " missing" : "") }, NK.el("dt", {}, name), NK.el("dd", {}, value === null ? "Not recorded" : value),
      p === null ? null : NK.el("dd", { class: "share" }, NK.el("span", { class: "track" }, NK.el("i", { style: `width:${Math.min(100, p)}%` })), `${p}% of it`));
  };
  box.replaceChildren(
    NK.el("dl", { class: "facts" },
      fact("Old waste at the start", s.legacy_t === null ? null : NK.tonnes(s.legacy_t)),
      fact("Cleared so far", s.remediated_t === null ? null : NK.tonnes(s.remediated_t), s.remediated_t, s.legacy_t),
      fact("Area of the site", unit(s.area_acres, "acres")),
      fact("Land reclaimed", unit(s.reclaimed_acres, "acres"), s.reclaimed_acres, s.area_acres),
      fact("Height of the dump", unit(s.height_m, "m"))),
    NK.el("p", { class: "status" }, "Work status: ", NK.el("strong", {}, s.status || "Not recorded"), ". Last log entry: ", NK.el("strong", {}, NK.day(s.last_update)), "."),
    NK.el("p", { class: "small" }, "Source: ", NK.el("a", { href: "https://sbmurban.org/drap/" }, "DRAP dashboard"), ", saved " + NK.day(s.snapshot_date) + "."));
};

// F14: estimated people living around the dump, as rings drawn to scale (500 m, 1 km, 2 km)
NK.nearby = function (box, s) {
  const n = s.neighbours;
  if (!n) {
    box.replaceChildren(NK.el("p", { class: "card none" }, s.outline
      ? "Not counted for this site yet."
      : "We can count who lives nearby only where the dump has a mapped outline. For this site we know only the city."));
    return;
  }
  const people = (v) => v.toLocaleString("en-IN");
  const far = n.bands[n.bands.length - 1], scale = 46 / far.within_m;
  const label = (m) => (m >= 1000 ? m / 1000 + " km" : m + " m");
  const rings = NK.svg("svg", { class: "near-rings", viewBox: "0 0 100 100", role: "img",
      "aria-label": n.bands.map((b) => `about ${people(b.people)} people within ${label(b.within_m)}`).join(", ") },
    ...[...n.bands].reverse().map((b, i) => NK.svg("circle", { cx: 50, cy: 50, r: 4 + b.within_m * scale, class: "ring ring-" + i })),
    NK.svg("circle", { cx: 50, cy: 50, r: 4, class: "dump" }));
  box.replaceChildren(
    NK.el("div", { class: "near-body" }, rings,
      NK.el("div", {},
        NK.el("p", { class: "near-lead" }, NK.el("strong", {}, "About " + people(far.people)), ` people live within ${label(far.within_m)} of this dump.`),
        NK.el("dl", { class: "near-bands" }, n.bands.map((b, i) => NK.el("div", { class: "band band-" + (n.bands.length - 1 - i) },
          NK.el("dt", {}, "Within " + label(b.within_m)), NK.el("dd", {}, people(b.people))))))),
    NK.el("p", { class: "small" }, `Estimated from ${n.source}, a model of where people live, not a head count. `,
      "Counted outside the mapped outline, from its edge, and rounded to the nearest 100. ",
      "Living nearby does not mean anyone has been harmed. 2 km is the distance a large study of 9,565 landfills used (",
      NK.el("a", { href: "https://doi.org/10.1136/bmj.323.7309.363" }, "Elliott et al., BMJ 2001"), ")."));
};

// F15: where did the cleared waste go? The soil-and-stones estimate, then each place a public record
// ties to the site's waste, with the same season before and after and the places drawn on top.
NK.disposal = function (box, s) {
  const d = s.disposal;
  if (!d) {
    box.replaceChildren(NK.el("p", { class: "card none" }, "No waste is recorded as cleared here yet, so there is nothing to follow."));
    return;
  }
  const ring = (p, b) => {
    const [west, south, east, north] = b, r = Math.sqrt((p.acres * 4046.86) / Math.PI);
    const rx = (r / (111320 * Math.cos((p.lat * Math.PI) / 180)) / (east - west)) * 1000, ry = (r / 110950 / (north - south)) * 1000;
    return NK.svg("ellipse", { cx: ((p.lon - west) / (east - west)) * 1000, cy: ((north - p.lat) / (north - south)) * 1000, rx, ry });
  };
  const picture = (place, k) => NK.el("figure", {},
    NK.el("div", { class: "frame" }, NK.el("img", { src: "data/" + place[k].image, alt: `Satellite picture of ${place.name}, winter ${place[k].season}` }),
      NK.svg("svg", { class: "places", viewBox: "0 0 1000 1000", preserveAspectRatio: "none", "aria-hidden": "true" }, ...place.points.map((p) => ring(p, place.image_bounds)))),
    NK.el("figcaption", {}, NK.el("strong", {}, (k === "before" ? "Before: winter " : "After: winter ") + place[k].season),
      ` ${NK.day(place[k].dates[0])} to ${NK.day(place[k].dates[place[k].dates.length - 1])}`));
  const card = (place) => NK.el("article", { class: "place " + NK.VERDICTS[place.result].css },
    NK.el("header", {}, NK.el("h3", {}, place.name), NK.el("span", { class: "place-result" }, NK.verdict(place.result), " with the record")),
    NK.el("p", { class: "place-record" }, NK.el("strong", {}, place.kind === "inspection" ? "Official inspection: " : "Declared destination: "), place.record, " ",
      NK.el("a", { href: place.record_source.url }, "Read the record")),
    NK.el("div", { class: "place-pictures" }, picture(place, "before"), picture(place, "after")),
    NK.el("p", { class: "place-answer" }, NK.el("strong", {}, "Did the land change the way the record says? "), place.text),
    NK.el("p", { class: "small" }, "Could also be: " + place.could_be.join("; ") + "."));
  box.replaceChildren(
    NK.el("p", { class: "gone-lead" }, NK.el("strong", {}, NK.tonnes(d.cleared_t)), " cleared means about ",
      NK.el("strong", {}, `${NK.tonnes(d.soil_stones_t_low)} to ${NK.tonnes(d.soil_stones_t_high)}`), " of soil and stones that had to go somewhere."),
    NK.el("p", { class: "small" }, `Estimate: at four big-city dumps, ${d.soil_stones_pct_low} to ${d.soil_stones_pct_high}% of old waste was soil and stones (`,
      NK.el("a", { href: d.share_source.url }, d.share_source.title), "). Only a small part of old waste can be burned as fuel or recycled."),
    ...(d.places.length
      ? d.places.map(card)
      : [NK.el("p", { class: "card none" }, "We found no public record that gives the exact place where this site's soil and stones went, so there is no place to check from space. The city should be able to share it.")]),
    NK.el("p", { class: "small" }, "This check never changes the site's verdict. A satellite picture cannot show what is under the ground, or where it came from. ",
      d.places.length ? "Circles: the points and areas given in the record. Each pixel is 10 m on the ground. Contains modified Copernicus Sentinel data, via Microsoft Planetary Computer." : ""));
};

// Every source behind this page, from the site file itself
NK.sourceList = function (box, sources) {
  box.replaceChildren(...sources.map((x) => NK.el("li", {}, x.url ? NK.el("a", { href: x.url }, x.title) : x.title,
    x.accessed ? NK.el("small", {}, " · read " + NK.day(x.accessed)) : null)));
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
  NK.$("where").textContent = [s.site_name, s.city === s.state ? s.state : s.city + ", " + s.state].filter(Boolean).join(". ") + (s.precision === "site" ? "" : ". Map position is approximate.");
  NK.$("verdict").replaceChildren(NK.verdict(s.verdict));
  NK.$("reason").textContent = s.reason;
  NK.$("banner").classList.add(NK.VERDICTS[s.verdict].css);
  NK.$("banner").hidden = false;
  NK.claimTable(NK.$("claim"), s);
  NK.nearby(NK.$("near"), s);
  NK.disposal(NK.$("gone"), s);

  if (s.years.length) {
    if (!NK.use("image-slider", NK.$("pictures"), s.years, "data/")) NK.plain.pictures(NK.$("pictures"), s.years);
    NK.$("pictures").hidden = false;
    if (s.outline) NK.drawOutline(NK.$("pictures"), s);
    NK.$("picture-note").replaceChildren(s.outline ? "Yellow line: the mapped outline of the site. " : "",
      "Each pixel is 10 m on the ground, lightly sharpened, with the same colours every year. Contains modified Copernicus Sentinel data, via Microsoft Planetary Computer.");
  } else {
    NK.$("no-pictures").hidden = false;
    NK.$("pictures-group").classList.add("without");
  }

  if (!NK.use("checks-panel", NK.$("checks"), s.checks)) { NK.plain.checks(NK.$("checks"), s.checks); NK.$("checks").hidden = false; NK.$("checks-hint").hidden = true; }
  if (s.years.some((y) => y.waste_acres !== null)) {
    NK.use("waste-chart", NK.$("waste"), s.years);
    const card = await NK.load("model_card.json").catch(() => null); // the AI that measured these acres
    const here = card && card.per_site.find((p) => p.slug === slug);
    NK.$("model-title").hidden = !(card && NK.use("model-card", NK.$("model"), card));
    NK.$("model-here").textContent = !NK.$("model-title").hidden && here && here.auc !== null
      ? `On this site, which it never saw while learning, the model scored ${here.auc.toFixed(2)}.` : "";
  } else NK.$("waste").closest("[data-group]").hidden = true;
  const pass = [...s.height_passes].reverse().find((p) => !p.weak) || s.height_passes.at(-1) || null; // the pass T5 used: latest with 10+ points
  if (pass) {
    NK.use("height-chart", NK.$("height"), pass);
    NK.use("mound", NK.$("mound"), s.height_passes, s.height_m, (p) => NK.use("height-chart", NK.$("height"), p)); // the line follows the chosen pass
  } else NK.$("height").closest("[data-group]").hidden = true;
  NK.sourceList(NK.$("sources"), s.sources);
  addEventListener("beforeprint", () => { document.querySelector(".sheet-box").open = true; }); // print gives the evidence sheet
  NK.use("evidence-sheet", NK.$("sheet"), s);
  NK.$("download").href = `data/sites/${slug}.json`;
  NK.$("download").download = `nabhkanta-${slug}.json`;
});
