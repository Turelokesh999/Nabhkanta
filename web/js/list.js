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
  if (NK.use("site-filter", NK.$("filter"), data.sites, show)) quick(data.sites);
  show(data.sites);
});

// Big buttons above the filter: one press shows only one verdict. They work the filter's own Verdict list
function quick(sites) {
  const select = NK.$("filter").querySelector('select[name="verdict"]');
  if (!select) return;
  const keys = ["", "inconsistent", "cannot_tell", "consistent"];
  const buttons = keys.map((k) => {
    const n = k ? sites.filter((s) => s.verdict === k).length : sites.length;
    const v = NK.VERDICTS[k];
    return NK.el("button", { type: "button", class: "quick-chip " + (v ? v.css : "all"), "data-verdict": k, onclick: () => {
      select.value = k; select.dispatchEvent(new Event("change"));
    } }, NK.el("b", {}, String(n)), NK.el("span", {}, v ? v.symbol + " " + v.label : "All sites"));
  });
  const sync = () => buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.verdict === select.value)));
  select.addEventListener("change", sync);
  NK.$("filter").addEventListener("click", (e) => { if (e.target.closest("button")) setTimeout(sync); }); // the Clear button
  sync();
  NK.$("quick").replaceChildren(...buttons);
  NK.$("quick").hidden = false;
}
