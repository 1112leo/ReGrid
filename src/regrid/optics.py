"""Gaussian blur hypotheses in input pixels, for grayscale uint8 arrays."""
import cv2
import numpy as np


def _byte(image):
    return np.rint(np.clip(image, 0, 255)).astype(np.uint8)


def wiener(gray, sigma, noise=0.001):
    """Regularized inverse with a reflected margin to reduce FFT wraparound."""
    pad = int(np.ceil(6 * sigma))
    image = np.pad(gray.astype(np.float32), pad, mode="reflect")
    h, w = image.shape
    f2 = np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w) ** 2
    transfer = np.exp(-2 * np.pi**2 * sigma**2 * f2)
    gain = transfer / (transfer**2 + noise)
    result = np.fft.irfft2(np.fft.rfft2(image) * gain, s=image.shape, axes=(0, 1))
    return _byte(result[pad:-pad, pad:-pad])


def richardson_lucy(gray, sigma, iterations=24):
    """Multiplicative update with the same symmetric PSF in both passes."""
    observed = gray.astype(np.float32)
    estimate = np.maximum(observed, 0.01)

    def blur(image):
        return cv2.GaussianBlur(image, (0, 0), sigma, borderType=cv2.BORDER_REFLECT)

    for _ in range(iterations):
        estimate *= blur(observed / np.maximum(blur(estimate), 1e-6))
    return _byte(estimate)
