const HASH = /^[a-f0-9]{64}$/;
const STATUSES = new Set([
  "accepted",
  "rejected",
  "tool_error",
  "timeout",
  "not_run",
]);

export function reviewReceipt(input) {
  if (
    !input ||
    typeof input !== "object" ||
    Array.isArray(input) ||
    input.schema !== 1
  ) {
    throw new Error("Use a version 1 review receipt.");
  }
  if (!["bounds", "functional"].includes(input.claim))
    throw new Error("Choose a bounds or functional claim.");
  const { verifier, current, tests } = input;
  if (!verifier || !STATUSES.has(verifier.status))
    throw new Error("Choose a recorded verifier status.");
  for (const [name, value] of Object.entries({
    checked_client: verifier.checked_client_sha256,
    checked_wrapper: verifier.checked_wrapper_sha256,
    current_client: current?.client_sha256,
    current_wrapper: current?.wrapper_sha256,
  })) {
    if (typeof value !== "string" || !HASH.test(value))
      throw new Error(`${name}: enter a lowercase SHA-256 hash.`);
  }
  if (!tests || !["complete", "incomplete", "not_run"].includes(tests.status))
    throw new Error("Record whether bounded tests completed.");
  for (const field of ["total", "passed", "wrong", "panics"]) {
    if (!Number.isSafeInteger(tests[field]) || tests[field] < 0)
      throw new Error(`Tests ${field} must be a nonnegative integer.`);
  }
  if (tests.passed + tests.wrong + tests.panics !== tests.total)
    throw new Error("Test outcomes must add up to the recorded total.");
  if (tests.status === "complete" && tests.total === 0)
    throw new Error("Zero tests cannot be a complete bounded check.");
  if (tests.status === "not_run" && tests.total !== 0)
    throw new Error("A not-run check cannot contain outcomes.");
  if (
    typeof tests.domain !== "string" ||
    !tests.domain.trim() ||
    tests.domain.length > 1000
  )
    throw new Error(
      "Describe the bounded input domain in at most 1,000 characters.",
    );
  const findings = [];
  const clientChanged =
    verifier.checked_client_sha256 !== current.client_sha256;
  const wrapperChanged =
    verifier.checked_wrapper_sha256 !== current.wrapper_sha256;
  if (clientChanged)
    findings.push({
      kind: "client_changed",
      text: "The current client differs from the recorded verifier input. Check this revision again.",
    });
  if (wrapperChanged)
    findings.push({
      kind: "wrapper_changed",
      text: "The trusted wrapper body has changed. The recorded client check does not establish that the new body satisfies its contract.",
    });
  if (verifier.status !== "accepted")
    findings.push({
      kind: "not_accepted",
      text: `Recorded verifier status: ${verifier.status.replace("_", " ")}. There is no accepted check to reuse.`,
    });
  if (input.claim === "functional")
    findings.push({
      kind: "scope_review",
      text: "A functional claim needs a contract expressing the intended computation. Bounds checking alone is insufficient.",
    });
  if (tests.wrong + tests.panics > 0)
    findings.push({
      kind: "counterexample",
      text: `${tests.wrong} wrong outputs and ${tests.panics} panics were recorded in this bounded domain. Inspect the concrete inputs and the checked property.`,
    });
  if (tests.status !== "complete")
    findings.push({
      kind: "incomplete_tests",
      text: "The bounded execution check is incomplete or was not run.",
    });
  if (findings.length === 0)
    findings.push({
      kind: "within_recorded_scope",
      text: "No mismatch is visible in this receipt. This is a consistency check on supplied evidence, not an independent verification or a general proof.",
    });
  return {
    schema: 1,
    purpose: "contract and execution evidence review",
    findings,
    client_changed: clientChanged,
    trusted_wrapper_changed: wrapperChanged,
    supplied_verifier_status: verifier.status,
    bounded_outcomes: { ...tests },
    limits:
      "Hashes and outcomes are supplied by the reviewer. This tool does not run Flux, authenticate a receipt, prove trusted code, or turn finite tests into a general proof.",
  };
}
