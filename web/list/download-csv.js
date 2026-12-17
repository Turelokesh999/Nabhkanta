// F25: Download as a spreadsheet. Full instructions: plan.md. Test: double-click download-csv.test.html
window.NK = window.NK || {};

// Return CSV text. First line: drap_id,site,state,original_waste_t,cleared_t,verdict,reason
// Then one line per site. Lines end with "\n". A missing number is left empty.
// If a value contains a comma, a quote or a line break, put it in quotes and double any quotes inside.
NK.sitesToCsv = function (sites) {
  // TODO
};

// Draw a "Download CSV" button that saves the sites as a file.
NK.downloadButton = function (box, sites, fileName) {
  // TODO
};
