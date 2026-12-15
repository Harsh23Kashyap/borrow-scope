# Borrow Scope

A work in progress on the boundary between checked Rust clients and trusted library contracts, informed by **Flux: Liquid Types for Rust** (Lehmann, Geller, Vazou and Jhala, PLDI 2023, [paper](https://doi.org/10.1145/3591283)).

## Current state

The main paper and 49-page technical appendix have been read. The first frozen study is complete. All 15 unmodified benchmark attempts returned zero. Flux rejected three authored invalid client indices; six accepted computation or trusted-body changes each produced bounded counterexamples. The exact independent checker validates **all 35,016 saved outcomes and 27 verifier receipts**, locally and in [cloud validation49627186194](https://github.com/Harsh23Kashyap/borrow-scope/actions/runs/49627186194).

Read [the findings and limits](FINDINGS.md), [frozen protocol](PROTOCOL.md) and [complete saved evidence](results/first-study). These are authored, dependent cases on three algorithms. They distinguish a checked contract from intended computation and trusted implementation assumptions; they do not establish general verifier superiority or unsoundness. The interactive website is still being built.

The original science run49625457561 completed and uploaded its artifact, then failed while saving the validation report into a container-owned directory. A separate workflow checked that saved artifact successfully without repeating science. All 106 saved files match local evidence byte for byte. Both the earlier setup failure and report-write failure remain preserved in the amendment records.

The historical artifact source is pinned to [`9cc75d27121f8adecddebe7fd2410e63f845424d`](https://github.com/flux-rs/pldi23-artifact/tree/9cc75d27121f8adecddebe7fd2410e63f845424d). Its public linux/amd64 image is pinned by digest in the workflow. The image is third-party executable software; the workflow runs version/availability commands in a restricted disposable container without a mounted checkout, host credentials or network access. Pulling the public image still requires registry network access on the runner.

## Research boundaries

Flux checks refinement properties under Rust's ownership guarantees and the supplied contracts. A trusted implementation is an explicit assumption, not something its caller's verification proves. Bounds safety is also different from functional correctness. Future experiments must preserve these distinctions and report tool errors separately from rejected verification conditions.

Paper timings and published comparative claims are source results, not observations from this project. No source code, paper PDF or private project history is vendored here.

## Local application checks

`node --test tests/review.test.mjs` exercises16 authored evidence-review fixtures. These test the application logic; they are not study outcomes. The full interface is still being built.
