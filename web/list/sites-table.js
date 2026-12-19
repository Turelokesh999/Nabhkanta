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
  const cleared = (s) => {
    const p = NK.percent(s.remediated_t, s.legacy_t);
    return [NK.tonnes(s.remediated_t), p === null ? null : NK.el("span", { class: "share", title: p + "% of the original waste" },
      NK.el("span", { class: "track" }, NK.el("i", { style: `width:${Math.min(100, p)}%` })), NK.el("small", {}, p + "%"))];
  };

  box.replaceChildren(NK.el("div", { class: "scroll" }, NK.el("table", {},
    NK.el("thead", {}, NK.el("tr", {}, head("Site", "label"), head("State", null, "state"), head("Original waste", "legacy_t", "num"),
      head("Cleared", "remediated_t", "num"), head("Verdict", "verdict"), head("Reason", null, "why"))),
    NK.el("tbody", {}, rows.map((s) => NK.el("tr", { class: NK.VERDICTS[s.verdict].css },
      cell("Site", "name", NK.el("a", { href: NK.siteUrl(s.slug) }, s.label)),
      cell("State", "state", s.state),
      cell("Original waste", "num", NK.tonnes(s.legacy_t)),
      cell("Cleared", "num", ...cleared(s)),
      cell("Verdict", "", NK.verdict(s.verdict)),
      cell("Reason", "why", s.reason)))))));
};
