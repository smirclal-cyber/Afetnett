import pytest

from app.scoring import (
    AFFECTED_CAP,
    HIGH_THRESHOLD,
    INJURED_CAP,
    MEDIUM_THRESHOLD,
    WEIGHTS,
    Factors,
    components,
    level,
    normalize,
    score,
    validate_weights,
)


@pytest.mark.parametrize(
    "n,expected",
    [
        (0, "dusuk"),
        (49, "dusuk"),
        (50, "orta"),
        (74, "orta"),
        (75, "yuksek"),
        (100, "yuksek"),
    ],
)
def test_levels(n, expected):
    """AFETT-39: High 75-100, Medium 50-74.99, Low 0-49.99."""
    assert level(n) == expected


@pytest.mark.parametrize("value", [-1, 101, False, 2.1, 75.0])
def test_bounds(value):
    with pytest.raises(ValueError):
        level(value)


def test_thresholds_are_the_jira_values():
    assert (MEDIUM_THRESHOLD, HIGH_THRESHOLD) == (50.0, 75.0)


def test_weights_sum_to_one():
    assert WEIGHTS == (0.35, 0.30, 0.25, 0.10)
    validate_weights()


@pytest.mark.parametrize(
    "weights",
    [(0.35, 0.30, 0.25, 0.20), (0.35, 0.30, 0.25, -0.10), (1.2, -0.2), ("0.35", 0.65)],
)
def test_invalid_weights_are_rejected(weights):
    with pytest.raises(ValueError):
        validate_weights(weights)


@pytest.mark.parametrize("value,cap", [(-1, 100), (101, 100), (5, 0)])
def test_normalize_rejects_out_of_range(value, cap):
    with pytest.raises(ValueError):
        normalize(value, cap)


def test_normalize_maps_to_0_100():
    assert normalize(0, 100) == 0
    assert normalize(50, 100) == 50
    assert normalize(100, 100) == 100


def factors(affected=0, injured=0, urgency=0, infrastructure=0, spread=0):
    return Factors(
        affected=affected,
        injured=injured,
        urgency=urgency,
        infrastructure=infrastructure,
        spread=spread,
    )


def test_components_are_all_normalized():
    c = components(factors(affected=AFFECTED_CAP // 2, injured=INJURED_CAP, urgency=5, infrastructure=2, spread=5))
    assert c == dict(affected=50.0, injured=100.0, urgency=100.0, infrastructure=40.0, spread=100.0)
    assert all(0 <= v <= 100 for v in c.values())


@pytest.mark.parametrize(
    "values,expected",
    [
        ((0, 0, 0, 0, 0), 0),
        ((AFFECTED_CAP, INJURED_CAP, 5, 5, 5), 100),
        ((AFFECTED_CAP // 2, 0, 0, 0, 0), 18),  # 0.35 * 50 = 17.5 -> 18
        ((INJURED_CAP, INJURED_CAP, 5, 0, 0), 34),  # 0.30 * ((100 + 100) / 2)
        ((0, 0, 5, 0, 0), 15),  # 0.30 * 50
        ((0, 0, 0, 5, 0), 25),  # 0.25 * 100
        ((0, 0, 0, 0, 5), 10),  # 0.10 * 100
    ],
)
def test_score_follows_the_jira_formula(values, expected):
    assert score(factors(*values)) == expected


@pytest.mark.parametrize(
    "values", [(10**9, 10**9, 5, 5, 5), (0, 0, 5, 5, 5), (AFFECTED_CAP * 20, 0, 0, 0, 0)]
)
def test_score_stays_in_range(values):
    assert 0 <= score(factors(*values)) <= 100


def test_score_never_returns_a_class_outside_jira():
    for affected in (0, 1, 100, 1000, AFFECTED_CAP):
        for injured in (0, min(affected, 50), affected):
            for scale in (0, 1, 2, 3, 4, 5):
                value = score(factors(affected, injured, scale, scale, scale))
                assert level(value) in {"yuksek", "orta", "dusuk"}


@pytest.mark.parametrize(
    "bad",
    [
        dict(affected=-1, injured=0, urgency=0, infrastructure=0, spread=0),
        dict(affected=10, injured=11, urgency=0, infrastructure=0, spread=0),
        dict(affected=10, injured=0, urgency=6, infrastructure=0, spread=0),
        dict(affected=10, injured=0, urgency=0, infrastructure=-1, spread=0),
        dict(affected=10, injured=0, urgency=0, infrastructure=0, spread=2.5),
        dict(affected="10", injured=0, urgency=0, infrastructure=0, spread=0),
    ],
)
def test_invalid_factors_are_rejected(bad):
    with pytest.raises(ValueError):
        Factors(**bad)
