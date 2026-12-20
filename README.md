# Gray-Code Amortized Specialization and the MAYO2 Forgery Cost Boundary

**Nikolas Sapalidis**  
Independent researcher, Greece  
20 December 2026

Preprint draft. Not peer reviewed.

## Abstract

The Round-3 MAYO2 parameter set has a disputed structural-forgery estimate. Ostuzzi reports 2^140.8 bit operations under a 16-bit GF(16) convention, while the MAYO team argues that charging 36 bit operations per GF(16) multiply-add and including per-guess specialization pushes the attack above the 2^143 target. We show that the specialization objection overcounts the cost of building the specialized quadratic maps. We give a Gray-code incremental specialization algorithm for quadratic maps over finite fields, prove its correctness, and verify it exhaustively on small GF(16) instances. With an optimal Gray ordering, the amortized specialization stage for the MAYO2 structural schedule is 2^141.37 under a conservative full-map accounting and 2^138.17 under a block-specific accounting. Adding these costs to the published 36-bit baseline gives 2^142.85 (full-map, omega=2.81) or 2^142.29 (block-specific, omega=2.81), both below 2^143. Under cubic matrix arithmetic (omega=3), the block-specific estimate is 2^142.99, still marginally below. The remaining boundary is the matrix multiplication exponent and the heuristic dimension model, not the per-guess specialization.


## Cost table

| Model | Specialization stage | Total |
|---|---:|---:|
| 16-bit, no specialization | -- | 2^140.78 |
| 16-bit, full-map Gray | 2^141.37 | 2^142.10 |
| 16-bit, block-specific Gray | 2^138.17 | 2^141.00 |
| 36-bit, omega=2.81, no specialization | -- | 2^142.21 |
| 36-bit, omega=2.81, full-map Gray | 2^141.37 | 2^142.85 |
| 36-bit, omega=2.81, block-specific Gray | 2^138.17 | 2^142.29 |
| 36-bit, omega=3, full-map Gray | 2^141.37 | 2^143.35 |
| 36-bit, omega=3, block-specific Gray | 2^138.17 | 2^142.99 |


## Files

- `paper/note.pdf`: six-page PDF note
- `paper/note.tex`: LaTeX source
- `code/gray_cost.py`: exact cost calculator
- `code/gray_prototype.py`: GF(16) incremental specialization and exhaustive 4096-assignment test
- `code/optimisation_gray.py`: patched public optimizer with the Gray specialization stage
- `results/optimizer_mayo2_round3.txt`: public optimizer output
- `results/optimizer_gray_output.txt`: full structural re-optimization with the Gray specialization stage
- `results/gray_cost_output.txt`, `results/gray_prototype_output.txt`: captured outputs

## Reproduce

```sh
python3 code/gray_cost.py
python3 code/gray_prototype.py
```

Expected prototype output:

```text
OK 4096 assignments
NESTED OK 500 steps
```

The optimizer output was produced with the public code of Ostuzzi ePrint 2026/2247 at commit `5529b8c5`, using CryptographicEstimators at commit `071cce7a`, with command:

```sh
python optimisation.py 86 64 16 5 --round3
```


## Scope

This is a cost-accounting result, not a full-scale forgery.
 It does not test the random-system heuristic or the dimension-bound equalities. It accepts the submission 36-bit convention for general GF(16) multiply-adds; Gray-code updates are XORs of four-bit words and are charged at four bit operations per word.

## AI disclosure

Prepared with AI assistance. The human author set the scope, checked the claims, and owns the final text. Numerical claims are checked by the public artifact.

## References

- M. Ostuzzi. Geometric Forgeries: Structural Cryptanalysis of MAYO. ePrint 2026/2247. https://eprint.iacr.org/2026/2247
- M. Ostuzzi. Pseudo-Oil Subspaces and the Geometry of Underdetermined MQ Problems. ePrint 2026/1122. https://eprint.iacr.org/2026/1122
- M.-J. O. Saarinen. MAYO-3: MAYO2 structural-forgery estimate depends on cost accounting. ngcc.dev, 2026-10-18. https://ngcc.dev/nist/reports/MAYO-3.html
- PQShield NIST Signatures Zoo: MAYO. https://pqshield.github.io/nist-sigs-zoo/schemes/mayo/
