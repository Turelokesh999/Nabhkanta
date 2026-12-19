// F43: Before and after images. Full instructions: plan.md. Test: double-click image-slider.test.html
window.NK = window.NK || {};

// years = list from a site file (see contracts.md, "A year"). Image address = base + year.image
// Show the first year on the left and the last year on the right of a handle the visitor can drag.
// Use <input type="range"> for the handle, so the keyboard works for free.
NK.imageSlider = function (box, years, base) {
  const list = Array.isArray(years) ? years.filter((y) => y && y.image) : [];
  const prefix = base || "";

  if (list.length === 0) {
    box.replaceChildren(
      NK.el("p", { class: "empty" }, "No images for this site.")
    );
    return;
  }

  const formatDates = (year) => {
    if (!year || !Array.isArray(year.dates) || year.dates.length === 0) return "Date not recorded";
    return year.dates.join(", ");
  };

  if (list.length === 1) {
    const only = list[0];
    const img = NK.el("img", {
      class: "single-img",
      src: prefix + only.image,
      alt: "Satellite image for season " + only.season,
    });
    const fallback = NK.el("p", { class: "img-error", hidden: true }, "Image could not be loaded.");
    img.addEventListener("error", () => {
      img.hidden = true;
      fallback.hidden = false;
    });
    const stage = NK.el("div", { class: "stage" }, img, fallback);
    const meta = NK.el(
      "p",
      { class: "meta" },
      NK.el("strong", {}, only.season),
      " · Dates: " + formatDates(only)
    );
    box.replaceChildren(stage, meta);
    return;
  }

  let leftIndex = 0;
  let rightIndex = list.length - 1;
  const idPrefix = "slider-" + Math.random().toString(36).slice(2, 8);

  const makeSelect = (id, labelText, selectedIndex) => {
    const select = NK.el(
      "select",
      { id },
      list.map((y) => NK.el("option", { value: y.season }, y.season))
    );
    select.value = list[selectedIndex].season;
    return NK.el(
      "div",
      { class: "picker" },
      NK.el("label", { for: id }, labelText),
      select
    );
  };

  const leftPickerWrap = makeSelect(idPrefix + "-left", "Before (left)", leftIndex);
  const rightPickerWrap = makeSelect(idPrefix + "-right", "After (right)", rightIndex);
  const leftSelect = leftPickerWrap.querySelector("select");
  const rightSelect = rightPickerWrap.querySelector("select");

  const topImg = NK.el("img", {
    class: "layer before",
    "data-top": "",
    src: prefix + list[leftIndex].image,
    alt: "Satellite image for season " + list[leftIndex].season,
  });
  const bottomImg = NK.el("img", {
    class: "layer after",
    src: prefix + list[rightIndex].image,
    alt: "Satellite image for season " + list[rightIndex].season,
  });

  const errorBanner = NK.el("p", { class: "img-error", hidden: true }, "One or more images could not be loaded.");
  const checkError = () => {
    const failed = (topImg.dataset.failed === "1") || (bottomImg.dataset.failed === "1");
    errorBanner.hidden = !failed;
  };
  topImg.addEventListener("error", () => { topImg.dataset.failed = "1"; checkError(); });
  topImg.addEventListener("load", () => { topImg.dataset.failed = "0"; checkError(); });
  bottomImg.addEventListener("error", () => { bottomImg.dataset.failed = "1"; checkError(); });
  bottomImg.addEventListener("load", () => { bottomImg.dataset.failed = "0"; checkError(); });

  const divider = NK.el("div", { class: "divider", "aria-hidden": "true" });
  const range = NK.el("input", {
    id: idPrefix + "-range",
    class: "handle",
    type: "range",
    min: "0",
    max: "100",
    value: "50",
    "aria-label": "Compare before and after satellite images",
  });

  const leftBadge = NK.el("span", { class: "badge left" }, list[leftIndex].season);
  const rightBadge = NK.el("span", { class: "badge right" }, list[rightIndex].season);

  const stage = NK.el(
    "div",
    { class: "stage" },
    topImg,
    bottomImg,
    divider,
    leftBadge,
    rightBadge,
    range
  );

  const leftCaption = NK.el("div", { class: "caption" });
  const rightCaption = NK.el("div", { class: "caption right" });
  const captions = NK.el("div", { class: "captions" }, leftCaption, rightCaption);

  const updateSplit = () => {
    const pct = Math.max(0, Math.min(100, Number(range.value) || 0));
    const rightCut = 100 - pct;
    topImg.style.clipPath = "inset(0 " + rightCut + "% 0 0)";
    divider.style.left = pct + "%";
  };

  const updateYears = () => {
    const leftYear = list[leftIndex];
    const rightYear = list[rightIndex];

    topImg.dataset.failed = "0";
    bottomImg.dataset.failed = "0";
    errorBanner.hidden = true;

    topImg.setAttribute("src", prefix + leftYear.image);
    topImg.setAttribute("alt", "Satellite image for season " + leftYear.season);
    bottomImg.setAttribute("src", prefix + rightYear.image);
    bottomImg.setAttribute("alt", "Satellite image for season " + rightYear.season);

    leftBadge.textContent = leftYear.season;
    rightBadge.textContent = rightYear.season;

    leftCaption.replaceChildren(
      NK.el("strong", {}, leftYear.season + " "),
      NK.el("span", { class: "dates" }, formatDates(leftYear))
    );
    rightCaption.replaceChildren(
      NK.el("strong", {}, rightYear.season + " "),
      NK.el("span", { class: "dates" }, formatDates(rightYear))
    );
  };

  range.addEventListener("input", updateSplit);
  leftSelect.addEventListener("change", () => {
    const idx = list.findIndex((y) => y.season === leftSelect.value);
    if (idx >= 0) {
      leftIndex = idx;
      updateYears();
    }
  });
  rightSelect.addEventListener("change", () => {
    const idx = list.findIndex((y) => y.season === rightSelect.value);
    if (idx >= 0) {
      rightIndex = idx;
      updateYears();
    }
  });

  const controls = NK.el("div", { class: "controls" }, leftPickerWrap, rightPickerWrap);
  box.replaceChildren(controls, stage, errorBanner, captions);
  updateSplit();
  updateYears();
};
