"""Граничные случаи и обработка исключений (ЛР 12, часть 4)."""

from __future__ import annotations

import pytest

from habitcli.analyzers.analyzer import HabitTracker
from habitcli.factories.transformers import (
    create_frequency_filter,
    create_streak_filter,
)


def test_empty_list_gives_empty_results():
    tracker = HabitTracker([])
    assert len(tracker) == 0
    assert tracker.longest_streak() == 0
    assert tracker.avg_completion() == 0.0


def test_habit_without_dates_key_works():
    tracker = HabitTracker([{"name": "X", "category": "быт", "goal_per_week": 2}])
    assert tracker.longest_streak() == 0


def test_single_habit_is_processed(sample_habits):
    single = HabitTracker.from_habits_list([sample_habits[0]])
    assert len(single) == 1
    assert single.longest_streak() == 3


def test_all_habits_fail_filter_gives_empty(sample_habits):
    assert HabitTracker(sample_habits)(create_streak_filter(10)).habits == []


def test_boundary_streak_equal_to_threshold_passes():
    habit = {"name": "A", "category": "быт", "goal_per_week": 3,
             "dates": ["2026-12-27", "2026-12-28", "2026-12-29"]}
    assert len(HabitTracker([habit])(create_streak_filter(3))) == 1


def test_missing_file_raises_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        HabitTracker.from_json(tmp_path / "no.json")


def test_invalid_json_raises_value_error(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("[[", encoding="utf-8")
    with pytest.raises(ValueError):
        HabitTracker.from_json(path)


def test_invalid_date_raises_value_error_with_hint():
    with pytest.raises(ValueError):
        HabitTracker([{"name": "A", "dates": ["завтра"]}]).longest_streak()


def test_zero_goal_does_not_divide_by_zero():
    tracker = HabitTracker([{"name": "A", "category": "быт", "goal_per_week": 0,
                             "dates": ["2026-12-29"]}])
    assert tracker.week_report()[0]["percent"] == 0.0


def test_frequency_filter_zero_min_returns_all(sample_habits, today):
    assert len(create_frequency_filter(0, today=today)(sample_habits)) == 4
