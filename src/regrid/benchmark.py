"""Reproducible synthetic benchmark; no external images or live credentials."""
import argparse
import json
import random
import time
import cv2
import numpy as np
import qrcode
from .core import decode, restore


def cases(count: int, seed: int):
    rng = random.Random(seed)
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


def run(count: int, seed: int, decoder: str):
    groups = {}
    for expected, kind, image in cases(count, seed):
        row = groups.setdefault(kind, dict(total=0, baseline=0, restored=0, wrong=0, ms=0.0))
        base = decode(image, decoder)
        start = time.perf_counter()
        result = restore(image, decoder)
        row['ms'] += (time.perf_counter() - start) * 1000
        row['total'] += 1
        row['baseline'] += base == expected
        row['restored'] += result.payload == expected
        row['wrong'] += result.payload is not None and result.payload != expected
    for row in groups.values():
        row['mean_ms'] = round(row.pop('ms') / row['total'], 2)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=20)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--decoder', choices=['opencv', 'zxing'], default='opencv')
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count must be positive')
    print(json.dumps(run(args.count, args.seed, args.decoder), indent=2))


if __name__ == '__main__':
    main()
