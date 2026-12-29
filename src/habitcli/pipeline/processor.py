"""Конвейер: загрузка -> фильтрация -> метрики -> сохранение.

``PipelineProcessor`` связывает фабрики фильтров и класс-анализатор.
Внутри пакета не используется печать в консоль: всё сообщение
о работе выводится через модуль logging (требование ЛР 11).
"""

from __future__ import annotations

from collections.abc import Iterable

from ..analyzers.analyzer import HabitTracker
from ..decorators.tools import log_calls
from ..factories.transformers import Filter
from ..logger import get_logger

logger = get_logger("pipeline")


class PipelineProcessor:
    """Конвейер обработки привычек.

    Собирает фильтры в очередь и одним вызовом ``run`` прогоняет данные
    от загрузки JSON до сохранения результата.
    """

    def __init__(self, filters: "Iterable[Filter] | None" = None) -> None:
        self._filters: list[Filter] = list(filters or [])
        self._tracker: "HabitTracker | None" = None
        self._history: list[str] = []

    def add_filter(self, func: Filter) -> "PipelineProcessor":
        """Добавляет фильтр в конец очереди (цепочка методов)."""
        self._filters.append(func)
        return self

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self):
        return iter(self._filters)

    @log_calls
    def run(self, input_path: "str | object",
            output_path: "str | object | None" = None) -> HabitTracker:
        """Загружает данные, применяет фильтры, сохраняет результат.

        Args:
            input_path: путь к JSON со списком привычек.
            output_path: путь для отфильтрованного результата (опционально).

        Returns:
            HabitTracker с отфильтрованными привычками.
        """
        tracker = HabitTracker.from_json(input_path)
        logger.info("Загружено %d привычек из %s", len(tracker), input_path)

        for func in self._filters:
            tracker = tracker(func)

        self._tracker = tracker
        self._history = tracker.history()

        if output_path is not None:
            tracker.to_json(output_path)
            logger.info("Результат сохранён в %s", output_path)

        logger.info("Конвейер завершён: применено фильтров — %d", len(self._filters))
        return tracker

    def stats(self) -> dict:
        """Возвращает статистику по последнему запуску конвейера.

        Raises:
            RuntimeError: если конвейер ещё не запускался.
        """
        if self._tracker is None:
            raise RuntimeError("Конвейер ещё не запускался: сначала вызовите run()")
        return self._tracker.statistics()

    def history(self) -> list[str]:
        """Имена фильтров, применённых при последнем запуске."""
        return list(self._history)
