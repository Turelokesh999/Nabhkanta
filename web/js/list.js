// All sites: filter, table, download and the chart by state. They always show the same sites.
NK.start(async () => {
  const data = await NK.load("sites.json");
  NK.showSampleNote(data);
  NK.$("intro").textContent = `All ${data.sites.length} dumpsites on the government\u2019s DRAP dashboard, saved on ${new Date(data.snapshot_date + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" })}. Choose a site to see the evidence.`;
  const show = (sites) => {
    NK.use("sites-table", NK.$("table"), sites);
    NK.use("download-csv", NK.$("download"), sites, "nabhkanta-sites.csv");
    NK.use("state-chart", NK.$("states"), sites);
  };
  NK.use("site-filter", NK.$("filter"), data.sites, show);
  show(data.sites);
});
