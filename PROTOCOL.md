# Prospective study protocol

The exact settings and domains are in PROTOCOL.json; INPUT_FREEZE.json pins all12 case pairs. This protocol is committed before any scientific execution. The earlier availability-only run49622104281 ran no benchmark.

We run the historical7programs in both tools plus Flux RMat once, preserving diagnostics and return codes. Separately, three selected integer algorithms each receive an unchanged case and three authored changes: invalid client index, changed computation and an off-by-one trusted accessor body. All changes are exact, single-site edits checked before execution. They are deliberately constructed demonstrations, not naturally occurring bugs or independent samples.

For each of12 cases, Flux checks the source before any runtime observer is appended. The same code is then compiled with the historical nightly Rust compiler, ordinary Vec operations and overflow checks enabled. A runtime-only read-only observer exposes the actual backing vector to the sorting oracle, avoiding use of a potentially changed accessor to observe output. Each bounded input is saved, including successes and panics. Independent Python definitions check all35,016 outcomes and domain completeness.

Report acceptance, rejection, tool error and timeout separately; inspect diagnostics before attributing a nonzero exit to verification. A bounded counterexample establishes that input's behavior, not general completeness. Trusted-body drift is an assumption change, not an unsoundness claim about Flux. Changed computations can remain within a bounds-only contract. The strongest ordinary controls are direct process-status handling and the same-cost bounded tests; the proposed review application combines this evidence and does not claim to outperform either.

No WaVe run, modern-tool comparison, statistical population inference or paper timing reproduction is included. Prusti baselines give runtime context, not a paired mutation comparison or an expressiveness-matched superiority claim. All first failures are retained. Any repair is a separately recorded amendment and execution.
