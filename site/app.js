import { reviewReceipt } from "./review.mjs";
const $ = (id) => document.getElementById(id);
const familyNames = {
  bsearch: "Binary search",
  dotprod: "Dot product",
  heapsort: "Heapsort",
};
const domains = {
  bsearch: "Sorted arrays over {-1,0,1}, lengths 0–5; keys −2–2.",
  dotprod: "Equal-length array pairs over {-1,0,1}, lengths 0–4.",
  heapsort: "Arrays over {-1,0,1}, lengths 0–6.",
};
let data,
  selected,
  family = "bsearch",
  variant = "client_computation",
  undo = "",
  reviewed;
function cellRow(parent, values) {
  const tr = document.createElement("tr");
  for (const value of values) {
    const td = document.createElement("td");
    td.textContent = value;
    tr.append(td);
  }
  parent.append(tr);
}
function render() {
  selected = data.cases.find(
    (c) => c.family === family && c.variant === variant,
  );
  $("families")
    .querySelectorAll("button")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.family === family)),
    );
  $("variants").replaceChildren();
  for (const c of data.cases.filter((c) => c.family === family)) {
    const b = document.createElement("button");
    b.textContent = c.label;
    b.setAttribute("aria-pressed", String(c.variant === variant));
    b.addEventListener("click", () => {
      variant = c.variant;
      render();
    });
    $("variants").append(b);
  }
  $("change-title").textContent = familyNames[family] + " / " + selected.label;
  $("patch").textContent = selected.patch
    ? "- " + selected.patch[0] + "\n+ " + selected.patch[1]
    : "No source change. This is the released program.";
  $("property").textContent =
    "Checked scope: the supplied refinement contract and its trusted wrapper assumptions. The bounded oracle separately checks the intended computation.";
  $("verdict").textContent =
    "Verifier: " +
    selected.verifier_status +
    " · exit " +
    selected.verifier_exit;
  $("diagnostics").textContent =
    selected.diagnostics || "The verifier returned 0 without diagnostics.";
  const result = selected.bounded;
  $("outcome-title").textContent =
    result.passed.toLocaleString() +
    " / " +
    result.total.toLocaleString() +
    " correct";
  $("distribution").replaceChildren();
  for (const [key, cls] of [
    ["passed", "good"],
    ["wrong", "wrong"],
    ["panics", "panic"],
  ]) {
    const span = document.createElement("span");
    span.className = cls;
    span.style.width = (100 * result[key]) / result.total + "%";
    $("distribution").append(span);
  }
  $("distribution").setAttribute(
    "aria-label",
    `${result.passed} correct, ${result.wrong} wrong outputs, ${result.panics} panics, of ${result.total} inputs.`,
  );
  $("outcome-row").replaceChildren();
  cellRow($("outcome-row"), [
    result.total,
    result.passed,
    result.wrong,
    result.panics,
  ]);
  $("witness").textContent = result.examples.length
    ? JSON.stringify(result.examples[0], null, 2)
    : "No counterexample in this bounded domain. All saved inputs passed; this does not establish a general proof.";
  $("case-explanation").textContent =
    domains[family] +
    " " +
    (variant === "trusted_body"
      ? "The body of a trusted accessor changed. Client verification assumes that accessor’s contract."
      : variant === "client_computation"
        ? "The intended computation changed while the contract still describes bounds and types."
        : variant === "client_bounds"
          ? "The client asks for an index that its contract cannot justify."
          : "Unchanged control for the selected algorithm.");
}
async function load() {
  $("load-status").textContent = "Loading checked evidence…";
  $("retry").hidden = true;
  $("overview").hidden = true;
  try {
    const response = await fetch("study.json", { cache: "no-store" });
    if (!response.ok)
      throw new Error("Evidence request failed (" + response.status + ").");
    const bytes = await response.arrayBuffer();
    const hash = Array.from(
      new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
      (v) => v.toString(16).padStart(2, "0"),
    ).join("");
    if (hash !== document.querySelector("meta[name=study-sha256]").content)
      throw new Error("Evidence checksum does not match this release.");
    data = JSON.parse(new TextDecoder().decode(bytes));
    if (
      data.schema !== 1 ||
      data.cases.length !== 12 ||
      data.baselines.length !== 15
    )
      throw new Error("Unexpected evidence format.");
    render();
    $("all-cases").replaceChildren();
    for (const c of data.cases)
      cellRow($("all-cases"), [
        familyNames[c.family] + " / " + c.label,
        c.verifier_status,
        c.bounded.total,
        c.bounded.passed,
        c.bounded.wrong,
        c.bounded.panics,
      ]);
    $("baselines").replaceChildren();
    for (const b of data.baselines)
      cellRow($("baselines"), [b.tool, b.program, b.status]);
    $("overview").hidden = false;
    $("load-status").textContent =
      "Evidence checksum verified · 12 cases · 15 unmodified attempts.";
  } catch (error) {
    data = undefined;
    $("load-status").textContent =
      error.message + " No saved study results are displayed.";
    $("retry").hidden = false;
  }
}
$("retry").addEventListener("click", load);
$("families").addEventListener("click", (e) => {
  const b = e.target.closest("[data-family]");
  if (b && data) {
    family = b.dataset.family;
    render();
  }
});
$("theme").addEventListener("click", () =>
  document.body.classList.toggle("dark"),
);
$("use-receipt").addEventListener("click", () => {
  const c = selected;
  const t = c.bounded;
  const receipt = {
    schema: 1,
    claim: "functional",
    verifier: {
      status: c.verifier_status,
      checked_client_sha256: c.client_sha256,
      checked_wrapper_sha256: c.wrapper_sha256,
    },
    current: {
      client_sha256: c.client_sha256,
      wrapper_sha256: c.wrapper_sha256,
    },
    tests: {
      status: "complete",
      total: t.total,
      passed: t.passed,
      wrong: t.wrong,
      panics: t.panics,
      domain: domains[c.family],
    },
  };
  $("receipt").value = JSON.stringify(receipt, null, 2);
  $("review").scrollIntoView({
    behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "instant"
      : "smooth",
  });
  $("receipt").focus();
  $("review-status").textContent =
    "Loaded the selected saved case. Review it or edit its current hashes.";
  reviewed = undefined;
  $("export").disabled = true;
});
$("receipt").addEventListener("input", () => {
  reviewed = undefined;
  $("export").disabled = true;
  $("review-status").textContent = "Input changed. Run the review again.";
});
$("review-button").addEventListener("click", () => {
  reviewed = undefined;
  $("export").disabled = true;
  $("review-findings").replaceChildren();
  try {
    const input = JSON.parse($("receipt").value);
    reviewed = reviewReceipt(input);
    for (const item of reviewed.findings) {
      const li = document.createElement("li");
      li.textContent = item.text;
      $("review-findings").append(li);
    }
    $("export").disabled = false;
    $("review-status").textContent =
      "Review complete. Check the scope and evidence below.";
  } catch (error) {
    $("review-status").textContent = "Cannot review: " + error.message;
    const li = document.createElement("li");
    li.textContent =
      "Correct the input and try again. The previous review is cleared.";
    $("review-findings").append(li);
  }
});
$("clear").addEventListener("click", () => {
  undo = $("receipt").value;
  $("receipt").value = "";
  $("undo").disabled = !undo;
  reviewed = undefined;
  $("export").disabled = true;
  $("review-status").textContent = "Input cleared. Undo is available.";
});
$("undo").addEventListener("click", () => {
  $("receipt").value = undo;
  undo = "";
  $("undo").disabled = true;
  $("review-status").textContent = "Input restored. Run the review again.";
});
$("export").addEventListener("click", () => {
  if (!reviewed) return;
  const memo = {
    ...reviewed,
    note: $("note").value,
    source: "Borrow Scope local receipt review",
  };
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(memo, null, 2)], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "borrow-scope-review.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  $("review-status").textContent =
    "Review memo exported. No data was uploaded.";
});
let phase = 0,
  timer;
const captions = [
  "Client: obligations are checked against the supplied contract.",
  "Contract: this is the boundary of the recorded check.",
  "Trusted body: its implementation is an assumption; inspect its contract and concrete execution evidence.",
];
function stop() {
  clearTimeout(timer);
  timer = undefined;
  $("stop").disabled = true;
}
function step() {
  phase = (phase + 1) % 3;
  $("proof-dot").setAttribute("cx", [90, 255, 385][phase]);
  $("proof-dot").style.fill = phase === 2 ? "var(--amber)" : "var(--blue)";
  $("motion-caption").textContent = captions[phase];
}
$("step").addEventListener("click", () => {
  stop();
  step();
});
$("stop").addEventListener("click", stop);
$("trace").addEventListener("click", () => {
  stop();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    step();
    return;
  }
  phase = 2;
  let count = 0;
  $("stop").disabled = false;
  function tick() {
    step();
    if (++count < 3) timer = setTimeout(tick, 650);
    else stop();
  }
  tick();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stop();
}).observe(document.querySelector(".boundary"));
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", stop);
load();
await import("./presentation.js");
