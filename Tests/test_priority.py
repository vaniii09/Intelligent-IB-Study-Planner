import logic
import pytest
from datetime import datetime


# -------------------------------------------------
# Helper: Fix today's date for consistent testing
# -------------------------------------------------

class FixedDateTime(datetime):

    @classmethod
    def today(cls):
        return cls(2026, 12, 10)


@pytest.fixture
def fixed_date(monkeypatch):

    monkeypatch.setattr(logic, "datetime", FixedDateTime)


# -------------------------------------------------
# PRI-01: HL subject weighting
# -------------------------------------------------

def test_hl_subject_weighting(fixed_date):

    result = logic.calculate_priority(
        "2026-12-10",
        4,
        "HL"
    )

    assert result == 6.00


# -------------------------------------------------
# PRI-02: SL subject weighting
# -------------------------------------------------

def test_sl_subject_weighting(fixed_date):

    result = logic.calculate_priority(
        "2026-12-10",
        4,
        "SL"
    )

    assert result == 4.00


# -------------------------------------------------
# PRI-03: Deadline urgency
# -------------------------------------------------

def test_priority_decreases_as_deadline_gets_further_away(
    fixed_date
):

    tomorrow = logic.calculate_priority(
        "2026-12-11", 4, "HL"
    )

    two_days = logic.calculate_priority(
        "2026-12-12", 4, "HL"
    )

    assert tomorrow == 3.00
    assert two_days == 2.00
    assert tomorrow > two_days


# -------------------------------------------------
# PRI-04: Overdue task receives urgency multiplier
# -------------------------------------------------

def test_overdue_task_priority(fixed_date):

    result = logic.calculate_priority(
        "2026-12-09",
        4,
        "HL"
    )

    assert result == 12.00


# -------------------------------------------------
# PRI-05: Priority is rounded to two decimal places
# -------------------------------------------------

def test_priority_rounding(fixed_date):

    result = logic.calculate_priority(
        "2026-12-12",
        1,
        "SL"
    )

    assert result == 0.33


# -------------------------------------------------
# PRI-06: Higher workload produces higher priority
# -------------------------------------------------

def test_higher_workload_produces_higher_priority(
    fixed_date
):

    small_task = logic.calculate_priority(
        "2026-12-10",
        2,
        "HL"
    )

    large_task = logic.calculate_priority(
        "2026-12-10",
        6,
        "HL"
    )

    assert small_task == 3.00
    assert large_task == 9.00
    assert large_task > small_task