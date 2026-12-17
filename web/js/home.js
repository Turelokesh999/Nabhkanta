// The home page: the question, the totals, the search, the map, and the largest sites whose figures do not fit.
NK.start(async () => {
  const data = await NK.load("sites.json");
  NK.showSampleNote(data);
  NK.indiaMap(NK.$("map"), data.sites);
  NK.use("totals-bar", NK.$("totals"), data.totals);
  NK.use("site-search", NK.$("search"), data.sites, (site) => { location.href = NK.siteUrl(site.slug); });

  // One box per site for P2's site card. With no card part yet, the whole section stays hidden
  const biggest = data.sites.filter((s) => s.verdict === "inconsistent" && s.legacy_t !== null)
    .sort((a, b) => b.legacy_t - a.legacy_t).slice(0, 6);
  const gaps = NK.$("gaps");
  gaps.replaceChildren(...biggest.map(() => NK.el("div", { "data-part-box": "" })));
  [...gaps.children].forEach((box, i) => NK.use("site-card", box, biggest[i]));
});
