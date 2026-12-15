import pytest
from datetime import datetime, timedelta
from logic import calculate_priority


today = datetime.today().date()


@pytest.mark.parametrize(
    "test_id, deadline, hours, level, expected",
    [
        ("PR-01", today, 4, "HL", 6.00),
        ("PR-02", today, 4, "SL", 4.00),
        ("PR-03", today + timedelta(days=1), 4, "HL", 3.00),
        ("PR-04", today + timedelta(days=2), 4, "SL", 1.33),
        ("PR-05", today - timedelta(days=1), 4, "HL", 12.00),
        ("PR-06", today, 2, "HL", 3.00),
        ("PR-07", today, 0, "HL", 0.00),
        ("PR-08", today, 100, "SL", 100.00),
        ("PR-09", today + timedelta(days=10), 4, "HL", 0.55),
    ],
)
def test_priority_calculation(test_id, deadline, hours, level, expected):
    actual = calculate_priority(
        deadline.strftime("%Y-%m-%d"),
        hours,
        level
    )

    assert actual == pytest.approx(expected, abs=0.01), test_id
