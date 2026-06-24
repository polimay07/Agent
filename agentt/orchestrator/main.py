
import logging
from typing import Dict, Any
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

from agents.analyst import AnalystAgent
from utils.validator import ResponseValidator


class Orchestrator:

    def __init__(self):
        self.analyst = AnalystAgent()
        self.shared_memory = {}
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger("Orchestrator")
        logger.setLevel(logging.INFO)

        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        logger.addHandler(ch)

        return logger

    def process_request(self, user_query: str) -> Dict[str, Any]:

        self.logger.info("=" * 50)
        self.logger.info(f"📝 Обработка запроса: {user_query[:100]}...")
        self.logger.info("=" * 50)


        self.logger.info("🤖 Агент-аналитик начал работу...")

        try:
            project_plan = self.analyst.process_request(user_query)

            self.shared_memory['project_plan'] = project_plan
            self.shared_memory['user_query'] = user_query

            is_valid, error_msg = ResponseValidator.validate(project_plan)

            if is_valid:
                self.logger.info("✅ Аналитик успешно создал ТЗ")
                self.logger.info(f"📊 Название проекта: {project_plan.get('project_name', 'Unknown')}")
                self.logger.info(f"📋 Требований: {len(project_plan.get('requirements', []))}")
                self.logger.info(f"⚙️ Функций: {len(project_plan.get('features', []))}")
                self.logger.info(f"💻 Технологий: {len(project_plan.get('tech_stack', []))}")
                self.logger.info(f"⏱️ Оценка времени: {project_plan.get('timeline', 0)} дней")
                if 'budget_estimate' in project_plan:
                    self.logger.info(f"💰 Оценка бюджета: {project_plan.get('budget_estimate', 0)} руб.")
            else:
                self.logger.warning(f"⚠️ Ответ не прошел валидацию: {error_msg}")
                self.shared_memory['invalid_response'] = project_plan

            self._display_project_plan(project_plan)

            return project_plan

        except Exception as e:
            self.logger.error(f"❌ Ошибка при обработке запроса: {str(e)}")
            return {"error": str(e)}

    def _display_project_plan(self, plan: Dict[str, Any]):
        print("\n" + "=" * 60)
        print("📋 СТРУКТУРИРОВАННОЕ ТЗ")
        print("=" * 60)

        print(f"\n📌 ПРОЕКТ: {plan.get('project_name', 'Не указано')}")
        print(f"📝 ОПИСАНИЕ: {plan.get('description', 'Не указано')}")

        print(f"\n📋 ТРЕБОВАНИЯ:")
        for i, req in enumerate(plan.get('requirements', []), 1):
            print(f"  {i}. {req}")

        print(f"\n⚙️ ФУНКЦИОНАЛЬНЫЕ ВОЗМОЖНОСТИ:")
        for i, feat in enumerate(plan.get('features', []), 1):
            print(f"  {i}. {feat}")

        print(f"\n💻 ТЕХНОЛОГИЧЕСКИЙ СТЕК:")
        for tech in plan.get('tech_stack', []):
            print(f"  • {tech}")

        print(f"\n⏱️ ОЦЕНКА ВРЕМЕНИ: {plan.get('timeline', 0)} дней")
        if 'budget_estimate' in plan and plan['budget_estimate']:
            print(f"💰 ОЦЕНКА БЮДЖЕТА: {plan.get('budget_estimate', 0)} руб.")

        if plan.get('risks'):
            print(f"\n⚠️ РИСКИ:")
            for risk in plan['risks']:
                print(f"  • {risk}")

        print("\n" + "=" * 60)



def interactive_mode():
    orchestrator = Orchestrator()

    print("\n" + "=" * 60)
    print("🏭 ЛОКАЛЬНАЯ ИИ-ФАБРИКА")
    print("=" * 60)
    print("\n📝 Введите описание проекта для создания ТЗ")
    print("💡 Примеры запросов:")
    print("  • Создай веб-приложение для управления задачами")
    print("  • Разработай мобильное приложение для фитнеса")
    print("  • Сделай телеграм-бота для учета расходов")
    print("\n🔧 Команды:")
    print("  • /help - показать справку")
    print("  • /clear - очистить экран")
    print("  • /exit или /quit - выйти")
    print("=" * 60)

    while True:
        try:
            print("\n" + "─" * 60)
            user_input = input("💬 Введите запрос: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['/exit', '/quit', 'exit', 'quit']:
                print("\n👋 До свидания! Спасибо за использование ИИ-Фабрики!")
                break

            if user_input.lower() == '/help':
                print("\n📚 СПРАВКА:")
                print("  Введите описание проекта в свободной форме")
                print("  AI-аналитик преобразует его в структурированное ТЗ")
                print("  Команды: /help, /clear, /exit")
                continue

            if user_input.lower() == '/clear':
                import os
                os.system('cls' if os.name == 'nt' else 'clear')
                continue

            print("\n⏳ Обработка запроса...")
            result = orchestrator.process_request(user_input)

            if 'project_name' in result and result['project_name'] != 'Error':
                save_to_file(result)

        except KeyboardInterrupt:
            print("\n\n👋 До свидания!")
            break
        except Exception as e:
            print(f"\n❌ Ошибка: {str(e)}")


def save_to_file(plan: Dict[str, Any]):
    import json
    from datetime import datetime

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = plan.get('project_name', 'project').replace(' ', '_')
    filename = output_dir / f"{project_name}_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    print(f"\n💾 ТЗ сохранено в файл: {filename}")



def main():
    import sys

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        orchestrator = Orchestrator()
        result = orchestrator.process_request(query)
        if 'project_name' in result and result['project_name'] != 'Error':
            save_to_file(result)
    else:
        interactive_mode()


if __name__ == "__main__":
    main()