# HabitCLI — консольный трекер привычек

Итоговый проект первого семестра (ИКМ). Предметная область: **Трекер привычек**.
Утилита читает список привычек из JSON, фильтрует их фабриками-замыканиями,
считает серии (streak) и проценты выполнения недельных целей, сохраняет
результат и ведёт журнал работы.

## Структура каталогов

```
habit-cli/
├── main.py                  # точка входа — CLI (argparse)
├── README.md
├── REPORT.md                # отчёт по проекту
├── LICENSE                  # MIT
├── requirements.txt
├── .gitignore
├── data/
│   ├── habits.json          # пример входных данных (коммитится)
│   ├── output.json          # результат режима process (в .gitignore)
│   └── app.log              # журнал (в .gitignore)
├── examples/
│   └── demo_usage.sh        # примеры запуска
├── src/habitcli/
│   ├── __init__.py          # реэкспорт + __version__
│   ├── logger.py            # setup_logging: консоль + data/app.log
│   ├── factories/transformers.py   # фабрики-замыкания (ЛР 8)
│   ├── decorators/tools.py         # @log_calls, @count_calls, @retry, @cache_result, @measure_time
│   ├── analyzers/analyzer.py       # HabitTracker: classmethod'ы, магические методы
│   └── pipeline/processor.py       # конвейер: загрузка -> фильтрация -> метрики -> сохранение
└── tests/                   # 91 тест pytest (7 файлов + conftest)
```

## Формат входного файла

`data/habits.json` — JSON-список словарей:

```json
[
  {
    "name": "Утренняя зарядка",
    "category": "здоровье",
    "goal_per_week": 7,
    "dates": ["2026-12-28", "2026-12-29"]
  }
]
```

* `name` — название привычки;
* `category` — категория (здоровье, развитие, быт и т. п.);
* `goal_per_week` — сколько раз в неделю планируется выполнять;
* `dates` — список дат выполнения в формате `YYYY-MM-DD`.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Внешних зависимостей у самого приложения нет — только стандартная библиотека.
`pytest` и `coverage` нужны для тестов.

## Примеры запуска

```bash
# агрегированная статистика по всем привычкам
python main.py -i data/habits.json --mode stats

# сводка по привычкам категории «здоровье»
python main.py -i data/habits.json --mode analyze --category здоровье

# отфильтровать привычки с серией от 3 дней и сохранить результат
python main.py -i data/habits.json --mode process --min-streak 3 -o data/output.json

# профилирование: cProfile + timeit + сравнение режимов
python main.py -i data/habits.json --mode profile

# подробный журнал (DEBUG в консоль)
python main.py -i data/habits.json --mode stats --verbose
```

Коды выхода: `0` — успех, `1` — ошибка входных данных, `2` — ошибка аргументов,
`3` — непредвиденная ошибка.

## Аргументы CLI

| Аргумент | Описание |
|---|---|
| `-i, --input` | путь к JSON-файлу с привычками (обязательный) |
| `-o, --output` | путь для сохранения отфильтрованных привычек (режим `process`) |
| `--mode` | режим работы: `process`, `analyze`, `stats`, `profile` |
| `--min-streak` | минимальная серия подряд идущих дней (режим `process`) |
| `--min-per-week` | минимум выполнений за последние 7 дней (режим `process`) |
| `--category` | фильтр по категории (режимы `process`, `analyze`) |
| `--verbose` | уровень DEBUG в консоли (иначе INFO) |
| `-h, --help` | справка |

## Тестирование

```bash
pytest tests/ -v
```

91 тест: фабрики (28), декораторы (16), анализатор (17), конвейер (8),
граничные случаи (10), логирование (5), CLI-интеграция (7).
Используются фикстуры `@pytest.fixture`, параметризация
`@pytest.mark.parametrize` и `pytest.raises`.

## Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html   # htmlcov/index.html
```

Покрытие пакета `src/habitcli` — 98% (требование — не менее 70%).

## Профилирование

```bash
python main.py -i data/habits.json --mode profile
```

Выводит топ-5 функций cProfile, сравнение наивного и оптимизированного
поиска серии через timeit и сравнение режимов по времени.

## Возможные доработки

Напоминания о привычках
Веб-интерфейс

## Автор

* Автор: Осташева Анастасия
* Группа: ИТ-2
* Репозиторий: https://github.com/Byxenqiu/habit-cli.git
