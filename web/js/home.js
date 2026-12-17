// The home page: one question, the totals, the search, and the three answers explained.
NK.start(async () => {
  const data = await NK.load("sites.json");
  NK.showSampleNote(data);
  NK.indiaMap(NK.$("map"), data.sites);
  NK.use("totals-bar", NK.$("totals"), data.totals);
  NK.use("site-search", NK.$("search"), data.sites, (site) => { location.href = NK.siteUrl(site.slug); });
});
