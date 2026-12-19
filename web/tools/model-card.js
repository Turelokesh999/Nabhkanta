// F46: How good is the AI?. Full instructions: plan.md. Test: double-click model-card.test.html
window.NK = window.NK || {};

// card = model_card.json (see contracts.md). Numbers are null until the model has been tested.
// Show two bars, our model and the plain bare-soil index, then the sites tested and the known limits.
NK.modelCard = function (box, card) {
  if (!card) {
    box.replaceChildren(NK.el("p", { class: "empty" }, "Not measured yet."));
    return;
  }

  const hasScores =
    typeof card.auc_unseen_sites === "number" &&
    Number.isFinite(card.auc_unseen_sites) &&
    typeof card.auc_bare_soil_index === "number" &&
    Number.isFinite(card.auc_bare_soil_index);

  const parts = [];

  if (card.model) {
    parts.push(NK.el("p", { class: "model-name" }, card.model));
  }

  if (card.gate === "failed") {
    parts.push(
      NK.el(
        "p",
        { class: "gate failed" },
        "This model did not pass our own test, so the land check is turned off."
      )
    );
  } else if (card.gate === "passed") {
    parts.push(
      NK.el("p", { class: "gate passed" }, "✓ Passed our internal test gate on unseen sites.")
    );
  }

  if (!hasScores) {
    parts.push(
      NK.el("p", { class: "not-measured" }, "Not measured yet.")
    );
  } else {
    const makeBarRow = (labelText, score, barClass) => {
      const pct = Math.max(0, Math.min(100, Math.round(score * 100)));
      return NK.el(
        "div",
        { class: "bar-row" },
        NK.el(
          "div",
          { class: "bar-label" },
          NK.el("span", {}, labelText),
          NK.el("strong", {}, score.toFixed(2))
        ),
        NK.el(
          "div",
          { class: "bar-track" },
          NK.el("span", {
            class: "bar-fill " + barClass,
            "data-bar": "",
            style: "width:" + pct + "%",
          })
        )
      );
    };

    parts.push(
      NK.el(
        "div",
        { class: "bars" },
        makeBarRow("Our AI model (unseen sites)", card.auc_unseen_sites, "model"),
        makeBarRow("Plain bare-soil index", card.auc_bare_soil_index, "baseline")
      )
    );
  }

  parts.push(
    NK.el(
      "p",
      { class: "explain" },
      "AUC score: 1.00 is perfect and 0.50 is a coin toss. Scored by testing on sites it had never seen."
    )
  );

  const metaBits = [];
  if (typeof card.sites === "number" && Number.isFinite(card.sites)) {
    metaBits.push(card.sites.toLocaleString("en-IN") + " sites tested");
  }
  if (typeof card.pixels === "number" && Number.isFinite(card.pixels)) {
    metaBits.push(card.pixels.toLocaleString("en-IN") + " pixels");
  }
  if (typeof card.precision === "number" && Number.isFinite(card.precision)) {
    metaBits.push("Precision " + card.precision.toFixed(2));
  }
  if (typeof card.recall === "number" && Number.isFinite(card.recall)) {
    metaBits.push("Recall " + card.recall.toFixed(2));
  }
  if (metaBits.length > 0) {
    parts.push(NK.el("p", { class: "stats" }, metaBits.join(" · ")));
  }

  if (Array.isArray(card.known_limits) && card.known_limits.length > 0) {
    parts.push(
      NK.el("h3", { class: "limits-heading" }, "Known limits"),
      NK.el(
        "ul",
        { class: "limits" },
        card.known_limits.map((limit) => NK.el("li", {}, limit))
      )
    );
  }

  box.replaceChildren(...parts);
};
