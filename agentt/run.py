#!/usr/bin/env python
"""
Скрипт для быстрого запуска ИИ-Фабрики в интерактивном режиме
"""

import sys
from pathlib import Path

# Добавляем корневую директорию в путь
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

from orchestrator.main import interactive_mode

if __name__ == "__main__":
    print("🏭 Запуск Локальной ИИ-Фабрики...")
    print("=" * 50)
    interactive_mode()