// F24: one bar per state, split by verdict. The state with the most sites fills the full width.
window.NK = window.NK || {};

NK.countByState = function (sites) {
  const by = {};
  for (const s of sites) {
    const row = (by[s.state] ??= { state: s.state, total: 0, consistent: 0, inconsistent: 0, cannot_tell: 0 });
    row.total++; row[s.verdict]++;
  }
  return Object.values(by).sort((a, b) => b.total - a.total || a.state.localeCompare(b.state));
};

NK.stateChart = function (box, sites) {
  const rows = NK.countByState(sites);
  if (!rows.length) return box.replaceChildren(NK.el("p", { class: "empty" }, "No sites to show"));
  const keys = ["inconsistent", "cannot_tell", "consistent"], most = rows[0].total;
  const words = (r) => keys.filter((k) => r[k]).map((k) => `${r[k]} ${NK.VERDICTS[k].label}`).join(", ");
  box.replaceChildren(NK.el("ul", { class: "rows" }, rows.map((r) => NK.el("li", { "data-state": r.state },
    NK.el("span", { class: "name" }, r.state),
    NK.el("span", { class: "bar", role: "img", "aria-label": `${r.state}: ${r.total} sites. ${words(r)}` },
      keys.filter((k) => r[k]).map((k) => NK.el("span", { "data-part": k, class: NK.VERDICTS[k].css, style: `width:${(100 * r[k]) / most}%`, title: `${r[k]} ${NK.VERDICTS[k].label}` })),
      NK.el("b", { class: "total", "aria-hidden": "true" }, String(r.total))),
    NK.el("span", { class: "breakdown", "aria-hidden": "true" },
      keys.filter((k) => r[k]).map((k) => NK.el("span", {}, `${NK.VERDICTS[k].symbol} ${r[k]} ${NK.VERDICTS[k].label}`)))))),
  NK.el("p", { class: "key" }, keys.map(NK.verdict)));
};
