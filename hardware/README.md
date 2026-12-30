# Hardware summary

`hw_job_v2.json` and `hw_results_v2.json` are the deposited summary of an IBM
Kingston experiment: 13 relay angles, 26 star/chain circuits, 8192 shots per
circuit, with the recorded SamplerV2 readout mitigation.

Run the arithmetic check:

```bash
python hardware/check_summary.py
```

## What is not here

This directory does not contain the raw measurement counts, the circuit
definitions, the job-submission script, or the code that turned counts into
`f_hw`. It therefore cannot independently reproduce the hardware result. The
summary is a consistency check only.

The reported agreement is an absolute tolerance: 12/13 points have
`|f_hw - f_theory| <= 0.15`. At small theoretical values the relative error is
large (for example, 0.403 measured vs 0.250 predicted at 45°). Read this as a
trend check, not a precision test of the theory.

See `../VERIFICATION.md` and `../LIMITATIONS.md`.
