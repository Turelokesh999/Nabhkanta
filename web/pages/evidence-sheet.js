// F34: Printable evidence sheet. Full instructions: plan.md. Test: double-click evidence-sheet.test.html
window.NK = window.NK || {};

// site = a full site file (see contracts.md, sites/<slug>.json).
// Draw one A4 page: name, verdict, reason, official numbers, the five checks, innocent reasons, sources, date.
NK.evidenceSheet = function (box, site) {
  const recorded = (value, format) =>
    value === null || value === undefined || (typeof value === "number" && !Number.isFinite(value))
      ? "Not recorded"
      : format(value);

  const number = (value) => String(value);
  const checks = (site.checks || []).map((check) => {
    const result = check.result === "not_run"
      ? "Not run"
      : check.result === "cannot_tell"
        ? "Cannot tell"
        : check.result.charAt(0).toUpperCase() + check.result.slice(1);

    const findings = (check.findings || []).map((finding) => {
      const reasons = finding.could_be && finding.could_be.length
        ? NK.el("section", { class: "evidence-sheet-reasons" },
          NK.el("h4", {}, "Possible innocent reasons"),
          NK.el("ul", {}, finding.could_be.map((reason) => NK.el("li", {}, reason)))
        )
        : null;
      const source = finding.source_url
        ? NK.el("a", { href: finding.source_url }, finding.source || "Source")
        : NK.el("span", {}, finding.source || "Not recorded");

      return NK.el("article", { class: "evidence-sheet-finding" },
        NK.el("p", { class: "evidence-sheet-level" }, finding.level || "Finding"),
        NK.el("p", {}, finding.text || "Not recorded"),
        reasons,
        NK.el("p", { class: "evidence-sheet-source" }, "Source: ", source)
      );
    });

    return NK.el("section", {
      class: "evidence-sheet-check",
      "data-check": check.id
    },
      NK.el("h3", {}, check.code + " — " + check.name + ": " + result),
      NK.el("p", { class: "evidence-sheet-headline" }, check.headline || "Not recorded"),
      NK.el("p", {}, check.question || "Not recorded"),
      findings
    );
  });

  const sources = (site.sources || []).map((source) => NK.el("li", {},
    source.url
      ? NK.el("a", { href: source.url }, source.title || source.url)
      : (source.title || "Not recorded")
  ));

  const name = site.site_name || site.label || "Site name not recorded";
  const verdict = NK.VERDICTS[site.verdict]
    ? NK.verdict(site.verdict)
    : NK.el("span", {}, "Cannot tell");

  box.replaceChildren(
    NK.el("article", { class: "evidence-sheet-page" },
      site.is_sample ? NK.el("p", { class: "evidence-sheet-sample" }, "Sample values, not real results") : null,
      NK.el("header", { class: "evidence-sheet-header" },
        NK.el("h2", {}, name),
        NK.el("p", {}, site.state || "State not recorded"),
        NK.el("p", { class: "evidence-sheet-verdict" }, "Verdict: ", verdict),
        NK.el("p", { class: "evidence-sheet-reason" }, site.reason || "Reason not recorded"),
        NK.el("p", { class: "evidence-sheet-date" }, "Snapshot date: ", site.snapshot_date || "Not recorded")
      ),
      NK.el("section", { class: "evidence-sheet-numbers" },
        NK.el("h3", {}, "Official numbers"),
        NK.el("dl", {},
          NK.el("dt", {}, "Legacy waste"),
          NK.el("dd", {}, recorded(site.legacy_t, NK.tonnes)),
          NK.el("dt", {}, "Remediated waste"),
          NK.el("dd", {}, recorded(site.remediated_t, NK.tonnes)),
          NK.el("dt", {}, "Area"),
          NK.el("dd", {}, recorded(site.area_acres, (value) => number(value) + " acres")),
          NK.el("dt", {}, "Height"),
          NK.el("dd", {}, recorded(site.height_m, (value) => number(value) + " m")),
          NK.el("dt", {}, "Reclaimed area"),
          NK.el("dd", {}, recorded(site.reclaimed_acres, (value) => number(value) + " acres"))
        )
      ),
      NK.el("section", { class: "evidence-sheet-checks" },
        NK.el("h3", {}, "The five checks"),
        checks
      ),
      NK.el("section", { class: "evidence-sheet-sources" },
        NK.el("h3", {}, "Sources"),
        NK.el("ul", {}, sources.length ? sources : [NK.el("li", {}, "Not recorded")])
      ),
      NK.el("p", { class: "evidence-sheet-disclaimer" }, "It does not say why, and accuses nobody."),
      NK.el("button", { type: "button", class: "evidence-sheet-print", onclick: () => window.print() }, "Print")
    )
  );
};
