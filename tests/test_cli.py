"""Интеграционные тесты CLI: коды выхода 0/1/2 (бонус ЛР 12: Б3)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    """Запускает main.py в подпроцессе и возвращает результат."""
    return subprocess.run(
        [sys.executable, "main.py", *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def test_help_exits_zero():
    result = run_cli("--help")
    assert result.returncode == 0
    assert "habitcli" in result.stdout


def test_stats_mode_exits_zero():
    result = run_cli("-i", "data/habits.json", "--mode", "stats")
    assert result.returncode == 0
    assert "Всего привычек" in result.stdout


def test_analyze_mode_exits_zero():
    result = run_cli("-i", "data/habits.json", "--mode", "analyze",
                     "--category", "здоровье")
    assert result.returncode == 0
    assert "Привычка" in result.stdout


def test_process_mode_creates_output_file(tmp_path):
    output = tmp_path / "out.json"
    result = run_cli("-i", "data/habits.json", "--mode", "process",
                     "--min-streak", "3", "-o", str(output))
    assert result.returncode == 0
    assert output.exists()


def test_missing_input_exits_one():
    result = run_cli("-i", "data/missing.json", "--mode", "stats")
    assert result.returncode == 1
    assert "Ошибка" in result.stdout


def test_invalid_mode_exits_two():
    result = run_cli("-i", "data/habits.json", "--mode", "wrong")
    assert result.returncode == 2


def test_profile_mode_exits_zero():
    result = run_cli("-i", "data/habits.json", "--mode", "profile")
    assert result.returncode == 0
    assert "cProfile" in result.stdout
