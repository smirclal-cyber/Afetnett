import pytest

from app.scoring import Factors, level, score


@pytest.mark.parametrize(
    "n,expected",
    [
        (0, "dusuk"),
        (24, "dusuk"),
        (25, "orta"),
        (49, "orta"),
        (50, "yuksek"),
        (74, "yuksek"),
        (75, "kritik"),
        (100, "kritik"),
    ],
)
def test_levels(n, expected):
    assert level(n) == expected


@pytest.mark.parametrize("value", [-1, 101, False, 2.1])
def test_bounds(value):
    with pytest.raises(ValueError):
        level(value)


@pytest.mark.parametrize(
    "values,expected",
    [
        ((0, 0, 0, 0, 0), 0),
        ((1000, 100, 5, 5, 5), 100),
        ((5000, 200, 5, 5, 5), 100),
        ((1000, 0, 0, 0, 0), 25),
        ((100, 100, 0, 0, 0), 28),
        ((0, 0, 5, 0, 0), 25),
        ((0, 0, 0, 5, 0), 15),
        ((0, 0, 0, 0, 5), 10),
    ],
)
def test_weights(values, expected):
    assert score(Factors(**dict(zip(Factors.model_fields, values)))) == expected
