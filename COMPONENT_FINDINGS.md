# Timing-harness component result

The original timing function prints a success tick for both authored child processes, including the one that exits7. A direct process-status check records0 and7 respectively. This confirms that the tick reports completion of the timing loop rather than successful verification.

Protocol and probe were committed at9988783 before execution. The probe extracts exactly the reviewed `mean` and `timeit` AST nodes from the pinned artifact and leaves them unmodified. It does not import or execute the module's benchmark driver. The input source SHA-256 is99cc47cb2f69570f16155763dcc07ffb6b568b7a88e44cb43212020775aed12a. Full first observations are in results/timing-component-first/receipt.json.

These are two authored process fixtures. They do not show that any paper benchmark failed or that its reported timing is incorrect. Direct exit-status handling is the strong ordinary control. Elapsed times here are incidental local process-start costs, with no speedup claim.

The prospective verifier study remains a separate run; no partial verifier outcomes were inspected to design or tune this probe. Its application should preserve diagnostics and distinguish accepted verification, rejected conditions, tool errors and timeouts rather than using a timing tick as the status.
