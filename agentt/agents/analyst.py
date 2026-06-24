import json
import logging
import requests
import re
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


class AnalystAgent:

    def __init__(self, orchestrator_url: str = "http://localhost:8000"):
        self.orchestrator_url = orchestrator_url
        self.prompt_path = Path("workspace/prompts/analyst.md")
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger("AnalystAgent")
        logger.setLevel(logging.INFO)

        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        # Файловый обработчик
        fh = logging.FileHandler("logs/analyst.log", encoding='utf-8')
        fh.setLevel(logging.INFO)

        # Консольный обработчик
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        logger.addHandler(fh)
        logger.addHandler(ch)

        return logger

    def _load_prompt(self) -> str:
        try:
            with open(self.prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            self.logger.error(f"Prompt file not found: {self.prompt_path}")
            return self._get_default_prompt()

    def _get_default_prompt(self) -> str:
        return """Ты — AI-аналитик. Преобразуй запрос пользователя в структурированное техническое задание.
Ответ должен быть в формате JSON со следующими полями:
- project_name: название проекта
- description: краткое описание
- requirements: список требований
- features: список функциональных возможностей
- tech_stack: рекомендуемый стек технологий
- timeline: оценка времени разработки в днях
- budget_estimate: примерная оценка бюджета (опционально)
- risks: список потенциальных рисков
"""

    def process_request(self, user_query: str) -> Dict[str, Any]:
        try:
            self.logger.info(f"Processing request: {user_query[:100]}...")

            # Загружаем системный промпт
            system_prompt = self._load_prompt()

            response = self._call_llm(system_prompt, user_query)

            validated_response = self._parse_and_validate(response)

            self.logger.info(
                f"Successfully generated project plan for: {validated_response.get('project_name', 'Unknown')}")

            return validated_response

        except Exception as e:
            self.logger.error(f"Error processing request: {str(e)}")
            return {
                "error": str(e),
                "project_name": "Error",
                "description": "Failed to generate project plan",
                "requirements": [],
                "features": [],
                "tech_stack": [],
                "timeline": 0,
                "risks": []
            }

    def _call_llm(self, system_prompt: str, user_query: str) -> str:
        try:
            payload = {
                "model": "llama3.2",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_query}
                ],
                "stream": False,
                "temperature": 0.3
            }

            response = requests.post(
                f"{self.orchestrator_url}/api/generate",
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                self.logger.error(f"LLM API error: {response.status_code}")
                return self._generate_mock_response(user_query)

        except requests.RequestException as e:
            self.logger.error(f"Network error: {str(e)}")
            return self._generate_mock_response(user_query)

    def _generate_mock_response(self, user_query: str) -> str:
        mock_response = {
            "project_name": "AI Assistant",
            "description": f"Проект на основе запроса: {user_query[:50]}...",
            "requirements": [
                "Разработать AI-ассистента",
                "Интеграция с Ollama",
                "Веб-интерфейс"
            ],
            "features": [
                "Обработка естественного языка",
                "Генерация кода",
                "Анализ данных"
            ],
            "tech_stack": [
                "Python 3.11",
                "FastAPI",
                "Ollama",
                "React"
            ],
            "timeline": 30,
            "budget_estimate": 50000,
            "risks": [
                "Сложность интеграции с LLM",
                "Производительность",
                "Безопасность данных"
            ]
        }
        return json.dumps(mock_response, ensure_ascii=False)

    def _parse_and_validate(self, response: str) -> Dict[str, Any]:

        try:
            if isinstance(response, str):
                # Ищем JSON в тексте
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    response = json_match.group()
                data = json.loads(response)
            else:
                data = response

            required_fields = ['project_name', 'description', 'requirements', 'features', 'tech_stack', 'timeline']

            for field in required_fields:
                if field not in data:
                    self.logger.warning(f"Missing required field: {field}")
                    data[field] = self._get_default_value(field)

            # Валидация типов
            if not isinstance(data.get('requirements', []), list):
                data['requirements'] = []

            if not isinstance(data.get('features', []), list):
                data['features'] = []

            if not isinstance(data.get('tech_stack', []), list):
                data['tech_stack'] = []

            if not isinstance(data.get('timeline', 0), (int, float)):
                data['timeline'] = 30

            if data.get('requirements') == [] or data.get('features') == []:
                self._log_invalid_response(response, "Empty requirements or features")

            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing error: {str(e)}")
            self._log_invalid_response(response, f"JSON parsing error: {str(e)}")

            return {
                "project_name": "Unknown Project",
                "description": "Failed to parse response",
                "requirements": [],
                "features": [],
                "tech_stack": [],
                "timeline": 0,
                "risks": []
            }

    def _get_default_value(self, field: str) -> Any:
        defaults = {
            'project_name': 'Неизвестный проект',
            'description': 'Описание отсутствует',
            'requirements': [],
            'features': [],
            'tech_stack': [],
            'timeline': 30,
            'risks': []
        }
        return defaults.get(field, '')

    def _log_invalid_response(self, response: str, error_message: str):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "error": error_message,
            "response": response[:500]
        }

        log_file = Path("logs/invalid_responses.log")
        log_file.parent.mkdir(exist_ok=True)

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')