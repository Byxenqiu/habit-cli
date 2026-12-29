"""Общие фикстуры тестов HabitCLI."""

from __future__ import annotations

import datetime
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture
def sample_habits() -> list[dict]:
    """Набор из четырёх привычек для тестов."""
    return [
        {"name": "Зарядка", "category": "здоровье", "goal_per_week": 7,
         "dates": ["2026-12-27", "2026-12-28", "2026-12-29"]},
        {"name": "Прогулка", "category": "здоровье", "goal_per_week": 5,
         "dates": ["2026-12-29", "2026-12-27", "2026-12-24"]},
        {"name": "Чтение", "category": "развитие", "goal_per_week": 5,
         "dates": ["2026-12-01"]},
        {"name": "Медитация", "category": "развитие", "goal_per_week": 3,
         "dates": []},
    ]


@pytest.fixture
def today() -> datetime.date:
    """Фиксированная опорная дата для детерминированных расчётов."""
    return datetime.date(2026, 12, 29)
