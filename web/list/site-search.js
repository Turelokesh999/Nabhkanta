// F26: Quick search with suggestions. Full instructions: plan.md. Test: double-click site-search.test.html
window.NK = window.NK || {};

// Return at most `max` sites whose name contains the text. Names that START with the text come first.
// Ignore capitals and outer spaces. Empty text returns [].
NK.findSites = function (sites, text, max = 5) {
  const query = text.trim().toLowerCase();
  if (!query || max <= 0) return [];

  // Keep the supplied order within each group, then limit the combined results.
  const prefixes = [], others = [];
  for (const site of sites) {
    const name = site.label.toLowerCase();
    if (name.startsWith(query)) prefixes.push(site);
    else if (name.includes(query)) others.push(site);
  }
  return prefixes.concat(others).slice(0, max);
};

// Draw a labelled search box. While typing, show up to 5 matches as buttons.
// Clicking a match calls onPick(site), puts its name in the box and hides the matches.
NK.siteSearch = function (box, sites, onPick) {
  const input = NK.el("input", { type: "search", autocomplete: "off", spellcheck: "false",
    placeholder: "Search " + sites.length + " dumpsites, e.g. Ghazipur" });
  const results = NK.el("div", { class: "matches", "aria-live": "polite" });
  const field = NK.el("div", { class: "search-field" },
    NK.el("label", {}, NK.el("span", { class: "search-label" }, "Find a dumpsite"), input), results);

  // The site name with the typed text marked, so you can see why it matched
  function nameWithMark(label, query) {
    const at = label.toLowerCase().indexOf(query);
    if (at < 0) return [label];
    return [label.slice(0, at), NK.el("mark", {}, label.slice(at, at + query.length)), label.slice(at + query.length)];
  }

  function row(site, query) {
    const where = [site.city, site.state].filter((x, i, a) => x && a.indexOf(x) === i).join(", ");
    return NK.el("button", { type: "button", class: "match", onclick: () => pick(site) },
      NK.el("span", { class: "match-text" },
        NK.el("span", { class: "match-name" }, ...nameWithMark(site.label, query)),
        where ? NK.el("span", { class: "match-where" }, where) : ""),
      NK.VERDICTS[site.verdict] ? NK.el("span", { class: "match-verdict" }, NK.verdict(site.verdict)) : "");
  }

  function pick(site) {
    input.value = site.label;
    results.replaceChildren();
    input.focus();
    onPick(site);
  }

  input.addEventListener("input", () => {
    const query = input.value.trim().toLowerCase();
    const matches = NK.findSites(sites, input.value, 5);
    results.replaceChildren(...matches.map((site) => row(site, query)));
    if (query && !matches.length) {
      results.append(NK.el("p", { class: "none" }, "No site found. Try a city name, such as Delhi or Chennai."));
    }
  });

  // Pressing on a match keeps the focus in the box, so the click below always lands
  results.addEventListener("mousedown", (event) => event.preventDefault());
  // Clicking or tabbing away from the search closes the list
  field.addEventListener("focusout", (event) => {
    if (!field.contains(event.relatedTarget)) results.replaceChildren();
  });

  field.addEventListener("keydown", (event) => {
    if (event.isComposing || !results.hasChildNodes()) return;
    const buttons = [...results.querySelectorAll("button")];
    if (event.key === "Escape") {
      event.preventDefault();
      results.replaceChildren();
      input.focus();
    } else if (buttons.length && event.key === "Enter" && event.target === input) {
      event.preventDefault();
      buttons[0].click();
    } else if (buttons.length && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
      event.preventDefault();
      const controls = [input, ...buttons];
      const step = event.key === "ArrowDown" ? 1 : -1;
      controls[(controls.indexOf(event.target) + step + controls.length) % controls.length].focus();
    }
  });
  box.replaceChildren(field);
};
