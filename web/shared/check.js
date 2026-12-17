// Tiny test runner for the *.test.html pages. P4 owns this file. Do not edit it.
(function () {
  let passed = 0, failed = 0;
  const list = document.createElement("ol"), title = document.createElement("p"), area = document.createElement("div");
  title.id = "result"; title.className = "lead";
  area.style.cssText = "position:absolute;left:-9999px;width:600px"; // off screen, but still measurable
  document.getElementById("tests").append(title, list);
  document.body.append(area);

  // A fresh empty box for one test
  NK.box = () => area.appendChild(document.createElement("div"));
  NK.type = (input, value) => { input.value = value; input.dispatchEvent(new Event("input", { bubbles: true })); input.dispatchEvent(new Event("change", { bubbles: true })); };
  // Same list in the same order?
  NK.same = (got, want) => JSON.stringify(got) === JSON.stringify(want) || "got " + JSON.stringify(got) + ", wanted " + JSON.stringify(want);

  // fn returns true for a pass, or anything else (such as a message) for a fail
  NK.check = function (name, fn) {
    let result;
    try { result = fn(); } catch (e) { result = e.name + ": " + e.message; }
    const ok = result === true, row = document.createElement("li");
    ok ? passed++ : failed++;
    row.textContent = (ok ? "PASS  " : "FAIL  ") + name + (ok || !result ? "" : "  →  " + result);
    row.style.color = ok ? "var(--consistent)" : "var(--inconsistent)";
    list.append(row);
    title.textContent = failed ? failed + " failing, " + passed + " passing" : "All " + passed + " checks pass";
  };
})();
