// All sites: filter, table, download and the chart by state. They always show the same sites.
NK.start(async () => {
  const data = await NK.load("sites.json");
  NK.showSampleNote(data);
  const show = (sites) => {
    NK.use("sites-table", NK.$("table"), sites);
    NK.use("download-csv", NK.$("download"), sites, "nabhkanta-sites.csv");
    NK.use("state-chart", NK.$("states"), sites);
  };
  NK.use("site-filter", NK.$("filter"), data.sites, show);
  show(data.sites);
});
