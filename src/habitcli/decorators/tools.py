"""Декораторы: логирование, счётчик вызовов, ретраи, кэш и таймер.

@log_calls, @count_calls и @retry переносятся из ЛР 8.
@cache_result и @measure_time — новые декораторы итогового проекта.
"""

from __future__ import annotations

import functools
import time

from ..logger import get_logger

logger = get_logger("decorators")


def log_calls(func):
    """Логирует вызов функции и её результат на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов %s(args=%r, kwargs=%r)", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("%s вернула %r", func.__name__, result)
        return result

    return wrapper


def count_calls(func):
    """Считает вызовы функции; счётчик доступен как ``func.call_count``."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3):
    """Повторяет вызов функции при исключении (до ``times`` попыток)."""
    if times < 1:
        raise ValueError("times должен быть >= 1")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_error = exc
                    logger.warning(
                        "Попытка %d/%d функции %s упала: %r",
                        attempt, times, func.__name__, exc,
                    )
            logger.error("Все %d попыток функции %s провалились", times, func.__name__)
            raise last_error

        return wrapper

    return decorator


def cache_result(func):
    """Кэширует результат по аргументам (аргументы должны быть хешируемыми)."""

    @functools.wraps(func)
    def wrapper(*args):
        if args not in wrapper.cache:
            wrapper.cache[args] = func(*args)
        return wrapper.cache[args]

    wrapper.cache = {}
    wrapper.cache_clear = wrapper.cache.clear
    return wrapper


def measure_time(func):
    """Замеряет время выполнения; значение — в ``func.last_time`` (секунды)."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        wrapper.last_time = time.perf_counter() - start
        logger.debug("%s выполнена за %.6f с", func.__name__, wrapper.last_time)
        return result

    wrapper.last_time = 0.0
    return wrapper
