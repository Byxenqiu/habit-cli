#!/usr/bin/env python3
"""HabitCLI — точка входа консольного трекера привычек.

Режимы работы:
    process  — применить фильтры и сохранить результат в --output;
    analyze  — сводка по каждой привычке (серия, процент цели);
    stats    — агрегированная статистика;
    profile  — профилирование через cProfile и timeit.

Коды выхода: 0 — успех, 1 — ошибка входных данных, 2 — ошибка
аргументов командной строки, 3 — непредвиденная ошибка.
"""

from __future__ import annotations

import argparse
import cProfile
import io
import pstats
import sys
import timeit
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from habitcli import (  # noqa: E402
    HabitTracker,
    PipelineProcessor,
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
    setup_logging,
)
from habitcli.factories.transformers import (  # noqa: E402
    longest_run_naive,
    longest_run_set,
)
from habitcli.logger import get_logger  # noqa: E402

logger = get_logger("main")

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_UNEXPECTED = 3


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="habitcli",
        description="Трекер привычек: фильтрация, анализ и статистика.",
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к JSON-файлу со списком привычек")
    parser.add_argument("-o", "--output", default="data/output.json",
                        help="путь для сохранения результата (режим process)")
    parser.add_argument("--mode", required=True,
                        choices=["process", "analyze", "stats", "profile"],
                        help="режим работы утилиты")
    parser.add_argument("--min-streak", type=int, default=0,
                        help="минимальная серия подряд идущих дней (режим process)")
    parser.add_argument("--min-per-week", type=int, default=0,
                        help="минимум выполнений за последние 7 дней (режим process)")
    parser.add_argument("--category", default="",
                        help="категория привычек (режимы process и analyze)")
    parser.add_argument("--verbose", action="store_true",
                        help="подробный уровень логирования (DEBUG)")
    return parser


def build_filters(args: argparse.Namespace) -> list:
    """Собирает список фильтров по аргументам командной строки."""
    filters = []
    if args.min_streak > 0:
        filters.append(create_streak_filter(args.min_streak))
    if args.min_per_week > 0:
        filters.append(create_frequency_filter(args.min_per_week))
    if args.category:
        filters.append(create_category_filter(args.category))
    return filters


def run_process(args: argparse.Namespace) -> int:
    """Режим process: конвейер загрузка -> фильтрация -> сохранение."""
    pipeline = PipelineProcessor(build_filters(args))
    tracker = pipeline.run(args.input, args.output)
    stats = tracker.statistics()
    print(f"Отфильтровано привычек: {len(tracker)}")
    print(f"Средний процент выполнения цели: {stats['avg_completion_percent']}%")
    print(f"Лучшая серия: {stats['best_streak']} дн.")
    print(f"Результат сохранён: {args.output}")
    return EXIT_OK


def run_analyze(args: argparse.Namespace) -> int:
    """Режим analyze: сводка по каждой привычке."""
    tracker = HabitTracker.from_json(args.input)
    filters = build_filters(args)
    for func in filters:
        tracker = tracker(func)
    report = tracker.week_report()
    if not report:
        print("Привычек по заданным фильтрам не найдено.")
        return EXIT_OK
    header = f"{'Привычка':<22}{'Категория':<14}{'Вып.':>5}{'Цель':>6}{'%':>8}{'Серия':>7}"
    print(header)
    print("-" * len(header))
    streak_by_name = {habit.get("name", "?"): streak for habit, streak in _streaks(tracker)}
    for item in report:
        print(f"{item['name']:<22}{item['category']:<14}"
              f"{item['done']:>5}{item['goal']:>6}{item['percent']:>7.1f}%"
              f"{streak_by_name.get(item['name'], 0):>7}")
    return EXIT_OK


def _streaks(tracker: HabitTracker):
    """Серии дней для каждой привычки трекера."""
    from habitcli.factories.transformers import current_streak
    return [(habit, current_streak(habit)) for habit in tracker.habits]


def run_stats(args: argparse.Namespace) -> int:
    """Режим stats: агрегированная статистика."""
    tracker = HabitTracker.from_json(args.input)
    stats = tracker.statistics()
    print(f"Всего привычек: {stats['total_habits']}")
    print(f"Всего выполнений за неделю: {stats['total_completions']}")
    print(f"Средний процент выполнения цели: {stats['avg_completion_percent']}%")
    print(f"Лучшая серия: {stats['best_streak']} дн.")
    print("Распределение по категориям:")
    for category, count in stats["categories"].items():
        print(f"  {category}: {count}")
    return EXIT_OK


def run_profile(args: argparse.Namespace) -> int:
    """Режим profile: cProfile (топ-5) и timeit (2 функции)."""
    tracker = HabitTracker.from_json(args.input)

    profiler = cProfile.Profile()
    profiler.enable()
    stats = tracker.statistics()
    profiler.disable()
    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).sort_stats("cumulative").print_stats(5)
    print("=== cProfile: топ-5 функций ===")
    print(stream.getvalue())

    habits = tracker.habits
    number = 200
    time_fast = timeit.timeit(
        lambda: sum(longest_run_set(h.get("dates", [])) for h in habits),
        number=number,
    )
    time_naive = timeit.timeit(
        lambda: sum(longest_run_naive(h.get("dates", [])) for h in habits),
        number=number,
    )
    print(f"=== timeit: {number} проходов по {len(habits)} привычкам ===")
    print(f"оптимизированный поиск серии (множество): {time_fast:.4f} с")
    print(f"наивный поиск серии (перебор):             {time_naive:.4f} с")
    pipeline = PipelineProcessor([create_streak_filter(2)])
    number_modes = 30

    def avg_seconds(func):
        start = timeit.default_timer()
        for _ in range(number_modes):
            func()
        return (timeit.default_timer() - start) / number_modes

    process_time = avg_seconds(lambda: pipeline.run(args.input))
    analyze_time = avg_seconds(
        lambda: HabitTracker.from_json(args.input).week_report())
    stats_time = avg_seconds(
        lambda: HabitTracker.from_json(args.input).statistics())

    print(f"=== Сравнение режимов по времени (среднее за {number_modes} запусков) ===")
    print(f"process (конвейер с фильтром streak>=2): {process_time * 1000:.2f} мс")
    print(f"analyze (сводка по привычкам):           {analyze_time * 1000:.2f} мс")
    print(f"stats (агрегированная статистика):       {stats_time * 1000:.2f} мс")

    print("Рекомендация: множественный поиск серии O(n) уже применён вместо "
          "наивного O(n^2); следующий шаг — кэширование расчётов "
          "внутри одного запуска (декоратор cache_result уже используется "
          "в функции процента выполнения цели).")
    print(f"Статистика: {stats}")
    return EXIT_OK


def main(argv: "list[str] | None" = None) -> int:
    """Главная функция CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(verbose=args.verbose)
    handlers = {
        "process": run_process,
        "analyze": run_analyze,
        "stats": run_stats,
        "profile": run_profile,
    }
    try:
        return handlers[args.mode](args)
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Ошибка входных данных: %s", exc)
        print(f"Ошибка: {exc}")
        return EXIT_INPUT_ERROR
    except Exception as exc:  # noqa: BLE001
        logger.exception("Непредвиденная ошибка")
        print(f"Непредвиденная ошибка: {exc}")
        return EXIT_UNEXPECTED


if __name__ == "__main__":
    sys.exit(main())
