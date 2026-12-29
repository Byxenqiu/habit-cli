"""Тесты декораторов: log_calls, count_calls, retry, cache, measure_time."""

from __future__ import annotations

import logging
import time

import pytest

from habitcli.decorators.tools import (
    cache_result,
    count_calls,
    log_calls,
    measure_time,
    retry,
)


def test_log_calls_returns_result(caplog):
    caplog.set_level(logging.DEBUG, logger="habitcli")

    @log_calls
    def add(first, second):
        """Складывает два числа."""
        return first + second

    assert add(2, 3) == 5


def test_log_calls_logs_function_name(caplog):
    caplog.set_level(logging.DEBUG, logger="habitcli")

    @log_calls
    def multiply(first, second):
        return first * second

    multiply(3, 4)
    assert any("multiply" in record.message for record in caplog.records)


def test_count_calls_counts_each_invocation():
    @count_calls
    def noop():
        return None

    for _ in range(3):
        noop()
    assert noop.call_count == 3


def test_count_calls_counters_are_independent():
    @count_calls
    def first():
        return 1

    @count_calls
    def second():
        return 2

    first()
    first()
    second()
    assert first.call_count == 2
    assert second.call_count == 1


def test_retry_succeeds_after_failures():
    attempts = {"count": 0}

    @retry(times=3)
    def flaky():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("падаем")
        return "ок"

    assert flaky() == "ок"
    assert attempts["count"] == 3


def test_retry_raises_after_all_attempts_fail():
    @retry(times=2)
    def broken():
        raise ValueError("всегда падаем")

    with pytest.raises(ValueError):
        broken()


def test_retry_default_makes_three_attempts():
    attempts = {"count": 0}

    @retry()
    def flaky():
        attempts["count"] += 1
        raise RuntimeError("нет")

    with pytest.raises(RuntimeError):
        flaky()
    assert attempts["count"] == 3


def test_retry_invalid_times_raises_value_error():
    with pytest.raises(ValueError):
        retry(times=0)


def test_functools_wraps_preserves_name_and_docstring():
    @log_calls
    def documented():
        """Оригинальный докстринг."""

    assert documented.__name__ == "documented"
    assert "Оригинальный докстринг" in documented.__doc__


@pytest.mark.parametrize("decorator", [log_calls, count_calls, measure_time])
def test_wraps_preserves_metadata_for_all_decorators(decorator):
    @decorator
    def target():
        """Документация цели."""

    assert target.__name__ == "target"
    assert "Документация цели" in target.__doc__


def test_cache_result_does_not_recompute():
    calls = {"count": 0}

    @cache_result
    def square(value):
        calls["count"] += 1
        return value * value

    assert square(4) == 16
    assert square(4) == 16
    assert calls["count"] == 1


def test_cache_result_cache_clear_empties_store():
    @cache_result
    def square(value):
        return value * value

    square(5)
    square(5)
    square.cache_clear()
    assert square.cache == {}


def test_measure_time_records_positive_duration():
    @measure_time
    def slow():
        time.sleep(0.01)

    slow()
    assert slow.last_time > 0


def test_measure_time_returns_result():
    @measure_time
    def fast():
        return 42

    assert fast() == 42
