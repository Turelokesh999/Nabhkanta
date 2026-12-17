// F25: the sites as a spreadsheet file (CSV), made in the browser with no server.
window.NK = window.NK || {};

NK.sitesToCsv = function (sites) {
  const cell = (v) => {
    v = v === null || v === undefined ? "" : String(v);
    return /[",\n\r]/.test(v) ? '"' + v.replaceAll('"', '""') + '"' : v;
  };
  const head = ["drap_id", "site", "state", "original_waste_t", "cleared_t", "verdict", "reason"];
  const rows = sites.map((s) => [s.drap_id, s.label, s.state, s.legacy_t, s.remediated_t, NK.VERDICTS[s.verdict].label, s.reason]);
  return [head, ...rows].map((r) => r.map(cell).join(",")).join("\n") + "\n";
};

NK.downloadButton = function (box, sites, fileName) {
  const save = () => {
    // The mark at the start tells Excel the file is UTF-8, so names with accents open correctly
    const url = URL.createObjectURL(new Blob(["﻿" + NK.sitesToCsv(sites)], { type: "text/csv;charset=utf-8" }));
    NK.el("a", { href: url, download: fileName }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  box.replaceChildren(NK.el("button", { type: "button", onclick: save },
    NK.svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" }, NK.svg("path", { d: "M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 19h14" })),
    "Download CSV"),
  NK.el("span", { class: "note" }, `${sites.length} ${sites.length === 1 ? "site" : "sites"}, opens in Excel or Sheets`));
};
