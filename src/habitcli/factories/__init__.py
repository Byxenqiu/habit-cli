"""Фабрики-замыкания (ЛР 8)."""

from .transformers import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)

__all__ = [
    "create_category_filter",
    "create_frequency_filter",
    "create_pipeline",
    "create_streak_filter",
]
