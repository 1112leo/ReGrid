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

## Optical comparison after the initial experiment

The original seed 42 fixture was used for development. With the new environment the 100-image OpenCV result was 68 raw and 80 basic. ZXing-C++ read 100 raw. Compare profiles within the same run.

The stress suite uses fresh payloads (seed 20261227), level M, five pixels per module and a four-module border. The nine conditions are clean, six Gaussian sigmas (1, 1.8, 2.5, 3, 3.5, 4 pixels), reduced contrast and Gaussian blur (2.8 pixels) with additive noise (standard deviation 3 gray levels). Each row in stress.csv measures one group. Times cover restore including its original read, excluding data generation and the independent raw baseline. P95 uses NumPy linear interpolation. Wrong outputs are counted separately from misses. The evaluator checks exact ASCII text.

Both advanced profiles use the same three fixed sigma guesses (2.3, 3, 3.7 pixels) without access to the generator settings. Wiener uses noise regularization 0.001. Richardson–Lucy uses 24 iterations. Each candidate starts from the grayscale input. Stop at the first decode. Inputs above two million pixels use only basic processing to limit FFT memory. No calibration or confidence score is implied.

The independent scale script uses seed 271828, QR versions 4 and 7, all four correction levels and three module pitches. It generates 40 new payloads per pitch/blur pair. At sigma 0.7 times pitch the Wiener profile decoded 114/120 with ZXing, compared with 0 raw. At 0.9 times pitch both failed completely. Next investigate module pitch estimation and independent camera captures. Perspective and nonlinear distortion remain untested.
