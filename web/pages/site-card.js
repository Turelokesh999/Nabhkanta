
// F32: Site card
// Uses shared helpers from web/shared/helpers.js

window.NK = window.NK || {};

NK.siteCard = function (box, site) {
  const percent = NK.percent(site.remediated_t, site.legacy_t);

  // Keep the progress bar between 0% and 100%.
  const safePercent = percent === null
    ? null
    : Math.min(100, Math.max(0, percent));

  const card = NK.el("article", { class: "site-card-content" },

    // Site name and state
    NK.el("h2", {}, site.label || "Site name not recorded"),
    NK.el("p", { class: "site-card-state" },
      site.state || "State not recorded"
    ),

    // Verdict and explanation
    NK.el("div", { class: "site-card-verdict" },
      NK.verdict(site.verdict)
    ),
    NK.el("p", { class: "site-card-reason" },
      site.reason || "Reason not recorded"
    ),

    // Official figures
    NK.el("p", {},
      "Legacy waste: ",
      NK.tonnes(site.legacy_t)
    ),
    NK.el("p", {},
      "Remediated waste: ",
      NK.tonnes(site.remediated_t)
    ),

    // Claimed share and progress bar
    NK.el("div", { class: "site-card-progress" },
      NK.el("p", {},
        "Claimed share: ",
        safePercent === null ? "Not recorded" : safePercent + "%"
      ),
      safePercent === null
        ? null
        : NK.el("div", {
          class: "site-card-bar-track",
          role: "progressbar",
          "aria-label": "Claimed share of legacy waste cleared",
          "aria-valuemin": "0",
          "aria-valuemax": "100",
          "aria-valuenow": safePercent
        },
          NK.el("div", {
            class: "site-card-bar-fill",
            "data-bar": "",
            style: "width: " + safePercent + "%"
          })
        )
    ),

    // Link to the site's evidence page
    NK.el("a", {
      href: NK.siteUrl(site.slug),
      class: "site-card-link"
    }, "Open evidence")
  );

  box.replaceChildren(card);
};
