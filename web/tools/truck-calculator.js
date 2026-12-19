// F42: How fast would trucks have to leave?. Full instructions: plan.md. Test: double-click truck-calculator.test.html
window.NK = window.NK || {};

// Seconds between trucks if this much leaves in 24 hours = 86400 / (tonnes / truck size).
// Return null if a number is missing, zero or negative.
NK.secondsPerTruck = function (tonnesPerDay, truckTonnes) {
  const t = Number(tonnesPerDay);
  const k = Number(truckTonnes);
  if (
    tonnesPerDay === null || tonnesPerDay === undefined || tonnesPerDay === "" ||
    truckTonnes === null || truckTonnes === undefined || truckTonnes === "" ||
    !Number.isFinite(t) || !Number.isFinite(k) ||
    t <= 0 || k <= 0
  ) {
    return null;
  }
  return 86400 / (t / k);
};

// Draw two labelled number boxes (names: tonnes, truck) filled from `start`, and the answer below.
NK.truckCalculator = function (box, start) {
  const s = start || {};
  const idPrefix = "truck-" + Math.random().toString(36).slice(2, 8);

  const makeField = (name, labelText, value) => {
    const id = idPrefix + "-" + name;
    const input = NK.el("input", {
      id,
      name,
      type: "number",
      min: "0",
      step: "any",
      value: value === null || value === undefined ? "" : String(value),
      inputmode: "decimal",
    });
    const label = NK.el("label", { for: id }, labelText);
    return { wrap: NK.el("div", { class: "field" }, label, input), input };
  };

  const tonnesField = makeField("tonnes", "Waste logged in a day (tonnes)", s.tonnes);
  const truckField = makeField("truck", "Truck load size (tonnes)", s.truck);
  const answer = NK.el("div", { class: "answer", "aria-live": "polite" });

  const update = () => {
    const tRaw = tonnesField.input.value.trim();
    const kRaw = truckField.input.value.trim();
    const sec = NK.secondsPerTruck(tRaw, kRaw);
    if (sec === null) {
      answer.className = "answer empty";
      answer.replaceChildren(
        NK.el("p", { class: "headline" }, "Enter both numbers"),
        NK.el("p", { class: "note" }, "Both values must be greater than zero.")
      );
      return;
    }

    const trucks = Number(tRaw) / Number(kRaw);
    const truckCount = Math.round(trucks).toLocaleString("en-IN");
    const pace =
      sec < 120
        ? "one every " + sec.toFixed(1) + " seconds"
        : "one every " + (sec / 60).toFixed(1) + " minutes";

    answer.className = "answer";
    answer.replaceChildren(
      NK.el("p", { class: "headline" }, truckCount + " trucks a day: " + pace),
      NK.el("p", { class: "note" }, "Assumes trucks run non-stop across all 24 hours (86,400 seconds).")
    );
  };

  tonnesField.input.addEventListener("input", update);
  truckField.input.addEventListener("input", update);

  const grid = NK.el("div", { class: "fields" }, tonnesField.wrap, truckField.wrap);
  const hint = NK.el(
    "p",
    { class: "formula" },
    "Seconds per truck = 86,400 ÷ (tonnes per day ÷ tonnes per truck)."
  );

  box.replaceChildren(grid, answer, hint);
  update();
};
