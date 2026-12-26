# ReGrid

Local, training-free restoration for a single QR image. ReGrid first tries the selected decoder on the input. On failure it tries contrast adjustment, thresholding and sharpening, then optional deconvolution. The CLI prints JSON and never visits decoded URLs.

## Quick start

Use Python 3.10+ in a virtual environment. The reference run used Python 3.12 on Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev,zxing]'
python -m pytest -q
regrid photo.jpg --decoder zxing
```

The default decoder is OpenCV. Omit the zxing extra for an OpenCV-only install. Choose a profile with `--profile basic`, `--profile wiener` (default), or `--profile rl`. Exit codes are 0 for decoded text, 1 for no read and 2 for input or configuration errors. Treat decoded text as untrusted. The CLI targets text QR codes and prints the payload to stdout.

## Reproduce the optical benchmark

To match the direct dependency versions use `python -m pip install -c benchmark/constraints.txt -e '.[dev,zxing]'` in a fresh Python 3.12 environment.

```sh
for decoder in opencv zxing; do
  for profile in basic wiener rl; do
    regrid-benchmark --count 40 --seed 20261227 --stress --decoder "$decoder" --profile "$profile"
  done
done
python benchmark/scale.py
```

| Decoder | Raw | Basic | Basic + Wiener | Basic + Richardson–Lucy |
|---|---:|---:|---:|---:|
| OpenCV | 135 | 157 | 280 | 214 |
| ZXing-C++ | 204 | 209 | 360 | 296 |

Counts are exact matches out of 360 synthetic images per column. The same 40 payloads appear in nine conditions each. In a separate 360-image scale test, ZXing-C++ with Wiener recovered 234 compared with 107 raw. All 120 cases at blur sigma 0.9 times the module pitch failed. Neither experiment measures camera performance.

[Protocol and limitations](SPEC.md) · [Stress results](benchmark/stress.csv) · [Scale results](benchmark/scale.csv)
