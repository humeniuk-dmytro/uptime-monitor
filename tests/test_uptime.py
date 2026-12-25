import pytest

from app.uptime import uptime_percent


@pytest.mark.parametrize(
    ("ok", "total", "expected"),
    [
        (4, 4, 100.0),
        (0, 3, 0.0),
        (3, 4, 75.0),
        (2, 3, 66.67),
        (1, 1, 100.0),
        (0, 0, 0.0),
    ],
)
def test_uptime_percent(ok, total, expected):
    assert uptime_percent(ok, total) == expected
