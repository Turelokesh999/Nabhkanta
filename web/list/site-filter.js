// F22: search box, verdict list, state list, Clear, and "2 of 4 sites". Pure filtering in NK.filterSites.
window.NK = window.NK || {};

NK.filterSites = function (sites, filter) {
  const q = (filter.text || "").trim().toLowerCase();
  return sites.filter((s) => (!q || `${s.label} ${s.state}`.toLowerCase().includes(q) || (s.city ?? "").toLowerCase().includes(q))
    && (!filter.verdict || s.verdict === filter.verdict) && (!filter.state || s.state === filter.state));
};

NK.siteFilter = function (box, sites, onChange) {
  const option = (value, text) => NK.el("option", { value }, text);
  const field = (text, control, cls) => NK.el("label", { class: "field " + (cls || "") }, NK.el("span", {}, text), control);
  const text = NK.el("input", { name: "text", type: "search", placeholder: "City, site or state", autocomplete: "off" });
  const verdict = NK.el("select", { name: "verdict" }, option("", "All verdicts"),
    ["inconsistent", "cannot_tell", "consistent"].map((k) => option(k, `${NK.VERDICTS[k].symbol} ${NK.VERDICTS[k].label}`)));
  const state = NK.el("select", { name: "state" }, option("", "All states"), [...new Set(sites.map((s) => s.state))].sort().map((s) => option(s, s)));
  const clear = NK.el("button", { type: "button", class: "clear" }, "Clear");
  const count = NK.el("p", { class: "count", "aria-live": "polite" });

  const run = (tell) => {
    const found = NK.filterSites(sites, { text: text.value, verdict: verdict.value, state: state.value });
    count.replaceChildren(NK.el("strong", {}, String(found.length)), ` of ${sites.length} sites`);
    clear.disabled = !(text.value || verdict.value || state.value);
    if (tell) onChange(found);
  };
  text.addEventListener("input", () => run(true));
  verdict.addEventListener("change", () => run(true));
  state.addEventListener("change", () => run(true));
  clear.addEventListener("click", () => { text.value = verdict.value = state.value = ""; run(true); text.focus(); });

  box.replaceChildren(NK.el("div", { class: "bar" }, field("Search", text, "grow"), field("Verdict", verdict), field("State", state), clear), count);
  run(false);
};
