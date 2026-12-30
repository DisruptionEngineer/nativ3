# Nativ3

**Relay-role analysis for CNOT circuits.**

Nativ3 classifies each qubit by its role in a directed CNOT timeline:

| Type | Role | Relay bit |
|------|------|-----------|
| Hub (H) | control-only | 0 |
| Spoke (S) | target-only | 0 |
| Relay (R) | target, then a later control | 1 |
| Virgin | unused | 0 |

The relay bit is a syntactic definition over the CNOT gate order. It is **not**
a fault-isolation guarantee, and a zero relay count does not mean a circuit is
protected from errors. See the repository-level
[LIMITATIONS.md](https://github.com/DisruptionEngineer/nativ3/blob/main/LIMITATIONS.md) before using these results.

## Install

The 0.3.0 PyPI release was incomplete. Install from this repository until
0.4.0 is published:

```bash
git clone https://github.com/DisruptionEngineer/nativ3.git
cd nativ3
python -m venv .venv
source .venv/bin/activate
pip install -e "./nativ3-compiler[dev]"   # qiskit is optional; [dev] includes it
```

Core analysis needs only NumPy. Qiskit is needed for circuit construction,
simulation, and the analysis pass.

## Quick start

```python
from nativ3 import star, chain, dual_hub, compile

# Build a star: hub 0 controls spokes 1, 2, 3 (no relay roles)
result = compile(star(hub=0, spokes=[1, 2, 3]))
print(result.report())

# A chain has relay roles on its intermediate qubits
result = compile(chain([0, 1, 2, 3]))
print(result.report())

# A dual-hub pattern also has no relay roles
result = compile(dual_hub(hubs=[0, 4], spokes=[1, 2, 3]))
print(result.report())
```

`report()` prints a syntactic relay-role report. “Relay-free” is not an
error-correction result.

## Scan an existing circuit

```python
from nativ3 import scan_gates, scan_qasm

result = scan_gates([(0, 1), (1, 2), (2, 3)])
print(result.report())
print(result.report_compact())

result = scan_qasm("""
    OPENQASM 2.0;
    include "qelib1.inc";
    qreg q[4];
    h q[0];
    cx q[0], q[1];
    cx q[1], q[2];
    cx q[2], q[3];
""")
print(result.report_compact())
```

`scan_circuit(qc)` accepts a Qiskit `QuantumCircuit` when Qiskit is installed.
`scan_qasm` supports a small OpenQASM 2.0 subset (`qreg`, `h`, `cx`).
Classification of CZ/CCX/SWAP is approximate; see LIMITATIONS.md.

## Qiskit analysis pass

```python
from qiskit import QuantumCircuit
from qiskit.transpiler import PassManager
from nativ3.transpiler import RelayAnalysisPass

qc = QuantumCircuit(4)
qc.h(0)
qc.cx(0, 1)
qc.cx(1, 2)
qc.cx(2, 3)

pm = PassManager([RelayAnalysisPass()])
pm.run(qc)

print(pm.property_set['nativ3_relays'])       # {1, 2}
print(pm.property_set['nativ3_relay_free'])   # False
print(pm.property_set['nativ3_summary'])      # human-readable report
```

`RelayAnalysisPass` is read-only and must be added to a `PassManager`
explicitly. It is not a Qiskit stage plugin and is not auto-registered.

The old `RelayEliminationPass` was removed in 0.4.0. It changed circuit
semantics, appended the replacement gate out of order, and could report a
relay-free circuit afterward. Do not use an old copy of it as an optimizer.

## Tradeoff calculation

```python
from nativ3 import chain, analyze_tradeoff

tradeoff = analyze_tradeoff(chain([0, 1, 2, 3]), alpha=0.3)
print(tradeoff['recommendation'])
```

This compares a chain with a candidate star wiring for the specific state
family used in the `cos⁴(α)` calculation. It is **not** a semantics-preserving
rewrite, and the overlap is not a general fidelity guarantee. The scanner's
`opportunities` have the same status: candidate rewrites, not optimizations.

## Command line

```bash
nativ3 star 0 1,2,3                    # star with hub=q0
nativ3 chain 0,1,2,3                   # chain (shows relay roles)
nativ3 dual_hub 0,4 1,2,3              # dual-hub
nativ3 tradeoff 0,1,2,3 --alpha 0.5    # candidate chain→star comparison
nativ3 compare 0,1,2                   # compare star vs chain states
nativ3 scan --gates 0:1,1:2,2:3        # scan a gate list
nativ3 scan circuit.qasm               # scan a QASM file
```

## What is verified

- The unit tests under `tests/` cover classification, the scanner, the
  analysis pass, circuit construction, and the narrow `cos⁴(α)` identity for
  its stated state family.
- The repository-level [VERIFICATION.md](https://github.com/DisruptionEngineer/nativ3/blob/main/VERIFICATION.md) records the exact
  current counts, the fixed T19 verification sampling, and the claims that are
  **not** reproduced here.

## License

MIT. See [LICENSE](https://github.com/DisruptionEngineer/nativ3/blob/main/LICENSE).
