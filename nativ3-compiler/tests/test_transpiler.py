"""
Tests for Nativ3 Qiskit Transpiler Plugin
==========================================
Tests RelayAnalysisPass as a standalone pass and within a PassManager
pipeline. The former semantics-changing RelayEliminationPass was removed.
"""

import pytest
import numpy as np

try:
    from qiskit import QuantumCircuit
    from qiskit.transpiler import PassManager
    from qiskit.quantum_info import Statevector
    HAS_QISKIT = True
except ImportError:
    HAS_QISKIT = False

pytestmark = pytest.mark.skipif(not HAS_QISKIT, reason="Qiskit not installed")


@pytest.fixture
def star_circuit():
    """Star topology: q0 controls q1, q2, q3. No relays."""
    qc = QuantumCircuit(4)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.cx(0, 3)
    return qc


@pytest.fixture
def chain_circuit():
    """Chain topology: q0→q1→q2→q3. q1, q2 are relays."""
    qc = QuantumCircuit(4)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)
    qc.cx(2, 3)
    return qc


@pytest.fixture
def ghz_circuit():
    """Standard GHZ-4 circuit (chain pattern)."""
    qc = QuantumCircuit(4)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)
    qc.cx(2, 3)
    return qc


class TestRelayAnalysisPass:
    """Test the analysis pass annotates property_set correctly."""

    def test_star_no_relays(self, star_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        pm = PassManager([RelayAnalysisPass()])
        pm.run(star_circuit)
        props = pm.property_set
        assert props['nativ3_isolated'] is True
        assert props['nativ3_relay_free'] is True
        assert props['nativ3_relays'] == set()
        assert props['nativ3_topology'].n_relays == 0

    def test_chain_has_relays(self, chain_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        pm = PassManager([RelayAnalysisPass()])
        pm.run(chain_circuit)
        props = pm.property_set
        assert props['nativ3_isolated'] is False
        assert props['nativ3_relay_free'] is False
        assert props['nativ3_relays'] == {1, 2}
        assert props['nativ3_topology'].n_relays == 2

    def test_summary_string(self, chain_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        pm = PassManager([RelayAnalysisPass()])
        pm.run(chain_circuit)
        summary = pm.property_set['nativ3_summary']
        assert 'relay' in summary.lower() or 'RELAY' in summary

    def test_analysis_doesnt_modify_circuit(self, chain_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        original_ops = chain_circuit.count_ops()
        pm = PassManager([RelayAnalysisPass()])
        result = pm.run(chain_circuit)
        assert result.count_ops() == original_ops

    def test_empty_circuit(self):
        from nativ3.transpiler import RelayAnalysisPass
        qc = QuantumCircuit(3)
        pm = PassManager([RelayAnalysisPass()])
        pm.run(qc)
        assert pm.property_set['nativ3_isolated'] is True
        assert pm.property_set['nativ3_relays'] == set()

    def test_single_cx(self):
        from nativ3.transpiler import RelayAnalysisPass
        qc = QuantumCircuit(2)
        qc.cx(0, 1)
        pm = PassManager([RelayAnalysisPass()])
        pm.run(qc)
        assert pm.property_set['nativ3_isolated'] is True
        assert pm.property_set['nativ3_relays'] == set()


def test_relay_elimination_pass_removed():
    """The unsafe semantics-changing rewrite pass must not be exported."""
    import nativ3.transpiler as transpiler
    import nativ3

    assert not hasattr(transpiler, "RelayEliminationPass")
    assert not hasattr(nativ3, "RelayEliminationPass")


class TestPipeline:
    """Test analysis-only PassManager use."""

    def test_passmanager_pipeline(self, chain_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        pm = PassManager([RelayAnalysisPass()])
        result = pm.run(chain_circuit)
        assert isinstance(result, QuantumCircuit)
        assert result.num_qubits == 4
        assert result.count_ops() == chain_circuit.count_ops()

    def test_analysis_only_pipeline(self, ghz_circuit):
        from nativ3.transpiler import RelayAnalysisPass
        pm = PassManager([RelayAnalysisPass()])
        result = pm.run(ghz_circuit)
        assert pm.property_set['nativ3_relays'] == {1, 2}
        assert isinstance(result, QuantumCircuit)
