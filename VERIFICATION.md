# Verification status

Recorded 2026-12-29 against commit on `main` after the claim reset. These are
the results that can be reproduced from this repository.

## Commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e "./nativ3-compiler[dev]"

python -m pytest nativ3-compiler/tests -q
python nativ3-verify-suite.py
python hardware/check_summary.py
```

## Unit tests

`31 passed` (31 tests: classification, scanner, Qiskit analysis pass, circuit
construction, the narrow `cos⁴(α)` identity, and removal of the unsafe rewrite
pass).

With Python 3.9 and only the core dependencies (no Qiskit): `22 passed,
9 skipped` (the skipped tests require Qiskit; CI runs this job too). The
published `[dev]` extra currently needs Qiskit 2.x, which requires Python
>=3.10; the core package still supports Python 3.9.

## Transfer-matrix verification suite

Current result: **16,487/16,487 checks pass** (T16–T19b, stochastic, reverse).

For reference, the suite in the repository before this change reported
**16,585/16,729**, with T19 and T19b failing at 236/308 each. The T19 tests were
sampling arbitrary real matrices, while `find_projector()` and the theorem’s
“relay is an eigenvector” statement in this form use the real part of U.
The test now draws real 2×2 orthogonal gates (via a fixed-seed QR
decomposition), the domain in which the routine is defined. It is **not** a
verification of the statement for general complex controlled-unitary gates.
The test counts are data-dependent because angles with no projector are
skipped; the run is deterministic with `np.random.seed(42)`.

The `T16` block (15,000 checks) independently compares the transfer-matrix
prediction with direct statevector simulation for eight controlled-unitary
gates, chain lengths 1–6, and random angles.

## Hardware summary arithmetic

`python hardware/check_summary.py` reports:

- 13 points, IBM Kingston, 8192 shots, job id `d74jgl0qhmps73b46jo0`
- recorded `n_match_15pct = 12`; recomputed `|f_hw − f_theory| <= 0.15`: 12/13
- relative error <= 15% for points with `f_theory > 0.01`: 4/10
- mean absolute delta 0.084711; RMS delta 0.094316; monotonic: True

This is a check of the deposited summary’s arithmetic. The repository does
not contain raw measurement counts, circuit definitions, submission code, or
the analysis that produced `f_hw`, so the hardware result is not independently
reproduced here. The 12/13 agreement is absolute; it is not a 15% relative
agreement.

## Not reproduced here

- **“43,000+ tests, zero failures”** (v19 abstract). This repository contains
  31 unit tests and the 16,487-check verify suite. No 43k-test harness exists
  in the repository.
- **“35% improvement over SWAP-count heuristics”** (v19 §9). No benchmark
  script, circuit set, calibration data, or result artifact for this claim is
  in the repository.
- **Fault isolation / “no error correction needed”**. Not a theorem in v19;
  removed from the README and site. See `LIMITATIONS.md`.
- **Proofs for the 25 theorem statements.** The v19 PDF is six pages with no
  proofs and non-contiguous theorem numbering. It is a preprint, not peer
  reviewed.

## What changed in the verification suite

The only mathematical test change is T19/T19b sampling (arbitrary real
matrices → real orthogonal gates). The denominator changed because the suite
skips sampled gates with no projector angle. No other checks were removed or
weakened. The full diff is in git history.
