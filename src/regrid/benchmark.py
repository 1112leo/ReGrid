"""Reproducible synthetic benchmark; no external images or live credentials."""
import argparse
import json
import random
import time
import cv2
import numpy as np
import qrcode
from .core import PROFILES, decode, restore


def cases(count: int, seed: int, stress=False):
    rng = random.Random(seed)
    noise = np.random.default_rng(seed % 2**64)
    for _ in range(count):
        payload = f'REGRID-TEST-{rng.getrandbits(64):016x}'
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=5, border=4)
        qr.add_data(payload)
        qr.make(fit=True)
        image = np.asarray(qr.make_image().convert('L'))
        yield payload, 'clean', image
        for sigma in (1.0, 1.8, 2.5):
            yield payload, f'blur-{sigma}', cv2.GaussianBlur(image, (0, 0), sigma)
        yield payload, 'low-contrast', (image.astype(np.float32) * .25 + 95).astype(np.uint8)


        if stress:
            for sigma in (3.0, 3.5, 4.0):
                blurred = cv2.GaussianBlur(image, (0, 0), sigma)
                yield payload, f"blur-{sigma}", blurred
            mixed = cv2.GaussianBlur(image, (0, 0), 2.8) + noise.normal(0, 3, image.shape)
            yield payload, "blur-noise", np.clip(mixed, 0, 255).astype(np.uint8)


def run(count: int, seed: int, decoder: str, profile="wiener", stress=False):
    groups = {}
    for expected, kind, image in cases(count, seed, stress):
        row = groups.setdefault(kind, dict(total=0, baseline=0, restored=0, wrong=0,
                                           recovered=0, baseline_wrong=0, times=[]))
        base = decode(image, decoder)
        start = time.perf_counter()
        result = restore(image, decoder, profile=profile)
        row["times"].append((time.perf_counter() - start) * 1000)
        row["total"] += 1
        row["baseline"] += base == expected
        row["baseline_wrong"] += base is not None and base != expected
        row["restored"] += result.payload == expected
        row["recovered"] += base is None and result.payload == expected
        row["wrong"] += result.payload is not None and result.payload != expected
    for row in groups.values():
        times = row.pop("times")
        row["mean_ms"] = round(float(np.mean(times)), 2)
        row["p95_ms"] = round(float(np.percentile(times, 95)), 2)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=20)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--decoder', choices=['opencv', 'zxing'], default='opencv')
    parser.add_argument("--stress", action="store_true")
    parser.add_argument("--profile", choices=PROFILES, default="wiener")
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count must be positive')
    print(json.dumps(run(args.count, args.seed, args.decoder, args.profile, args.stress), indent=2))


if __name__ == '__main__':
    main()
