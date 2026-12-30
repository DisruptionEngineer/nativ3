# Changelog

## 0.4.0 — 2026-12-29

### Changed

- Rebuilt the public package from the complete source tree. The 0.2.0 and
  0.3.0 PyPI wheels contained only `__init__.py` and `compiler.py`; 0.4.0
  includes the scanner, topology, transpiler, CLI, and tests.
- Withdrew the “fault isolation” and “no error correction needed” claims.
  Documentation now calls the classification **relay-role analysis** and
  points to `LIMITATIONS.md`.
- Removed `RelayEliminationPass` (it changed circuit semantics and could emit
  an invalid DAG) and the no-op `rewrite_relays` helper.
- Removed the non-functional Qiskit stage-plugin entry points. The read-only
  `RelayAnalysisPass` remains importable for manual `PassManager` use.
- Updated versions (`0.2.0`/`0.1.0` mismatch → `0.4.0`), repository URL, paper
  DOI, and metadata description.
- Rewrote the website copy to match the corrected claims and the current paper.

### Added

- Top-level README, LICENSE, LIMITATIONS, VERIFICATION, CHANGELOG.
- A checker for the deposited hardware summary.
- CI for the test suite, verification checks, and a built-wheel install smoke
  test.

### Verification

- Fixed the T19/T19b sampling in `nativ3-verify-suite.py` to draw real
  orthogonal gates, the domain of the current projector-angle routine.
- Results are recorded in `VERIFICATION.md`.
