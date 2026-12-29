"""Тесты класса-конвейера PipelineProcessor."""

from __future__ import annotations

import json

import pytest

from habitcli.factories.transformers import (
    create_category_filter,
    create_streak_filter,
)
from habitcli.pipeline.processor import PipelineProcessor


@pytest.fixture
def json_file(tmp_path, sample_habits):
    """Временный JSON-файл с тестовыми привычками."""
    path = tmp_path / "habits.json"
    path.write_text(json.dumps(sample_habits, ensure_ascii=False), encoding="utf-8")
    return path


def test_len_returns_number_of_filters():
    pipeline = PipelineProcessor([create_streak_filter(1), create_category_filter("быт")])
    assert len(pipeline) == 2


def test_iter_yields_filters_in_order():
    first = create_streak_filter(1)
    second = create_category_filter("быт")
    assert list(PipelineProcessor([first, second])) == [first, second]


def test_add_filter_is_chainable():
    pipeline = (PipelineProcessor()
                .add_filter(create_streak_filter(1))
                .add_filter(create_category_filter("быт")))
    assert len(pipeline) == 2


def test_run_applies_filters_in_order(json_file):
    pipeline = PipelineProcessor([
        create_category_filter("здоровье"),
        create_streak_filter(3),
    ])
    tracker = pipeline.run(json_file)
    assert [habit["name"] for habit in tracker] == ["Зарядка"]
    assert pipeline.history() == ["category=здоровье", "streak>=3"]


def test_run_without_filters_returns_all(json_file):
    assert len(PipelineProcessor().run(json_file)) == 4


def test_run_saves_output_file(json_file, tmp_path):
    output = tmp_path / "out.json"
    tracker = PipelineProcessor([create_streak_filter(3)]).run(json_file, output)
    assert output.exists()
    assert len(tracker) == 1


def test_stats_before_run_raises_runtime_error():
    with pytest.raises(RuntimeError):
        PipelineProcessor().stats()


def test_stats_after_run_returns_dict(json_file):
    pipeline = PipelineProcessor()
    pipeline.run(json_file)
    assert pipeline.stats()["total_habits"] == 4
