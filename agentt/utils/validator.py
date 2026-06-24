import json
import jsonschema
from typing import Dict, Any, Tuple


class ResponseValidator:
    """Валидатор ответов LLM"""

    # JSON Schema для валидации
    SCHEMA = {
        "type": "object",
        "required": ["project_name", "description", "requirements", "features", "tech_stack", "timeline"],
        "properties": {
            "project_name": {"type": "string", "minLength": 1},
            "description": {"type": "string", "minLength": 10},
            "requirements": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1
            },
            "features": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1
            },
            "tech_stack": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1
            },
            "timeline": {"type": "integer", "minimum": 1, "maximum": 365},
            "budget_estimate": {"type": "integer", "minimum": 0},
            "risks": {
                "type": "array",
                "items": {"type": "string"}
            }
        }
    }

    @classmethod
    def validate(cls, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Валидация данных по JSON Schema

        Returns:
            Tuple[bool, str]: (валидно, сообщение об ошибке)
        """
        try:
            jsonschema.validate(instance=data, schema=cls.SCHEMA)
            return True, "OK"
        except jsonschema.exceptions.ValidationError as e:
            return False, str(e)

    @classmethod
    def sanitize(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        for array_field in ['requirements', 'features', 'tech_stack', 'risks']:
            if array_field in data and isinstance(data[array_field], list):
                data[array_field] = [item for item in data[array_field] if item and isinstance(item, str)]

        # Проверяем наличие обязательных полей
        required_fields = ['project_name', 'description', 'timeline']
        for field in required_fields:
            if field not in data:
                data[field] = '' if field != 'timeline' else 30

        return data