from regrid.benchmark import cases, run
from regrid.core import restore


def test_clean():
    payload, _, image = next(cases(1, 42))
    result = restore(image)
    assert result.payload == payload
    assert result.stage == 'original'


def test_benchmark():
    groups = run(2, 42, 'opencv')
    assert sum(row['total'] for row in groups.values()) == 10
    assert all(row['wrong'] == 0 for row in groups.values())


def test_profiles_preserve_input_and_stop_on_success(monkeypatch):
    import regrid.core as core
    _, _, image = next(cases(1, 42))
    original = image.copy()
    for profile in ("wiener", "rl"):
        values = iter([None] * 4 + ["decoded"])
        monkeypatch.setattr(core, "decode", lambda *_: next(values))
        result = restore(image, profile=profile)
        assert result.stage == profile + "-2.3"
        assert (original == image).all()


def test_stress_is_reproducible():
    left = list(cases(1, 0, True))
    assert len(left) == 9
    for (p, k, im), (q, j, other) in zip(left, cases(1, 0, True)):
        assert (p, k) == (q, j)
        assert (im == other).all()


def test_cli(tmp_path, capsys):
    import cv2
    import json
    from regrid.cli import main
    payload, _, image = next(cases(1, 42))
    path = str(tmp_path / "sample.png")
    assert cv2.imwrite(path, image)
    assert main([path]) == 0
    assert json.loads(capsys.readouterr().out)["payload"] == payload
    assert cv2.imwrite(path, image * 0)
    assert main([path]) == 1
    assert json.loads(capsys.readouterr().out)["payload"] is None


def test_zxing():
    import pytest
    pytest.importorskip("zxingcpp")
    payload, _, image = next(cases(1, 42))
    assert restore(image, "zxing").payload == payload


def test_wiener_restores_strong_blur():
    import pytest
    pytest.importorskip("zxingcpp")
    payload, _, image = next(case for case in cases(1, 42, True) if case[1] == "blur-3.5")
    assert restore(image, "zxing", profile="wiener").payload == payload
