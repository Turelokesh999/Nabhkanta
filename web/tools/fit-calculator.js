// F41: Could the waste fit?. Full instructions: plan.md. Test: double-click fit-calculator.test.html
window.NK = window.NK || {};

// Tonnes per cubic metre the waste would need = tonnes / (acres x 4046.86 x height in metres).
// Return null if any number is missing, zero or negative.
NK.neededDensity = function (tonnes, acres, height) {
  const t = Number(tonnes);
  const a = Number(acres);
  const h = Number(height);
  if (
    tonnes === null || tonnes === undefined || tonnes === "" ||
    acres === null || acres === undefined || acres === "" ||
    height === null || height === undefined || height === "" ||
    !Number.isFinite(t) || !Number.isFinite(a) || !Number.isFinite(h) ||
    t <= 0 || a <= 0 || h <= 0
  ) {
    return null;
  }
  return t / (a * 4046.86 * h);
};

// Draw three labelled number boxes (names: tonnes, acres, height) filled from `start`, and the answer below.
// The answer changes while typing.
NK.fitCalculator = function (box, start) {
  const s = start || {};
  const idPrefix = "fit-" + Math.random().toString(36).slice(2, 8);

  const makeField = (name, labelText, value, step) => {
    const id = idPrefix + "-" + name;
    const input = NK.el("input", {
      id,
      name,
      type: "number",
      min: "0",
      step: step || "any",
      value: value === null || value === undefined ? "" : String(value),
      inputmode: "decimal",
    });
    const label = NK.el("label", { for: id }, labelText);
    return { wrap: NK.el("div", { class: "field" }, label, input), input };
  };

  const tonnesField = makeField("tonnes", "Waste claimed (tonnes)", s.tonnes, "any");
  const acresField = makeField("acres", "Site area (acres)", s.acres, "any");
  const heightField = makeField("height", "Mound height (metres)", s.height, "any");
  const answer = NK.el("div", { class: "answer", "aria-live": "polite" });

  const describe = (density) => {
    if (density > 2.65) {
      return {
        label: "Denser than solid rock",
        css: "inconsistent",
        note: "Solid rock is about 2.65 t/m³. At least one recorded figure does not fit.",
      };
    }
    if (density > 1.7) {
      return {
        label: "Denser than landfill waste",
        css: "inconsistent",
        note: "Compacted landfill waste is typically 1.0 to 1.7 t/m³.",
      };
    }
    if (density > 1.3) {
      return {
        label: "Only if the waste is unusually dense",
        css: "cannot-tell",
        note: "Typical old dumpsite waste is usually below 1.3 t/m³.",
      };
    }
    return {
      label: "It could fit",
      css: "consistent",
      note: "This fits within normal waste density (assuming a full rectangular block).",
    };
  };

  const update = () => {
    const d = NK.neededDensity(
      tonnesField.input.value.trim(),
      acresField.input.value.trim(),
      heightField.input.value.trim()
    );
    if (d === null) {
      answer.className = "answer empty";
      answer.replaceChildren(
        NK.el("p", { class: "verdict-line" }, "Enter all three numbers"),
        NK.el("p", { class: "note" }, "All three values must be greater than zero.")
      );
      return;
    }
    const info = describe(d);
    answer.className = "answer " + info.css;
    answer.replaceChildren(
      NK.el("p", { class: "density" }, d.toFixed(2) + " t/m³"),
      NK.el("p", { class: "verdict-line" }, info.label),
      NK.el("p", { class: "note" }, info.note)
    );
  };

  [tonnesField.input, acresField.input, heightField.input].forEach((input) => {
    input.addEventListener("input", update);
  });

  const grid = NK.el("div", { class: "fields" }, tonnesField.wrap, acresField.wrap, heightField.wrap);
  const hint = NK.el(
    "p",
    { class: "formula" },
    "Needed density = tonnes ÷ (acres × 4,046.86 m² × height in m). A full box is the most generous shape; a sloped mound would need an even higher density."
  );

  box.replaceChildren(grid, answer, hint);
  update();
};
