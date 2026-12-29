#!/usr/bin/env bash
# Примеры запуска HabitCLI (см. README.md)
set -e

echo "=== Режим stats ==="
python main.py -i data/habits.json --mode stats

echo "=== Режим analyze: категория здоровье ==="
python main.py -i data/habits.json --mode analyze --category здоровье

echo "=== Режим process: серия >= 3 дней ==="
python main.py -i data/habits.json --mode process --min-streak 3 -o data/output.json

echo "=== Режим profile ==="
python main.py -i data/habits.json --mode profile
