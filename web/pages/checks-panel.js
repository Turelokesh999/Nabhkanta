// F33: The five checks. Full instructions: plan.md. Test: double-click checks-panel.test.html
window.NK = window.NK || {};

// checks = the list of five checks in a site file (see contracts.md, "A check").
// Draw one <details> per check. Closed: code, name, result, headline.
// Open: the question, then every finding with its innocent explanations and its source.
NK.checksPanel = function (box, checks) {
  const panels = checks.map((check) => {
    const result = check.result === "not_run"
      ? "Not run"
      : check.result === "cannot_tell"
        ? "Cannot tell"
        : check.result.charAt(0).toUpperCase() + check.result.slice(1);

    const findings = check.findings.map((finding) => {
      const reasons = finding.could_be && finding.could_be.length
        ? NK.el("section", { class: "checks-panel-reasons" },
          NK.el("h4", {}, "Possible innocent reasons"),
          NK.el("ul", {}, finding.could_be.map((reason) => NK.el("li", {}, reason)))
        )
        : null;

      const source = finding.source_url
        ? NK.el("a", { href: finding.source_url }, finding.source)
        : NK.el("span", {}, finding.source);

      return NK.el("article", { class: "checks-panel-finding" },
        NK.el("p", { class: "checks-panel-finding-level" }, finding.level),
        NK.el("p", {}, finding.text),
        reasons,
        NK.el("p", { class: "checks-panel-source" }, "Source: ", source)
      );
    });

    return NK.el("details", {
      "data-check": check.id,
      class: "checks-panel-item"
    },
      NK.el("summary", {},
        NK.el("span", { class: "checks-panel-code" }, check.code),
        " ",
        NK.el("span", { class: "checks-panel-name" }, check.name),
        " — ",
        NK.el("span", { class: "checks-panel-result" }, result),
        NK.el("span", { class: "checks-panel-headline" }, check.headline)
      ),
      NK.el("div", { class: "checks-panel-content" },
        NK.el("p", { class: "checks-panel-question" }, check.question),
        findings
      )
    );
  });

  box.replaceChildren(...panels);
};
