# Borrow Scope

A work in progress on the boundary between checked Rust clients and trusted library contracts, informed by **Flux: Liquid Types for Rust** (Lehmann, Geller, Vazou and Jhala, PLDI 2023, [paper](https://doi.org/10.1145/3591283)).

## Current state

The main paper and 49-page technical appendix have been read. The pinned historical runtime passed all eight availability checks in [run49622104281](https://github.com/Harsh23Kashyap/borrow-scope/actions/runs/49622104281). A study is frozen at33dd7c0 and is executing in [run49625457561](https://github.com/Harsh23Kashyap/borrow-scope/actions/runs/49625457561). **No completed benchmark results, improvement claim or live website is available yet.** Availability establishes tool availability only. The first study attempt stopped before any verifier ran; its log and the workflow-only ownership repair are retained in AMENDMENT_1.json.

The historical artifact source is pinned to [`9cc75d27121f8adecddebe7fd2410e63f845424d`](https://github.com/flux-rs/pldi23-artifact/tree/9cc75d27121f8adecddebe7fd2410e63f845424d). Its public linux/amd64 image is pinned by digest in the workflow. The image is third-party executable software; the workflow runs version/availability commands in a restricted disposable container without a mounted checkout, host credentials or network access. Pulling the public image still requires registry network access on the runner.

## Research boundaries

Flux checks refinement properties under Rust's ownership guarantees and the supplied contracts. A trusted implementation is an explicit assumption, not something its caller's verification proves. Bounds safety is also different from functional correctness. Future experiments must preserve these distinctions and report tool errors separately from rejected verification conditions.

Paper timings and published comparative claims are source results, not observations from this project. No source code, paper PDF or private project history is vendored here.

## Local application checks

`node --test tests/review.test.mjs` exercises16 authored evidence-review fixtures. These test the application logic; they are not study outcomes. The full interface is still being built.
