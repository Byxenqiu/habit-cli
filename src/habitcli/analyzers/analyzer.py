"""Анализатор привычек: класс-методы, магические методы, метрики.

Класс ``HabitTracker`` хранит список привычек, ведёт историю применённых
фильтров и умеет считать серии, проценты выполнения цели и группировку
по категориям. Все расчёты детерминированы: опорная дата передаётся
явно (по умолчанию — сегодня).
"""

from __future__ import annotations

import datetime
import json
import pathlib
from collections.abc import Callable, Iterable

from ..decorators.tools import cache_result, log_calls, measure_time
from ..factories.transformers import week_completions
from ..logger import get_logger

logger = get_logger("analyzer")

Habit = dict


@cache_result
def completion_percent(done: int, goal: int) -> float:
    """Процент выполнения недельной цели, ограничен сверху 100%.

    Args:
        done: число выполнений за последние 7 дней.
        goal: цель на неделю.

    Returns:
        Процент выполнения (0..100). При нулевой цели — 0.0.
    """
    if goal <= 0:
        return 0.0
    return min(100.0, done / goal * 100.0)


class HabitTracker:
    """Класс-анализатор списка привычек.

    Хранит данные в ``_habits`` и историю применённых фильтров в
    ``_history`` (инкапсуляция: обращение только через методы и свойства).
    """

    def __init__(self, habits: "Iterable[Habit] | None" = None) -> None:
        self._habits: list[Habit] = [dict(habit) for habit in (habits or [])]
        self._history: list[str] = []

    # --- альтернативные конструкторы (ЛР 9) -------------------------------

    @classmethod
    def from_json(cls, path: "str | pathlib.Path") -> "HabitTracker":
        """Читает список привычек из JSON-файла.

        Raises:
            FileNotFoundError: файл не существует.
            ValueError: файл повреждён или содержит не список.
        """
        file_path = pathlib.Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        try:
            with file_path.open("r", encoding="utf-8") as stream:
                data = json.load(stream)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON в файле {file_path}: {exc}") from exc
        if not isinstance(data, list):
            raise ValueError(
                f"Ожидается JSON-список привычек, получен {type(data).__name__}"
            )
        return cls(data)

    @classmethod
    def from_habits_list(cls, habits: "Iterable[Habit]") -> "HabitTracker":
        """Строит трекер из списка словарей-привычек."""
        return cls(habits)

    # --- магические методы (ЛР 7) -----------------------------------------

    def __len__(self) -> int:
        return len(self._habits)

    def __str__(self) -> str:
        names = [str(habit.get("name", "?")) for habit in self._habits[:3]]
        suffix = "..." if len(self._habits) > 3 else ""
        return f"HabitTracker({len(self._habits)} привычек): " + ", ".join(names) + suffix

    def __iter__(self):
        return iter(self._habits)

    @log_calls
    def __call__(self, transformer: "Callable[[list[Habit]], list[Habit]]") -> "HabitTracker":
        """Применяет фильтр-замыкание (список -> список) к данным трекера.

        Аналог ``__call__(transformer)`` из ЛР 8: мутирует внутренние
        данные трекера, записывает имя фильтра в историю и возвращает
        НОВЫЙ объект трекера (исходный не меняется).

        Raises:
            TypeError: если результат фильтра не список.
        """
        name = getattr(transformer, "__name__", "неизвестный фильтр")
        result = transformer(self._habits)
        if not isinstance(result, list):
            raise TypeError(
                f"Фильтр '{name}' должен вернуть список привычек, "
                f"получен {type(result).__name__}"
            )
        passed = [dict(habit) for habit in result]
        logger.info("Фильтр '%s': %d -> %d привычек", name,
                    len(self._habits), len(passed))
        tracker = type(self)(passed)
        tracker._history = self._history + [name]
        return tracker

    # --- свойства и история ------------------------------------------------

    @property
    def habits(self) -> list[Habit]:
        """Копия списка привычек."""
        return [dict(habit) for habit in self._habits]

    def history(self) -> list[str]:
        """Имена применённых фильтров в порядке вызова."""
        return list(self._history)

    # --- метрики ------------------------------------------------------------

    @measure_time
    def longest_streak(self) -> int:
        """Самая длинная серия подряд идущих дней среди всех привычек."""
        if not self._habits:
            return 0
        from ..factories.transformers import current_streak
        return max(current_streak(habit) for habit in self._habits)

    def week_report(self, today: "datetime.date | None" = None) -> list[dict]:
        """Сводка по каждой привычке за последние 7 дней."""
        report = []
        for habit in self._habits:
            goal = habit.get("goal_per_week", 0)
            done = week_completions(habit, today)
            report.append({
                "name": habit.get("name", "?"),
                "category": habit.get("category", ""),
                "done": done,
                "goal": goal,
                "percent": completion_percent(done, goal),
            })
        return report

    def avg_completion(self, today: "datetime.date | None" = None) -> float:
        """Средний процент выполнения недельных целей."""
        report = self.week_report(today)
        if not report:
            return 0.0
        return sum(item["percent"] for item in report) / len(report)

    def group_by_category(self) -> dict[str, list[str]]:
        """Группирует привычки по категориям (категории отсортированы)."""
        groups: dict[str, list[str]] = {}
        for habit in self._habits:
            category = str(habit.get("category", "прочее"))
            groups.setdefault(category, []).append(str(habit.get("name", "?")))
        return dict(sorted(groups.items()))

    def statistics(self, today: "datetime.date | None" = None) -> dict:
        """Итоговая статистика трекера одним словарём."""
        report = self.week_report(today)
        return {
            "total_habits": len(self._habits),
            "total_completions": sum(item["done"] for item in report),
            "avg_completion_percent": round(self.avg_completion(today), 1),
            "best_streak": self.longest_streak(),
            "categories": {cat: len(names) for cat, names in self.group_by_category().items()},
        }

    # --- сохранение ---------------------------------------------------------

    def to_json(self, path: "str | pathlib.Path") -> None:
        """Сохраняет текущий список привычек в JSON-файл."""
        file_path = pathlib.Path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as stream:
            json.dump(self._habits, stream, ensure_ascii=False, indent=2)
        logger.info("Сохранено %d привычек в %s", len(self._habits), file_path)
