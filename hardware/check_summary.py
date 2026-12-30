#!/usr/bin/env python3
"""Recompute the arithmetic in hardware/hw_results_v2.json.

This checks the deposited summary only. The repository does not contain the
raw counts or the circuit/submission code that produced f_hw.
"""
from __future__ import annotations

import json
import math
from pathlib import Path


def main() -> int:
    path = Path(__file__).with_name("hw_results_v2.json")
    payload = json.loads(path.read_text())
    results = sorted(payload["results"], key=lambda row: row["alpha_deg"])

    if len(results) != payload["summary"]["n_points"]:
        raise SystemExit("n_points does not match the number of result rows")

    deltas = [row["delta"] for row in results]
    if any(abs(row["delta"] - (row["f_hw"] - row["f_theory"])) > 1e-12 for row in results):
        raise SystemExit("delta is not f_hw - f_theory for every row")

    n_match_abs = sum(abs(delta) <= 0.15 for delta in deltas)
    mean_abs = sum(abs(delta) for delta in deltas) / len(deltas)
    rms = math.sqrt(sum(delta * delta for delta in deltas) / len(deltas))
    monotonic = all(results[i]["f_hw"] >= results[i + 1]["f_hw"] for i in range(len(results) - 1))

    finite = [row for row in results if row["f_theory"] > 0.01]
    n_match_rel = sum(abs(row["delta"]) / row["f_theory"] <= 0.15 for row in finite)

    print(f"file: {path}")
    print(f"backend: {payload['backend']}  job_id: {payload['job_id']}  shots: {payload['shots']}")
    print(f"points: {len(results)}")
    print(f"recorded n_match_15pct: {payload['summary']['n_match_15pct']}")
    print(f"recomputed |delta| <= 0.15: {n_match_abs}/{len(results)}")
    print(f"recomputed relative error <= 15% (f_theory > 0.01): {n_match_rel}/{len(finite)}")
    print(f"mean |delta|: {mean_abs:.6f} (recorded {payload['summary']['mean_abs_delta']:.6f})")
    print(f"rms delta: {rms:.6f} (recorded {payload['summary']['rms_delta']:.6f})")
    print(f"monotonic in alpha: {monotonic}")
    print("note: this file is a deposited summary; raw counts are not in this repository")
    print("note: agreement is absolute, not relative; see VERIFICATION.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
