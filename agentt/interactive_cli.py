#!/usr/bin/env python
"""
Интерактивный CLI для ИИ-Фабрики с расширенными возможностями
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Добавляем корневую директорию в путь
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

from orchestrator.main import Orchestrator


class InteractiveCLI:
    """Интерактивный CLI с расширенными функциями"""

    def __init__(self):
        self.orchestrator = Orchestrator()
        self.history = []
        self.current_plan = None

    def run(self):
        """Запуск интерактивного режима"""
        self._show_welcome()

        while True:
            try:
                # Показываем подсказку с контекстом
                prompt = self._get_prompt()
                user_input = input(prompt).strip()

                if not user_input:
                    continue

                # Обработка команд
                if self._handle_command(user_input):
                    continue

                # Обработка запроса
                self._process_query(user_input)

            except KeyboardInterrupt:
                print("\n\n👋 До свидания!")
                break
            except Exception as e:
                print(f"\n❌ Ошибка: {str(e)}")

    def _show_welcome(self):
        """Показать приветственное сообщение"""
        print("\n" + "=" * 70)
        print("🏭 ЛОКАЛЬНАЯ ИИ-ФАБРИКА v2.0")
        print("=" * 70)
        print("\n📝 Введите описание проекта, и AI создаст структурированное ТЗ")
        print("\n💡 ПРИМЕРЫ:")
        print("  • Создай веб-приложение для управления задачами с AI")
        print("  • Разработай мобильное приложение для отслеживания привычек")
        print("  • Сделай телеграм-бота для учета личных финансов")
        print("\n🛠️ КОМАНДЫ:")
        print("  /help     - показать справку")
        print("  /clear    - очистить экран")
        print("  /history  - показать историю запросов")
        print("  /save     - сохранить текущее ТЗ в файл")
        print("  /export   - экспортировать ТЗ в Markdown")
        print("  /stats    - показать статистику")
        print("  /exit     - выйти")
        print("=" * 70)

    def _get_prompt(self) -> str:
        """Получить подсказку для ввода"""
        if self.current_plan:
            return f"\n💬 Введите запрос [{self.current_plan.get('project_name', 'Новый проект')}]: "
        return "\n💬 Введите запрос: "

    def _handle_command(self, command: str) -> bool:
        """Обработка команд"""
        cmd = command.lower().strip()

        if cmd in ['/exit', '/quit', 'exit', 'quit']:
            print("\n👋 До свидания! Спасибо за использование ИИ-Фабрики!")
            sys.exit(0)

        if cmd == '/help':
            self._show_help()
            return True

        if cmd == '/clear':
            import os
            os.system('cls' if os.name == 'nt' else 'clear')
            self._show_welcome()
            return True

        if cmd == '/history':
            self._show_history()
            return True

        if cmd == '/save':
            self._save_current_plan()
            return True

        if cmd == '/export':
            self._export_to_markdown()
            return True

        if cmd == '/stats':
            self._show_stats()
            return True

        return False

    def _process_query(self, query: str):
        """Обработка запроса пользователя"""
        print("\n⏳ Обработка запроса...")

        # Сохраняем в историю
        self.history.append({
            'timestamp': datetime.now().isoformat(),
            'query': query
        })

        # Обрабатываем запрос
        result = self.orchestrator.process_request(query)

        if 'error' not in result:
            self.current_plan = result
            print("\n✅ ТЗ успешно создано!")

            # Спрашиваем, сохранить ли
            save_choice = input("\n💾 Сохранить ТЗ в файл? (y/n): ").strip().lower()
            if save_choice in ['y', 'yes', 'да']:
                self._save_current_plan()
        else:
            print(f"\n❌ Ошибка: {result.get('error')}")

    def _show_help(self):
        """Показать справку"""
        print("\n" + "=" * 60)
        print("📚 СПРАВКА")
        print("=" * 60)
        print("\n🎯 КАК ИСПОЛЬЗОВАТЬ:")
        print("  Введите описание проекта в свободной форме")
        print("  AI-аналитик создаст структурированное ТЗ")
        print("\n🛠️ ДОСТУПНЫЕ КОМАНДЫ:")
        print("  /help     - показать эту справку")
        print("  /clear    - очистить экран")
        print("  /history  - показать историю запросов")
        print("  /save     - сохранить текущее ТЗ в JSON файл")
        print("  /export   - экспортировать ТЗ в Markdown")
        print("  /stats    - показать статистику")
        print("  /exit     - выйти")
        print("\n💡 СОВЕТЫ:")
        print("  • Будьте конкретны в описании проекта")
        print("  • Укажите целевую аудиторию")
        print("  • Опишите основные функции")
        print("  • Упомяните предпочтительные технологии")
        print("=" * 60)

    def _show_history(self):
        """Показать историю запросов"""
        if not self.history:
            print("\n📭 История пуста")
            return

        print("\n" + "=" * 60)
        print("📜 ИСТОРИЯ ЗАПРОСОВ")
        print("=" * 60)

        for i, entry in enumerate(self.history[-10:], 1):
            timestamp = entry['timestamp'][:16]
            query = entry['query'][:50] + ('...' if len(entry['query']) > 50 else '')
            print(f"{i}. [{timestamp}] {query}")

        print("=" * 60)

    def _save_current_plan(self):
        """Сохранить текущий план в файл"""
        if not self.current_plan:
            print("\n⚠️ Нет активного ТЗ для сохранения")
            return

        try:
            # Создаем папку
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)

            # Имя файла
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = self.current_plan.get('project_name', 'project').replace(' ', '_')
            filename = output_dir / f"{project_name}_{timestamp}.json"

            # Сохраняем
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.current_plan, f, ensure_ascii=False, indent=2)

            print(f"\n✅ ТЗ сохранено в: {filename}")

        except Exception as e:
            print(f"\n❌ Ошибка сохранения: {str(e)}")

    def _export_to_markdown(self):
        """Экспорт ТЗ в Markdown формат"""
        if not self.current_plan:
            print("\n⚠️ Нет активного ТЗ для экспорта")
            return

        try:
            plan = self.current_plan

            # Создаем Markdown
            md = []
            md.append(f"# {plan.get('project_name', 'Проект')}\n")
            md.append(f"**Описание:** {plan.get('description', 'Не указано')}\n")

            md.append("## Требования\n")
            for req in plan.get('requirements', []):
                md.append(f"- {req}")

            md.append("\n## Функциональные возможности\n")
            for feat in plan.get('features', []):
                md.append(f"- {feat}")

            md.append("\n## Технологический стек\n")
            for tech in plan.get('tech_stack', []):
                md.append(f"- {tech}")

            md.append(f"\n**Оценка времени:** {plan.get('timeline', 0)} дней")

            if 'budget_estimate' in plan and plan['budget_estimate']:
                md.append(f"\n**Оценка бюджета:** {plan.get('budget_estimate', 0)} руб.")

            if plan.get('risks'):
                md.append("\n## Риски\n")
                for risk in plan['risks']:
                    md.append(f"- {risk}")

            # Сохраняем
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = plan.get('project_name', 'project').replace(' ', '_')
            filename = output_dir / f"{project_name}_{timestamp}.md"

            with open(filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(md))

            print(f"\n✅ ТЗ экспортировано в Markdown: {filename}")

        except Exception as e:
            print(f"\n❌ Ошибка экспорта: {str(e)}")

    def _show_stats(self):
        """Показать статистику"""
        print("\n" + "=" * 60)
        print("📊 СТАТИСТИКА")
        print("=" * 60)

        print(f"\n📝 Всего запросов: {len(self.history)}")

        if self.current_plan:
            plan = self.current_plan
            print(f"\n📌 Текущий проект: {plan.get('project_name', 'Не указано')}")
            print(f"📋 Требований: {len(plan.get('requirements', []))}")
            print(f"⚙️ Функций: {len(plan.get('features', []))}")
            print(f"💻 Технологий: {len(plan.get('tech_stack', []))}")
            print(f"⏱️ Оценка времени: {plan.get('timeline', 0)} дней")
            if 'budget_estimate' in plan:
                print(f"💰 Бюджет: {plan.get('budget_estimate', 0)} руб.")

        print("\n" + "=" * 60)


def main():
    """Точка входа"""
    cli = InteractiveCLI()
    cli.run()


if __name__ == "__main__":
    main()