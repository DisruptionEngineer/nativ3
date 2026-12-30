"""
Nativ3 Qiskit integration
=========================

Read-only relay-role analysis for Qiskit DAGs.

``RelayAnalysisPass`` classifies each qubit as hub, spoke, relay, or virgin
using the syntactic target-then-control definition. It writes:

- ``nativ3_topology``  — TopologyAnalysis object
- ``nativ3_relays``    — set of relay qubit indices
- ``nativ3_isolated``  — legacy name; True when no relay roles were found
- ``nativ3_relay_free`` — same value under the clearer name
- ``nativ3_summary``   — human-readable summary

This is not a fault-isolation check and it is not a Qiskit preset-stage
plugin. Build a PassManager explicitly to use it::

    from qiskit.transpiler import PassManager
    from nativ3.transpiler import RelayAnalysisPass

    pm = PassManager([RelayAnalysisPass()])
    pm.run(qc)
    print(pm.property_set['nativ3_relays'])

The former ``RelayEliminationPass`` was removed in 0.4.0. It changed circuit
semantics and could put the replacement gate in the wrong place; it should not
be used as a transpiler optimization.
"""

from qiskit.dagcircuit import DAGCircuit
from qiskit.transpiler.basepasses import AnalysisPass

from .topology import GateRecord, NodeType, classify_circuit


class RelayAnalysisPass(AnalysisPass):
    """Annotate a DAG with a syntactic relay-role classification.

    Only ``cx`` gates are classified faithfully. CZ, CCX, and SWAP are
    recorded by an approximate decomposition; results for circuits containing
    those gates are preliminary (see LIMITATIONS.md in the repository).
    """

    def run(self, dag: DAGCircuit) -> None:
        gates = _extract_gates(dag)
        n_qubits = dag.num_qubits()
        analysis = classify_circuit(gates, n_qubits)

        relay_set = {
            q for q, info in analysis.qubits.items()
            if info.node_type == NodeType.RELAY
        }

        self.property_set['nativ3_topology'] = analysis
        self.property_set['nativ3_relays'] = relay_set
        self.property_set['nativ3_isolated'] = analysis.fully_isolated
        self.property_set['nativ3_relay_free'] = analysis.fully_isolated
        self.property_set['nativ3_summary'] = analysis.summary()


def _extract_gates(dag: DAGCircuit):
    """Extract GateRecord objects from a DAGCircuit.

    CX is the supported gate for relay-role classification. CZ is treated as
    directed here, which is known to be unsound (CZ is symmetric); CCX and
    SWAP use an approximate CNOT decomposition. See LIMITATIONS.md.
    """
    gates = []
    t = 0
    for node in dag.topological_op_nodes():
        if node.op.name in ('cx', 'CX', 'cnot'):
            ctrl = dag.find_bit(node.qargs[0]).index
            targ = dag.find_bit(node.qargs[1]).index
            gates.append(GateRecord(ctrl, targ, t, f"cx({ctrl},{targ})"))
            t += 1
        elif node.op.name == 'cz':
            q0 = dag.find_bit(node.qargs[0]).index
            q1 = dag.find_bit(node.qargs[1]).index
            gates.append(GateRecord(q0, q1, t, f"cz({q0},{q1})"))
            t += 1
        elif node.op.name == 'ccx':
            c1 = dag.find_bit(node.qargs[0]).index
            c2 = dag.find_bit(node.qargs[1]).index
            targ = dag.find_bit(node.qargs[2]).index
            gates.append(GateRecord(c1, targ, t, "ccx"))
            gates.append(GateRecord(c2, targ, t, "ccx"))
            t += 1
        elif node.op.name == 'swap':
            q0 = dag.find_bit(node.qargs[0]).index
            q1 = dag.find_bit(node.qargs[1]).index
            gates.append(GateRecord(q0, q1, t, "swap-1"))
            gates.append(GateRecord(q1, q0, t + 1, "swap-2"))
            gates.append(GateRecord(q0, q1, t + 2, "swap-3"))
            t += 3
    return gates
