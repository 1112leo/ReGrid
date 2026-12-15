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
