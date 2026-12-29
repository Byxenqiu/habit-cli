"""Тесты класса-анализатора HabitTracker (ЛР 12, часть 3)."""

from __future__ import annotations

import json

import pytest

from habitcli.analyzers.analyzer import HabitTracker, completion_percent
from habitcli.factories.transformers import (
    create_category_filter,
    create_streak_filter,
)


def test_len_returns_number_of_habits(sample_habits):
    assert len(HabitTracker.from_habits_list(sample_habits)) == 4


def test_str_shows_count_not_memory_address(sample_habits):
    text = str(HabitTracker(sample_habits))
    assert "4 привычек" in text
    assert "0x" not in text


def test_from_json_classmethod_loads_file(tmp_path, sample_habits):
    path = tmp_path / "habits.json"
    path.write_text(json.dumps(sample_habits, ensure_ascii=False), encoding="utf-8")
    assert len(HabitTracker.from_json(path)) == 4


def test_from_habits_list_classmethod(sample_habits):
    assert len(HabitTracker.from_habits_list(sample_habits)) == 4


def test_from_json_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        HabitTracker.from_json(tmp_path / "missing.json")


def test_from_json_invalid_json_raises_value_error(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{не json", encoding="utf-8")
    with pytest.raises(ValueError):
        HabitTracker.from_json(path)


def test_from_json_not_a_list_raises_value_error(tmp_path):
    path = tmp_path / "dict.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    with pytest.raises(ValueError):
        HabitTracker.from_json(path)


def test_call_returns_new_tracker_without_mutating_original(sample_habits):
    tracker = HabitTracker(sample_habits)
    filtered = tracker(create_category_filter("здоровье"))
    assert len(filtered) == 2
    assert len(tracker) == 4


def test_history_accumulates_filter_names(sample_habits):
    tracker = HabitTracker(sample_habits)
    tracker = tracker(create_category_filter("здоровье"))
    tracker = tracker(create_streak_filter(3))
    assert tracker.history() == ["category=здоровье", "streak>=3"]


def test_iter_yields_all_habits(sample_habits):
    names = [habit["name"] for habit in HabitTracker(sample_habits)]
    assert names == [habit["name"] for habit in sample_habits]


def test_longest_streak_returns_max_series(sample_habits):
    assert HabitTracker(sample_habits).longest_streak() == 3


def test_longest_streak_empty_tracker_returns_zero():
    assert HabitTracker([]).longest_streak() == 0


def test_group_by_category(sample_habits):
    groups = HabitTracker(sample_habits).group_by_category()
    assert set(groups) == {"здоровье", "развитие"}
    assert groups["здоровье"] == ["Зарядка", "Прогулка"]


def test_statistics_dict(sample_habits, today):
    stats = HabitTracker(sample_habits).statistics(today)
    assert stats["total_habits"] == 4
    assert stats["total_completions"] == 6
    assert stats["best_streak"] == 3


def test_to_json_roundtrip(tmp_path, sample_habits):
    path = tmp_path / "out.json"
    HabitTracker(sample_habits).to_json(path)
    assert len(HabitTracker.from_json(path)) == 4


def test_completion_percent_caps_at_hundred():
    assert completion_percent(10, 3) == 100.0


def test_completion_percent_zero_goal_is_zero():
    assert completion_percent(5, 0) == 0.0
