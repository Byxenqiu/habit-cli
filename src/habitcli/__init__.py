"""HabitCLI — консольный трекер привычек.

Пакет реэкспортирует публичный API проекта (ЛР 10: модульная структура).
"""

from .logger import get_logger, setup_logging
from .factories.transformers import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
    current_streak,
    week_completions,
)
from .decorators.tools import cache_result, count_calls, log_calls, measure_time, retry
from .analyzers.analyzer import HabitTracker, completion_percent
from .pipeline.processor import PipelineProcessor

__version__ = "1.0.0"

__all__ = [
    "HabitTracker",
    "PipelineProcessor",
    "cache_result",
    "completion_percent",
    "count_calls",
    "create_category_filter",
    "create_frequency_filter",
    "create_pipeline",
    "create_streak_filter",
    "current_streak",
    "get_logger",
    "log_calls",
    "measure_time",
    "retry",
    "setup_logging",
    "week_completions",
]
