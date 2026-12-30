# Scope and limitations

Nativ3 is a research preview. This file records the limits of what the
repository establishes so that the code, the website, and the paper do not
drift apart again.

## The relay bit is a syntactic role, not a fault-isolation result

`relay_bit(q) = 1` iff qubit `q` is the target of a CNOT at some time and a
control of a later CNOT. This is a definition over the directed CNOT timeline.
It ignores single-qubit gates, error type, initial state, readout, and the
details of the noise model.

A zero relay count is called **relay-free**, not fault-isolated. In particular:

- The scanner labels `H 0; CX 0→1; CX 0→2` relay-free. Yet with
  `|GHZ⟩=(|000⟩+|111⟩)/√2`, a Z error on spoke 1 gives
  `|000⟩−|111⟩ = Z₀Z₂|GHZ⟩`: the error is not confined to the spoke.
- A hub has relay bit 0 but an X error on it spreads to every spoke. The
  website’s older “SAFE” label was wrong on this point.
- The v19 paper contains no fault-isolation theorem and no TPCP noise-model
  statement. The earlier “arbitrary TPCP noise on spokes” language was not
  backed by a proof in that paper and has been removed.

If you want an error-correction claim, define the noise model and the notion
of protection first, then prove it. Do not use the relay count as a proxy.

## Gates outside CX are not modelled faithfully

`scan_circuit` records CZ/CCX/SWAP with an ad-hoc directed decomposition. CZ is
symmetric, yet `cz(0,1)` and `cz(1,0)` are treated as opposite directions; a
two-CZ sequence that is physically the identity can therefore report a relay.
CCX and SWAP are approximations as well. `scan_qasm` recognizes a small
OpenQASM 2.0 subset (qreg, h, cx). Treat results for anything other than CX-only
circuits as preliminary.

## No circuit rewriting is shipped

`RelayEliminationPass` was removed in 0.4.0. Its chain→star rewrite changes the
circuit unitary, put the replacement gate in the wrong place, and could report
zero relays afterward. `rewrite_relays` in `scanner.py` never performed a
rewrite and was also removed. The scanner’s “opportunities” are candidate
rewrites that change the output circuit; they are not optimizations.

## What the included verification does and does not cover

`nativ3-verify-suite.py` covers a subset of the transfer-matrix algebra
(T16–T19 in the paper’s numbering). It is not a proof, and it originally
failed T19/T19b because the test sampled matrices outside the domain of the
projector-angle routine. It now samples real orthogonal gates and states that
restriction explicitly. Complex controlled-unitary gates are not covered by
that check.

The paper’s “43,000+ tests, zero failures” figure cannot be reproduced from
this repository. The counts that can be reproduced are in
[VERIFICATION.md](VERIFICATION.md).

## Hardware data

`hardware/hw_results_v2.json` is a deposited summary of 13 CNOT relay-angle
points from IBM Kingston (8192 shots, readout-error mitigation as recorded).
The repository does not contain the raw counts, the circuit definitions, the
job submission code, or the analysis code that produced `f_hw`. The summary
shows a decreasing trend; it also has a clear systematic offset at small
theory values (for example, 0.403 measured vs 0.250 predicted at 45°). Treat it
as a consistency check of the shape, not as precision confirmation.

## Other unverified claims

- The “35% improvement over SWAP-count heuristics” compiler benchmark is not in
  this repository, and no benchmark code or result file was found.
- The paper is a preprint. v19 is six pages for 25 theorem statements, has no
  proofs, and several theorem numbers do not appear. It has not been peer
  reviewed.
- The deprecation of prior “fault isolation” wording is deliberate; earlier
  versions of the paper or website that used it should not be cited as
  established results.

See [VERIFICATION.md](VERIFICATION.md) for the commands and counts.
