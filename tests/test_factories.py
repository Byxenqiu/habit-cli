"""Тесты фабрик-замыканий: streak, frequency, category, pipeline."""

from __future__ import annotations

import pytest

from habitcli.factories.transformers import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
    current_streak,
    week_completions,
)


def test_streak_filter_returns_habits_with_long_enough_series(sample_habits):
    result = create_streak_filter(3)(sample_habits)
    assert [habit["name"] for habit in result] == ["Зарядка"]


def test_streak_filter_excludes_habits_below_threshold(sample_habits):
    names = [habit["name"] for habit in create_streak_filter(2)(sample_habits)]
    assert "Медитация" not in names
    assert "Чтение" not in names


@pytest.mark.parametrize("threshold, expected", [
    (0, 4), (1, 3), (2, 1), (3, 1), (4, 0),
])
def test_streak_filter_parametrized(threshold, expected, sample_habits):
    assert len(create_streak_filter(threshold)(sample_habits)) == expected


def test_streak_filter_boundary_value_equals_threshold_passes(sample_habits):
    assert "Зарядка" in [habit["name"] for habit in create_streak_filter(3)(sample_habits)]


def test_frequency_filter_counts_last_week(sample_habits, today):
    result = create_frequency_filter(3, today=today)(sample_habits)
    assert [habit["name"] for habit in result] == ["Зарядка", "Прогулка"]


@pytest.mark.parametrize("min_per_week, expected", [
    (0, 4), (1, 2), (3, 2), (4, 0),
])
def test_frequency_filter_parametrized(min_per_week, expected, sample_habits, today):
    result = create_frequency_filter(min_per_week, today=today)(sample_habits)
    assert len(result) == expected


def test_category_filter_is_case_insensitive(sample_habits):
    upper = create_category_filter("ЗДОРОВЬЕ")(sample_habits)
    lower = create_category_filter("здоровье")(sample_habits)
    assert len(upper) == len(lower) == 2


def test_category_filter_returns_only_requested_category(sample_habits):
    names = [habit["name"] for habit in create_category_filter("развитие")(sample_habits)]
    assert names == ["Чтение", "Медитация"]


def test_two_streak_filters_are_independent(sample_habits):
    first = create_streak_filter(1)
    second = create_streak_filter(3)
    assert len(first(sample_habits)) == 3
    assert len(second(sample_habits)) == 1


@pytest.mark.parametrize("factory, kwargs, data", [
    (create_streak_filter, {"min_streak": 1}, []),
    (create_frequency_filter, {"min_per_week": 1}, []),
    (create_category_filter, {"category": "быт"}, []),
])
def test_factories_handle_empty_input(factory, kwargs, data):
    assert factory(**kwargs)(data) == []


def test_pipeline_applies_filters_in_order(sample_habits):
    pipeline = create_pipeline([
        create_category_filter("здоровье"),
        create_streak_filter(3),
    ])
    assert [habit["name"] for habit in pipeline(sample_habits)] == ["Зарядка"]


def test_pipeline_with_empty_filter_list_returns_all(sample_habits):
    assert create_pipeline([])(sample_habits) == sample_habits


def test_pipeline_of_pipelines_keeps_order(sample_habits):
    inner = create_pipeline([create_category_filter("здоровье")])
    outer = create_pipeline([inner, create_streak_filter(3)])
    assert [habit["name"] for habit in outer(sample_habits)] == ["Зарядка"]


def test_negative_min_streak_raises_value_error():
    with pytest.raises(ValueError):
        create_streak_filter(-1)


def test_empty_category_raises_value_error():
    with pytest.raises(ValueError):
        create_category_filter("")


def test_current_streak_counts_consecutive_days():
    habit = {"dates": ["2026-01-01", "2026-01-02", "2026-01-05",
                       "2026-01-06", "2026-01-07"]}
    assert current_streak(habit) == 3


def test_current_streak_ignores_order_of_dates():
    habit = {"dates": ["2026-12-29", "2026-12-27", "2026-12-28"]}
    assert current_streak(habit) == 3


def test_longest_run_naive_matches_set_based_result():
    from habitcli.factories.transformers import longest_run_naive, longest_run_set

    dates = ["2026-01-01", "2026-01-02", "2026-01-05", "2026-01-06"]
    assert longest_run_set(dates) == 2
    assert longest_run_naive(dates) == longest_run_set(dates)


def test_week_completions_respects_seven_day_window(today):
    habit = {"dates": ["2026-12-22", "2026-12-23", "2026-12-29"]}
    assert week_completions(habit, today) == 2


def test_category_filter_unknown_category_returns_empty(sample_habits):
    assert create_category_filter("спорт")(sample_habits) == []


def test_streak_filter_preserves_original_order(sample_habits):
    result = [habit["name"] for habit in create_streak_filter(0)(sample_habits)]
    assert result == [habit["name"] for habit in sample_habits]
