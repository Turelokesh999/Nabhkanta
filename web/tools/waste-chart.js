// F44: Waste surface over the years. Full instructions: plan.md. Test: double-click waste-chart.test.html
window.NK = window.NK || {};

// Draw a line chart (SVG) of waste_acres for each season, with the low-high range as a shaded band.
// Skip seasons where waste_acres is null. Also write the first and last value as a sentence.
NK.wasteChart = function (box, years) {
  const list = Array.isArray(years) ? years : [];
  const valid = list
    .map((y, idx) => ({ y, idx }))
    .filter((entry) => entry.y && typeof entry.y.waste_acres === "number" && Number.isFinite(entry.y.waste_acres));

  if (valid.length === 0) {
    box.replaceChildren(
      NK.el("p", { class: "empty" }, "The land check was not run for this site.")
    );
    return;
  }

  const fmt = (n) => (Number.isInteger(n) ? String(n) : n.toFixed(1));
  const first = valid[0].y;
  const last = valid[valid.length - 1].y;
  const summaryText =
    first.season === last.season
      ? fmt(first.waste_acres) + " acres in " + first.season + "."
      : fmt(first.waste_acres) + " acres in " + first.season + ", " + fmt(last.waste_acres) + " acres in " + last.season + ".";

  const W = 600;
  const H = 240;
  const pad = { top: 24, right: 24, bottom: 44, left: 52 };
  const innerW = W - pad.left - pad.right;
  const innerH = H - pad.top - pad.bottom;

  const xAt = (idx) => {
    if (list.length <= 1) return pad.left + innerW / 2;
    return pad.left + (idx / (list.length - 1)) * innerW;
  };

  let maxVal = 0;
  for (const { y } of valid) {
    const high = typeof y.waste_acres_high === "number" && Number.isFinite(y.waste_acres_high) ? y.waste_acres_high : y.waste_acres;
    if (high > maxVal) maxVal = high;
    if (y.waste_acres > maxVal) maxVal = y.waste_acres;
  }
  const yMax = maxVal > 0 ? Math.ceil(maxVal * 1.15) : 1;
  const yAt = (val) => pad.top + innerH - (Math.max(0, val) / yMax) * innerH;

  const children = [];

  // Horizontal grid lines and y-axis labels
  const ticks = maxVal > 0 ? [0, yMax / 2, yMax] : [0];
  for (const t of ticks) {
    const yPos = yAt(t);
    children.push(
      NK.svg("line", {
        x1: pad.left,
        y1: yPos.toFixed(1),
        x2: W - pad.right,
        y2: yPos.toFixed(1),
        class: "grid",
      })
    );
    const label = NK.svg("text", {
      x: pad.left - 8,
      y: (yPos + 4).toFixed(1),
      "text-anchor": "end",
      class: "axis-label",
    });
    label.textContent = Number.isInteger(t) ? String(t) : t.toFixed(1);
    children.push(label);
  }

  // Y-axis unit label
  const yUnit = NK.svg("text", {
    x: pad.left,
    y: 14,
    class: "axis-title",
  });
  yUnit.textContent = "Waste surface (acres)";
  children.push(yUnit);

  // Shaded low-high range band
  const rangePts = valid.map(({ y, idx }) => {
    const low = typeof y.waste_acres_low === "number" && Number.isFinite(y.waste_acres_low) ? y.waste_acres_low : y.waste_acres;
    const high = typeof y.waste_acres_high === "number" && Number.isFinite(y.waste_acres_high) ? y.waste_acres_high : y.waste_acres;
    return { x: xAt(idx), yLow: yAt(low), yHigh: yAt(high) };
  });

  if (rangePts.length >= 2) {
    const topEdge = rangePts.map((p) => p.x.toFixed(1) + "," + p.yHigh.toFixed(1));
    const bottomEdge = [...rangePts].reverse().map((p) => p.x.toFixed(1) + "," + p.yLow.toFixed(1));
    children.push(
      NK.svg("polygon", {
        points: topEdge.concat(bottomEdge).join(" "),
        class: "range",
        "data-range": "",
      })
    );
  } else {
    const p = rangePts[0];
    children.push(
      NK.svg("rect", {
        x: (p.x - 10).toFixed(1),
        y: p.yHigh.toFixed(1),
        width: 20,
        height: Math.max(2, p.yLow - p.yHigh).toFixed(1),
        class: "range",
        "data-range": "",
      })
    );
  }

  // Main line connecting valid points
  const linePts = valid.map(({ y, idx }) => xAt(idx).toFixed(1) + "," + yAt(y.waste_acres).toFixed(1));
  children.push(
    NK.svg("polyline", {
      points: linePts.join(" "),
      fill: "none",
      class: "line",
      "data-line": "",
    })
  );

  // Data dots with accessible title tooltips
  for (const { y, idx } of valid) {
    const cx = xAt(idx).toFixed(1);
    const cy = yAt(y.waste_acres).toFixed(1);
    const tip = NK.svg("title", {});
    const hasRange =
      typeof y.waste_acres_low === "number" &&
      typeof y.waste_acres_high === "number";
    tip.textContent = hasRange
      ? y.season + ": " + fmt(y.waste_acres) + " acres (range " + fmt(y.waste_acres_low) + "–" + fmt(y.waste_acres_high) + ")"
      : y.season + ": " + fmt(y.waste_acres) + " acres";
    children.push(
      NK.svg("circle", { cx, cy, r: 5, class: "dot" }, tip)
    );
  }

  // X-axis season labels (every season, including null ones)
  list.forEach((y, idx) => {
    const xPos = xAt(idx).toFixed(1);
    const hasVal = y && typeof y.waste_acres === "number" && Number.isFinite(y.waste_acres);
    const lbl = NK.svg("text", {
      x: xPos,
      y: H - 14,
      "text-anchor": "middle",
      // "minor": every other season, counted back from the last one, hidden on small screens
      class: "axis-label season" + (hasVal ? "" : " missing") + ((list.length - 1 - idx) % 2 ? " minor" : ""),
    });
    lbl.textContent = y && y.season ? y.season : "";
    children.push(lbl);
  });

  const svg = NK.svg(
    "svg",
    {
      viewBox: "0 0 " + W + " " + H,
      role: "img",
      "aria-label": "Waste surface area by season: " + summaryText,
      class: "chart-svg",
    },
    children
  );

  const summary = NK.el("p", { class: "summary" }, summaryText);
  const legend = NK.el(
    "p",
    { class: "legend" },
    NK.el("span", { class: "swatch line-swatch", "aria-hidden": "true" }),
    " Estimated waste surface  ",
    NK.el("span", { class: "swatch range-swatch", "aria-hidden": "true" }),
    " Low–high error range"
  );

  box.replaceChildren(summary, svg, legend);
};
