"""Фабрики-замыкания для фильтрации привычек.

Каждая фабрика возвращает замыкание — функцию, которая берёт список
привычек (список словарей) и возвращает отфильтрованный список.
Замыкания не используют глобальные переменные: все параметры хранятся
внутри функции-фабрики.
"""

from __future__ import annotations

import datetime
from collections.abc import Callable, Iterable

Habit = dict
Filter = Callable[[list[Habit]], list[Habit]]


def _to_dates(habit: Habit) -> list[datetime.date]:
    """Преобразует поле ``dates`` привычки в список дат.

    Args:
        habit: словарь привычки.

    Returns:
        Список объектов datetime.date.

    Raises:
        ValueError: если строка не является датой в формате ISO (YYYY-MM-DD).
    """
    result = []
    for value in habit.get("dates", []):
        if isinstance(value, datetime.date):
            result.append(value)
            continue
        try:
            result.append(datetime.date.fromisoformat(value))
        except (TypeError, ValueError) as exc:
            name = habit.get("name", "?")
            raise ValueError(
                f"Некорректная дата {value!r} в привычке {name!r}: "
                "ожидается строка формата YYYY-MM-DD"
            ) from exc
    return result


def longest_run_naive(date_strings: list[str]) -> int:
    """Наивный поиск серии: для каждой даты проверяет предшественника перебором.

    Оставлена для сравнения в профилировании (timeit) — так виден эффект
    оптимизации. Сложность O(n^2).
    """
    dates = [datetime.date.fromisoformat(value) for value in date_strings]
    best = 0
    for start in dates:
        length = 1
        probe = start
        while probe - datetime.timedelta(days=1) in dates:
            probe -= datetime.timedelta(days=1)
            length += 1
        if length > best:
            best = length
    return best


def longest_run_set(date_strings: list[str]) -> int:
    """Быстрый поиск серии по множеству порядковых номеров дат.

    Оптимизация: один проход по множеству, поиск начала серии за O(1).
    Сложность O(n) вместо O(n^2).
    """
    ordinals = {datetime.date.fromisoformat(value).toordinal()
                for value in date_strings}
    best = 0
    for ordinal in ordinals:
        if ordinal - 1 in ordinals:
            continue
        length = 1
        while ordinal + length in ordinals:
            length += 1
        if length > best:
            best = length
    return best


def current_streak(habit: Habit) -> int:
    """Возвращает длину самой длинной серии подряд идущих дней."""
    return longest_run_set(list(habit.get("dates", [])))


def week_completions(habit: Habit,
                     today: "datetime.date | None" = None) -> int:
    """Число выполнений за последние 7 дней включительно.

    Args:
        habit: словарь привычки.
        today: опорная дата (по умолчанию — сегодня); параметр нужен,
            чтобы расчёты были детерминированными в тестах.
    """
    if today is None:
        today = datetime.date.today()
    lower_bound = today - datetime.timedelta(days=6)
    count = 0
    for value in habit.get("dates", []):
        day = (value if isinstance(value, datetime.date)
               else datetime.date.fromisoformat(value))
        if lower_bound <= day <= today:
            count += 1
    return count


def create_streak_filter(min_streak: int) -> Filter:
    """Фабрика: фильтр привычек с серией не короче ``min_streak`` дней."""
    if min_streak < 0:
        raise ValueError("min_streak не может быть отрицательным")

    def streak_filter(habits: list[Habit]) -> list[Habit]:
        """Отбирает привычки с текущей серией >= порога."""
        return [habit for habit in habits if current_streak(habit) >= min_streak]

    streak_filter.__name__ = f"streak>={min_streak}"
    streak_filter.__qualname__ = streak_filter.__name__
    return streak_filter


def create_frequency_filter(min_per_week: int,
                            today: "datetime.date | None" = None) -> Filter:
    """Фабрика: фильтр привычек с не менее чем ``min_per_week`` выполнений за неделю."""
    if min_per_week < 0:
        raise ValueError("min_per_week не может быть отрицательным")

    def frequency_filter(habits: list[Habit]) -> list[Habit]:
        """Отбирает привычки с частотой >= порога за последние 7 дней."""
        return [habit for habit in habits
                if week_completions(habit, today) >= min_per_week]

    frequency_filter.__name__ = f"freq>={min_per_week}"
    frequency_filter.__qualname__ = frequency_filter.__name__
    return frequency_filter


def create_category_filter(category: str) -> Filter:
    """Фабрика: фильтр привычек по категории (регистр не важен)."""
    if not category:
        raise ValueError("category не может быть пустой")
    normalized = category.strip().lower()

    def category_filter(habits: list[Habit]) -> list[Habit]:
        """Отбирает привычки заданной категории."""
        return [habit for habit in habits
                if str(habit.get("category", "")).strip().lower() == normalized]

    category_filter.__name__ = f"category={normalized}"
    category_filter.__qualname__ = category_filter.__name__
    return category_filter


def create_pipeline(filters: Iterable[Filter]) -> Filter:
    """Фабрика: конвейер, применяющий фильтры слева направо."""
    funcs = list(filters)

    def pipeline(habits: list[Habit]) -> list[Habit]:
        """Применяет все фильтры по порядку и возвращает итоговый список."""
        result = habits
        for func in funcs:
            result = func(result)
        return result

    names = [getattr(func, "__name__", "?") for func in funcs]
    pipeline.__name__ = "pipeline(" + " -> ".join(names) + ")"
    pipeline.__qualname__ = pipeline.__name__
    return pipeline
