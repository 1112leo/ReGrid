# ReGrid

Training-free QR image restoration research for authorized, naturally degraded images. CPU-first, local Python implementation. No neural model or external API.

## Quick start

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest -q
python -m regrid.benchmark --count 20 --seed 42
```

Optional ZXing-C++ comparison: `pip install -e '.[zxing]'`, then append `--decoder zxing`.

The benchmark uses synthetic non-credential strings only. It compares exact payload accuracy against the same decoder without restoration. No URL is opened. See [SPEC.md](SPEC.md) for scope and acceptance criteria.

Status: optical restoration PoC. Nonlinear geometry, generalization and performance targets are not validated.
