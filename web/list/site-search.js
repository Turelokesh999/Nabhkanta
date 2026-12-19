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
  const input = NK.el("input", { type: "search", autocomplete: "off", placeholder: "Type a site name" });
  const results = NK.el("div", { class: "matches", "aria-live": "polite" });
  const field = NK.el("div", {}, NK.el("label", {}, "Find a site", input), results);

  function pick(site) {
    input.value = site.label;
    results.replaceChildren();
    input.focus();
    onPick(site);
  }

  input.addEventListener("input", () => {
    const matches = NK.findSites(sites, input.value, 5);
    results.replaceChildren(...matches.map((site) =>
      NK.el("button", { type: "button", onclick: () => pick(site) }, site.label)));
    if (input.value.trim() && !matches.length) results.append("No site found");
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
