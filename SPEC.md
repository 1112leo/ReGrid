# ReGrid — PoC specification

## Scope
Local CPU-first research on naturally degraded, authorized QR images. Use synthetic non-credential strings and reproducible corruption cases. No model training, network calls, deliberate-redaction recovery, or live authentication data in the benchmark.

## Milestones
- PoC-0: deterministic generator, OpenCV baseline, optional ZXing-C++ adapter, exact-payload scoring.
- PoC-1: compare conservative contrast, thresholding and sharpening for natural blur and poor illumination.
- PoC-2: authorized physical perspective and curved-surface cases, independently evaluated.
- Alpha: modular pipeline, explicit time and memory budgets, reproducible regression reports.

## Acceptance
The original image must remain unchanged. Already readable images return immediately. A failure returns no payload rather than guessing. Ground truth is used only by the evaluator, never by restoration. Report exact accuracy, wrong outputs, count and mean latency; add P95 and memory measurements before performance claims. Separate tuning and held-out seeds. Do not interpret a valid decode as proof of ground truth outside a controlled benchmark.

## Initial experiment
20 independent synthetic strings, five conditions each, seed 42, OpenCV. Baseline 67/100; restoration 78/100; wrong outputs 0/100. Moderate blur: 7/20 to 18/20. Strong blur: 0/20 for both. Two local tests passed. This is a small development-set result, not held-out validation. ZXing adapter not tested in the development runtime.
