"""
Nativ3 — relay-role analysis for CNOT circuits.
=================================================

Nativ3 labels qubits by their role in a directed CNOT timeline and studies a
transfer-matrix model for star-vs-chain control wiring.

The relay bit is a syntactic definition: r(q) = 1 iff q is a CNOT target at
some time and a CNOT control at a later time. A zero relay count does NOT
mean that a circuit is protected from errors. See the repository's
LIMITATIONS.md before using these results.

Usage:
    from nativ3 import star, chain, dual_hub, compile

    result = compile(star(hub=0, spokes=[1, 2, 3]))
    print(result.report())

    result = compile(chain([0, 1, 2, 3]))
    print(result.report())  # Shows relay-role warnings

    result = compile(dual_hub(hubs=[0, 4], spokes=[1, 2, 3]))
    print(result.report())

Paper (preprint): https://doi.org/10.5281/zenodo.19343091
"""

__version__ = "0.4.0"

from .topology import (
    star,
    chain,
    dual_hub,
    NodeType,
    CircuitPlan,
    TopologyAnalysis,
    QubitInfo,
    classify_circuit,
)

from .compiler import (
    compile,
    analyze_tradeoff,
    scan_relays,
    simulate,
    CompileResult,
)

from .scanner import (
    scan_circuit,
    scan_qasm,
    scan_gates,
    scan_with_costs,
    estimate_relay_loads,
    ScanResult,
)

__all__ = [
    'star', 'chain', 'dual_hub',
    'compile', 'analyze_tradeoff', 'scan_relays', 'simulate',
    'scan_circuit', 'scan_qasm', 'scan_gates',
    'scan_with_costs', 'estimate_relay_loads',
    'NodeType', 'CircuitPlan', 'TopologyAnalysis', 'QubitInfo',
    'CompileResult', 'ScanResult', 'classify_circuit',
]

# Conditionally export the read-only Qiskit analysis pass when Qiskit is
# installed. It is not a stage plugin and is not auto-registered.
try:
    from .transpiler import RelayAnalysisPass
    __all__ += ['RelayAnalysisPass']
except ImportError:
    pass
