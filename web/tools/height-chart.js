// F45: Height along the laser line. Full instructions: plan.md. Test: double-click height-chart.test.html
window.NK = window.NK || {};

// pass = one entry of height_passes (see contracts.md, "A height pass"), or null.
// Draw two lines in one SVG: the old height (2011-15) and the laser height. Shade the part that is on the site.
NK.heightChart = function (box, pass) {
  if (!pass || !Array.isArray(pass.profile) || pass.profile.length === 0) {
    box.replaceChildren(
      NK.el("p", { class: "empty" }, "No laser pass crosses this site.")
    );
    return;
  }

  const pts = pass.profile;
  const fmt = (n) => (Number.isInteger(n) ? String(n) : Number(n).toFixed(1));
  const change = typeof pass.change_m === "number" && Number.isFinite(pass.change_m) ? pass.change_m : null;
  const noise = typeof pass.noise_m === "number" && Number.isFinite(pass.noise_m) ? pass.noise_m : null;

  let changeText = "Change not recorded";
  if (change !== null && noise !== null) {
    if (Math.abs(change) < 2 * noise) {
      changeText = "No clear change (difference " + fmt(Math.abs(change)) + " m, error ±" + fmt(noise) + " m)";
    } else if (change < 0) {
      changeText = fmt(Math.abs(change)) + " m lower than 2011-15 (error ±" + fmt(noise) + " m)";
    } else {
      changeText = fmt(change) + " m higher than 2011-15 (error ±" + fmt(noise) + " m)";
    }
  } else if (change !== null) {
    changeText = change < 0 ? fmt(Math.abs(change)) + " m lower than 2011-15" : fmt(change) + " m higher than 2011-15";
  }

  const W = 600;
  const H = 240;
  const pad = { top: 24, right: 20, bottom: 40, left: 52 };
  const innerW = W - pad.left - pad.right;
  const innerH = H - pad.top - pad.bottom;

  const minD = Math.min(...pts.map((p) => p.distance_m));
  const maxD = Math.max(...pts.map((p) => p.distance_m));
  const dSpan = maxD - minD || 1;
  const xAt = (d) => pad.left + ((d - minD) / dSpan) * innerW;

  const allH = [];
  for (const p of pts) {
    if (typeof p.old_m === "number" && Number.isFinite(p.old_m)) allH.push(p.old_m);
    if (typeof p.new_m === "number" && Number.isFinite(p.new_m)) allH.push(p.new_m);
  }
  const rawMin = allH.length ? Math.min(...allH) : 0;
  const rawMax = allH.length ? Math.max(...allH) : 1;
  const hSpan = rawMax - rawMin || 1;
  const yMin = rawMin - hSpan * 0.1;
  const yMax = rawMax + hSpan * 0.1;
  const ySpan = yMax - yMin || 1;
  const yAt = (h) => pad.top + innerH - ((h - yMin) / ySpan) * innerH;

  const children = [];

  // Shade contiguous on-site segments
  let runStart = null;
  for (let i = 0; i <= pts.length; i++) {
    const onSite = i < pts.length && Boolean(pts[i].on_site);
    if (onSite && runStart === null) {
      runStart = i;
    } else if (!onSite && runStart !== null) {
      const x1 = xAt(pts[runStart].distance_m);
      const x2 = xAt(pts[i - 1].distance_m);
      children.push(
        NK.svg("rect", {
          x: x1.toFixed(1),
          y: pad.top,
          width: Math.max(2, x2 - x1).toFixed(1),
          height: innerH,
          class: "on-site",
          "data-site": "",
        })
      );
      runStart = null;
    }
  }

  // Horizontal grid lines and y labels
  const yTicks = [rawMin, (rawMin + rawMax) / 2, rawMax];
  for (const t of yTicks) {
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
    const lbl = NK.svg("text", {
      x: pad.left - 8,
      y: (yPos + 4).toFixed(1),
      "text-anchor": "end",
      class: "axis-label",
    });
    lbl.textContent = Math.round(t) + " m";
    children.push(lbl);
  }

  // X-axis distance labels (start, middle, end)
  const xTicks = [minD, (minD + maxD) / 2, maxD];
  for (const d of xTicks) {
    const lbl = NK.svg("text", {
      x: xAt(d).toFixed(1),
      y: H - 12,
      "text-anchor": d === minD ? "start" : d === maxD ? "end" : "middle",
      class: "axis-label",
    });
    lbl.textContent = Math.round(d) + " m";
    children.push(lbl);
  }

  const oldPoints = pts.map((p) => xAt(p.distance_m).toFixed(1) + "," + yAt(p.old_m).toFixed(1)).join(" ");
  const newPoints = pts.map((p) => xAt(p.distance_m).toFixed(1) + "," + yAt(p.new_m).toFixed(1)).join(" ");

  children.push(
    NK.svg("polyline", {
      points: oldPoints,
      fill: "none",
      class: "line-old",
      "data-line": "old",
    }),
    NK.svg("polyline", {
      points: newPoints,
      fill: "none",
      class: "line-new",
      "data-line": "new",
    })
  );

  const svg = NK.svg(
    "svg",
    {
      viewBox: "0 0 " + W + " " + H,
      role: "img",
      "aria-label": "Height profile comparing 2011-15 map and laser pass on " + (pass.date || "unknown date") + ": " + changeText,
      class: "chart-svg",
    },
    children
  );

  const header = NK.el(
    "div",
    { class: "header" },
    NK.el("p", { class: "summary" }, changeText),
    pass.weak
      ? NK.el("span", { class: "weak" }, "Weak evidence (" + pass.points_on_site + " points on site)")
      : null
  );

  const meta = NK.el(
    "p",
    { class: "meta" },
    "Laser pass date: " + (pass.date || "Not recorded") +
      " · Points on site: " + (pass.points_on_site !== null && pass.points_on_site !== undefined ? pass.points_on_site : "Not recorded")
  );

  const legend = NK.el(
    "p",
    { class: "legend" },
    NK.el("span", { class: "swatch old-swatch", "aria-hidden": "true" }),
    " 2011-15 height map",
    NK.el("span", { class: "swatch new-swatch", "aria-hidden": "true" }),
    " Laser pass height",
    NK.el("span", { class: "swatch site-swatch", "aria-hidden": "true" }),
    " Inside site outline"
  );

  box.replaceChildren(header, meta, svg, legend);
};
