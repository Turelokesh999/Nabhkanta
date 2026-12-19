// F21: the table of all sites. Click a heading to sort; click again to reverse. Missing numbers stay last.
window.NK = window.NK || {};

NK.sitesTable = function (box, sites, sort = { key: null, dir: 1 }) {
  if (!sites.length) return box.replaceChildren(NK.el("p", { class: "empty" }, "No sites to show"));
  const order = Object.keys(NK.VERDICTS), k = sort.key;
  const value = (s) => (k === "verdict" ? order.indexOf(s.verdict) : typeof s[k] === "string" ? s[k].toLowerCase() : s[k]);
  const rows = [...sites];
  if (k) rows.sort((a, b) => {
    const x = value(a), y = value(b);
    if ((x === null) !== (y === null)) return x === null ? 1 : -1; // a missing number is always last
    return x === null ? 0 : sort.dir * (x > y ? 1 : x < y ? -1 : 0);
  });

  const head = (text, key, cls) => NK.el("th", { scope: "col", class: cls, "aria-sort": key && k === key ? (sort.dir > 0 ? "ascending" : "descending") : null },
    key ? NK.el("button", { type: "button", "data-sort": key, onclick: () => {
      NK.sitesTable(box, sites, { key, dir: k === key ? -sort.dir : 1 });
      box.querySelector(`button[data-sort="${key}"]`).focus({ preventScroll: true });
    } }, text) : text);
  const cell = (label, cls, ...content) => NK.el("td", { "data-label": label, class: cls }, ...content);
  const place = (s) => [s.city, s.state].filter((x, i, a) => x && a.indexOf(x) === i && !s.label.includes(x + ",")).join(", ") || s.state;
  // Cleared: the share in big type, a bar, and the tonnes under it
  const cleared = (s) => {
    const p = NK.percent(s.remediated_t, s.legacy_t);
    return [p === null ? null : NK.el("span", { class: "share", title: p + "% of the original waste" },
      NK.el("b", {}, p + "%"), NK.el("span", { class: "track" }, NK.el("i", { style: `width:${Math.min(100, p)}%` }))),
    NK.el("small", { class: "tonnes" }, NK.tonnes(s.remediated_t))];
  };
  // A press anywhere on a row opens the site; the name stays the real link for keyboards
  const open = (s) => (e) => { if (!e.target.closest("a, button") && !getSelection().toString()) location.href = NK.siteUrl(s.slug); };

  box.replaceChildren(NK.el("div", { class: "scroll" }, NK.el("table", {},
    NK.el("thead", {}, NK.el("tr", {}, head("Site", "label", "site"), head("Original waste", "legacy_t", "num"),
      head("Cleared", "remediated_t", "num"), head("Verdict", "verdict"), head("Reason", null, "why"))),
    NK.el("tbody", {}, rows.map((s) => NK.el("tr", { class: NK.VERDICTS[s.verdict].css, onclick: open(s) },
      cell("Site", "name", NK.el("a", { href: NK.siteUrl(s.slug) }, s.label), NK.el("small", { class: "place" }, place(s))),
      cell("Original waste", "num waste", NK.tonnes(s.legacy_t)),
      cell("Cleared", "num cleared", ...cleared(s)),
      cell("Verdict", "verdict-cell", NK.verdict(s.verdict)),
      cell("Reason", "why", s.reason, NK.el("span", { class: "go", "aria-hidden": "true" }, "\u203a"))))))));
};
