# Nativ3

**Relay-role analysis for CNOT circuits — a research prototype.**

Nativ3 labels qubits by their role in a directed CNOT timeline and studies a
transfer-matrix model (“topology cost”) for star-vs-chain control wiring.

> **Scope.** This is a research preview, not a fault-tolerance tool. The
> relay bit is a syntactic definition: `r(q)=1` iff qubit `q` is a CNOT
> target at some time and a CNOT control at a later time. A zero relay count
> does **not** mean that a circuit is protected from errors. The earlier
> “fault isolation / no error correction needed” wording has been withdrawn.
> See [LIMITATIONS.md](LIMITATIONS.md) and [VERIFICATION.md](VERIFICATION.md).

## What is here

- `nativ3-compiler/` — the Python package.
  - `scan_gates`, `scan_qasm`, `scan_circuit`: report target-then-control
    relay roles in a CNOT circuit.
  - `star`, `chain`, `dual_hub`, `compile`: build small Qiskit CNOT circuits
    for the three named wiring patterns.
  - `RelayAnalysisPass`: a read-only Qiskit analysis pass for explicit use in a
    `PassManager` (it is **not** auto-registered as a Qiskit stage plugin).
  - `nativ3`: a small command-line interface.
- `nativ3-ide/` — the Next.js demo behind
  <https://nativ3.shift8.space/>.
- `nativ3-verify-suite.py` — the verification checks that are in this repo.
- `hardware/` — the deposited IBM Kingston summary and a checker for it.
- Paper: <https://doi.org/10.5281/zenodo.19343091> (v19; a preprint, not peer
  reviewed).

## Install from source

The 0.3.0 PyPI wheel was incomplete (it contained only two modules). Install
from this repository until 0.4.0 is published:

```bash
git clone https://github.com/DisruptionEngineer/nativ3.git
cd nativ3
python -m venv .venv
source .venv/bin/activate
pip install -e "./nativ3-compiler[dev]"   # includes Qiskit for the tests
```

After release, `pip install nativ3` and `pip install nativ3[qiskit]` will also
work.

## Quick example

```python
from nativ3 import scan_gates, star, compile

print(scan_gates([(0, 1), (1, 2), (2, 3)]).report_compact())
print(compile(star(hub=0, spokes=[1, 2, 3])).report())
```

`scan_gates` returns a relay-role report, e.g. that q1 and q2 are target-then-
control relays in the 4-qubit chain. “Relay-free” means only that the
target-then-control predicate is false; it is not a fault-isolation result.

## Verify it yourself

```bash
python -m pytest nativ3-compiler/tests -q
python nativ3-verify-suite.py
python hardware/check_summary.py
# or: bash scripts/check.sh
```

The exact counts, the fixes that were needed to reproduce them, and the things
that are **not** verified here are recorded in [VERIFICATION.md](VERIFICATION.md).

## Claims that are not made

- No fault-isolation theorem and no “no error correction needed” claim.
- No equivalence or optimization claim for rewriting a chain to a star. The
  previous `RelayEliminationPass` was removed because it changed circuit
  semantics and could produce an invalid circuit.
- No public reproduction of the paper’s “43,000+ tests / zero failures”
  figure, its “35% improvement over SWAP-count” benchmark, or raw hardware
  counts. These are discussed in [VERIFICATION.md](VERIFICATION.md).

## CI

Run `bash scripts/check.sh` to run the same checks locally. A GitHub Actions
workflow template is in `ci/github-actions.yml`; copy it to
`.github/workflows/ci.yml` to enable it on pushes and pull requests.

## Repository layout

```text
nativ3-compiler/        Python package (version 0.4.0), tests, README
nativ3-ide/             Next.js demo site
nativ3-verify-suite.py  Verification checks for the transfer-matrix results
hardware/               Deposited IBM Kingston summary + checker
nativ3_compiler.py      Deprecated earlier compiler sketch (not packaged)
```

## License

MIT. See [LICENSE](LICENSE).
