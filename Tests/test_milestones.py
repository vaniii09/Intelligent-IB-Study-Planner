import pytest
from datetime import date, timedelta
from milestones import (
    generate_milestones,
    calculate_milestone_dates,
    generate_milestone_tasks
)


def test_ia_generates_six_milestones():
    milestones = generate_milestones("IA")

    assert len(milestones) == 6
    assert "Research" in milestones
    assert "Final Review" in milestones


def test_ee_generates_five_milestones():
    milestones = generate_milestones("EE")

    assert len(milestones) == 5


def test_presentation_generates_four_milestones():
    milestones = generate_milestones("Presentation")

    assert len(milestones) == 4


def test_unknown_task_type_generates_no_milestones():
    milestones = generate_milestones("Homework")

    assert milestones == []


def test_milestone_dates_are_unique_and_before_deadline(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    dates = calculate_milestone_dates("2026-12-20", 6)

    assert len(dates) == 6
    assert len(set(dates)) == 6
    assert all(
        fixed_today < date.fromisoformat(d) <= date(2026, 12, 20)
        for d in dates
    )


def test_short_deadline_reduces_milestone_count(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    dates = calculate_milestone_dates("2026-12-12", 6)

    assert len(dates) == 2
    assert len(set(dates)) == 2


def test_deadline_today_generates_no_dates(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    assert calculate_milestone_dates("2026-12-10", 6) == []


def test_past_deadline_generates_no_dates(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    assert calculate_milestone_dates("2026-12-09", 6) == []


def test_milestone_tasks_distribute_workload(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    tasks = generate_milestone_tasks(
        "Physics IA",
        "Physics",
        "IA",
        "2026-12-20",
        12,
        "HL"
    )

    assert len(tasks) == 6
    assert all(task[2] == "Milestone" for task in tasks)
    assert sum(task[4] for task in tasks) == pytest.approx(12)
    assert all(task[1] == "Physics" for task in tasks)


def test_no_milestone_tasks_for_deadline_today(monkeypatch):
    fixed_today = date(2026, 12, 10)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed_today

    monkeypatch.setattr("milestones.date", FixedDate)

    tasks = generate_milestone_tasks(
        "Physics IA",
        "Physics",
        "IA",
        "2026-12-10",
        12,
        "HL"
    )

    assert tasks == []