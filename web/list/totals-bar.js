// F23: the three verdict totals as big numbers, "81 sites checked", and one bar split into three.
window.NK = window.NK || {};

NK.TOTALS_MEANING = {
  consistent: "Figures fit, and a satellite check agrees",
  inconsistent: "Official figures do not fit together",
  cannot_tell: "Not enough proof to say either way",
};

NK.totalsBar = function (box, totals) {
  const keys = ["consistent", "inconsistent", "cannot_tell"], all = totals.sites || 0;
  const share = (k) => (all ? (100 * totals[k]) / all : 0);
  box.replaceChildren(
    NK.el("p", { class: "checked" }, NK.el("strong", {}, String(all)), " sites checked"),
    NK.el("div", { class: "bar", role: "img", "aria-label": keys.map((k) => `${totals[k]} ${NK.VERDICTS[k].label}`).join(", ") },
      keys.map((k) => NK.el("span", { "data-part": k, class: NK.VERDICTS[k].css, style: `width:${share(k)}%` }))),
    NK.el("ul", { class: "numbers" }, keys.map((k) => NK.el("li", { "data-verdict": k, class: NK.VERDICTS[k].css },
      NK.el("b", {}, String(totals[k])), NK.verdict(k), NK.el("small", {}, NK.TOTALS_MEANING[k])))));
};
