"""Настройка логирования проекта (ЛР 11).

Модуль создаёт логгер ``habitcli`` с двумя обработчиками:
консольный (уровень зависит от флага ``--verbose``) и файловый
``data/app.log`` (всегда DEBUG, дозапись, не перезапись).
"""

from __future__ import annotations

import logging
import pathlib

LOG_DIR = pathlib.Path("data")
LOG_FILE = LOG_DIR / "app.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_NAME = "habitcli"


def setup_logging(verbose: bool = False,
                  log_file: "str | pathlib.Path" = LOG_FILE) -> logging.Logger:
    """Настраивает логгер: консоль + файл, возвращает готовый логгер.

    Args:
        verbose: если True — консоль получает DEBUG, иначе INFO.
        log_file: путь к файлу журнала (по умолчанию data/app.log).

    Returns:
        Настроенный логгер ``habitcli``.
    """
    log_path = pathlib.Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOG_NAME)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    formatter = logging.Formatter(LOG_FORMAT)

    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(formatter)
    logger.addHandler(console)

    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.info("Логирование запущено (verbose=%s)", verbose)
    return logger


def get_logger(name: "str | None" = None) -> logging.Logger:
    """Возвращает дочерний логгер проекта."""
    if name is None:
        return logging.getLogger(LOG_NAME)
    return logging.getLogger(f"{LOG_NAME}.{name}")
