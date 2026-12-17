// F41: Could the waste fit?. Full instructions: plan.md. Test: double-click fit-calculator.test.html
window.NK = window.NK || {};

// Tonnes per cubic metre the waste would need = tonnes / (acres x 4046.86 x height in metres).
// Return null if any number is missing, zero or negative.
NK.neededDensity = function (tonnes, acres, height) {
  // TODO
};

// Draw three labelled number boxes (names: tonnes, acres, height) filled from `start`, and the answer below.
// The answer changes while typing.
NK.fitCalculator = function (box, start) {
  // TODO
};
