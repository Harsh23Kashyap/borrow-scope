# First frozen study findings

All15 unmodified benchmark attempts returned0: the seven released programs in Flux and Prusti, plus Flux RMat. All12 authored Flux cases compiled and completed bounded execution. The independent, unmodified Python checker validates all35,016 saved Rust outcomes and all27 verifier process receipts.

Flux rejects allthree authored invalid client-index changes with an explicit precondition diagnostic. It accepts the three unchanged cases, allthree computation changes and allthree trusted-accessor body changes. The six accepted changed cases each have bounded counterexamples. This demonstrates different scopes of evidence: bounds-only contracts do not specify the intended computation, and checked clients rely on their trusted wrapper contracts. It is not an unsoundness finding or a general improvement claim.

| Algorithm / change | Verifier | Bounded inputs | Correct | Wrong output | Panic |
|---|---|---:|---:|---:|---:|
| Binary search / unchanged | Accepted |280|280|0|0|
| Binary search / invalid client index | Rejected |280|5|0|275|
| Binary search / changed computation | Accepted |280|175|105|0|
| Binary search / changed trusted accessor | Accepted |280|139|52|89|
| Dot product / unchanged | Accepted |7381|7381|0|0|
| Dot product / invalid client index | Rejected |7381|1|0|7380|
| Dot product / changed computation | Accepted |7381|1305|6076|0|
| Dot product / changed trusted accessor | Accepted |7381|1|0|7380|
| Heapsort / unchanged | Accepted |1093|1093|0|0|
| Heapsort / invalid client index | Rejected |1093|4|0|1089|
| Heapsort / omitted swap | Accepted |1093|19|1074|0|
| Heapsort / changed trusted accessor | Accepted |1093|4|0|1089|

The cases are authored and dependent, with domains frozen before execution. Binary search uses sorted arrays only, dot product equal-length pairs only, and sorting compares the backing vector to an independent sorted sequence. Test inputs are small integers. No population estimate, confidence interval, full functional proof, matched mutation comparison with Prusti, WaVe run or historical timing replication follows. Direct status handling and the same bounded tests are the strong ordinary controls; the application should organize this evidence without claiming to outperform them.

The original availability run49622104281 passed. The first study attempt49623941820 failed before execution because of temporary-directory ownership. The amended run49625457561 completed51 processes and uploaded the raw artifact, then failed when the independent checker attempted to save its report into a root-owned directory. All assertions had passed before that write. The exact original checker subsequently passes on the downloaded artifact locally. A separate saved-artifact validation workflow is being prepared; no benchmark has been rerun or tuned. Both original failures remain preserved.

## Current saved-artifact validation

Separate cloud validation run49627186194 succeeded using the exact original checker and input freeze. All106 saved files, including the independent report, match the locally checked files byte for byte. The original science was not rerun. Original setup and report-write failures remain retained. The website projects all 12 cases and 15 baselines from this complete checked evidence. It includes case comparisons, source-bound witnesses, a finite explanation and a local receipt-review/export workflow. The live application is available at https://harsh23kashyap.github.io/borrow-scope/ . Native checks covered all case verdict/count rows, receipt recovery, actual memo/static exports, source protection, style cancellation, light/dark themes and phone text scaling. Spoken VoiceOver, OS-level reduced-motion emulation and exhaustive editor/SVG checks remain unverified; performance-provider responses are recorded separately.
