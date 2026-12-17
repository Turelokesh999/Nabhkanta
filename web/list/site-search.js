// F26: Quick search with suggestions. Full instructions: plan.md. Test: double-click site-search.test.html
window.NK = window.NK || {};

// Return at most `max` sites whose name contains the text. Names that START with the text come first.
// Ignore capitals and outer spaces. Empty text returns [].
NK.findSites = function (sites, text, max) {
  // TODO
};

// Draw a labelled search box. While typing, show up to 5 matches as buttons.
// Clicking a match calls onPick(site), puts its name in the box and hides the matches.
NK.siteSearch = function (box, sites, onPick) {
  // TODO
};
