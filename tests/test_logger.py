"""Тесты настройки логирования (бонус ЛР 12: Б2)."""

from __future__ import annotations

import logging

from habitcli.logger import setup_logging


def _console_handler(logger):
    return [handler for handler in logger.handlers
            if isinstance(handler, logging.StreamHandler)
            and not isinstance(handler, logging.FileHandler)][0]


def test_setup_logging_returns_named_logger(tmp_path):
    logger = setup_logging(log_file=tmp_path / "app.log")
    assert logger.name == "habitcli"


def test_console_level_is_info_without_verbose(tmp_path):
    logger = setup_logging(log_file=tmp_path / "app.log")
    assert _console_handler(logger).level == logging.INFO


def test_console_level_is_debug_with_verbose(tmp_path):
    logger = setup_logging(verbose=True, log_file=tmp_path / "app.log")
    assert _console_handler(logger).level == logging.DEBUG


def test_file_handler_appends_not_overwrites(tmp_path):
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file)
    logger = setup_logging(log_file=log_file)
    logger.info("второй запуск")
    text = log_file.read_text(encoding="utf-8")
    assert text.count("Логирование запущено") == 2


def test_debug_and_error_levels_reach_file(tmp_path):
    logger = setup_logging(verbose=True, log_file=tmp_path / "app.log")
    logger.debug("отладка")
    logger.error("сбой")
    text = (tmp_path / "app.log").read_text(encoding="utf-8")
    assert "DEBUG" in text and "ERROR" in text
