"""Baseline restoration for authorized, naturally degraded QR images."""
from dataclasses import dataclass
import cv2
import numpy as np

from .optics import richardson_lucy, wiener

PROFILES = ("basic", "wiener", "rl")


@dataclass(frozen=True)
class Result:
    payload: str | None
    stage: str
    decoder: str


def decode(image: np.ndarray, decoder: str = 'opencv') -> str | None:
    if decoder == 'opencv':
        value, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
        return value or None
    if decoder == 'zxing':
        import zxingcpp
        results = zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.QRCode)
        return results[0].text if len(results) == 1 else None
    raise ValueError(f'Unknown decoder: {decoder}')


def candidates(gray, profile):
    yield "contrast", cv2.createCLAHE(2.0, (8, 8)).apply(gray)
    yield "otsu", cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    yield "sharpen", cv2.addWeighted(gray, 1.5, cv2.GaussianBlur(gray, (0, 0), 1), -0.5, 0)
    if profile == "basic" or gray.size > 2_000_000:
        return
    method = wiener if profile == "wiener" else richardson_lucy
    for sigma in (2.3, 3.0, 3.7):
        yield f"{profile}-{sigma}", method(gray, sigma)


def restore(image: np.ndarray, decoder: str = "opencv", *, profile="wiener") -> Result:
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    value = decode(image, decoder)
    if value is not None:
        return Result(value, "original", decoder)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
    for name, candidate in candidates(gray, profile):
        value = decode(candidate, decoder)
        if value is not None:
            return Result(value, name, decoder)
    return Result(None, "failed", decoder)
