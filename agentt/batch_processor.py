#!/usr/bin/env python
"""
Пакетная обработка запросов из файла
"""

import json
from pathlib import Path
from datetime import datetime
import sys

# Добавляем корневую директорию в путь
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

from orchestrator.main import Orchestrator


class BatchProcessor:
    """Пакетный процессор запросов"""

    def __init__(self):
        self.orchestrator = Orchestrator()
        self.results = []

    def process_from_file(self, filename: str):
        """Обработка запросов из файла"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                queries = [line.strip() for line in f if line.strip()]

            print(f"📋 Найдено {len(queries)} запросов")
            print("=" * 60)

            for i, query in enumerate(queries, 1):
                print(f"\n🔹 Обработка запроса {i}/{len(queries)}:")
                print(f"   {query[:100]}...")

                result = self.orchestrator.process_request(query)
                self.results.append({
                    'query': query,
                    'result': result,
                    'timestamp': datetime.now().isoformat()
                })

                # Пауза между запросами
                if i < len(queries):
                    import time
                    time.sleep(1)

            # Сохраняем результаты
            self.save_results()

        except FileNotFoundError:
            print(f"❌ Файл {filename} не найден")
        except Exception as e:
            print(f"❌ Ошибка: {str(e)}")

    def save_results(self):
        """Сохранение результатов"""
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"batch_results_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)

        print(f"\n✅ Результаты сохранены в: {filename}")


def main():
    """Точка входа"""
    if len(sys.argv) < 2:
        print("Использование: python batch_processor.py queries.txt")
        sys.exit(1)

    processor = BatchProcessor()
    processor.process_from_file(sys.argv[1])


if __name__ == "__main__":
    main()