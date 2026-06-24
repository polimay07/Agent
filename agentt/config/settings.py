import os
from pathlib import Path


class Settings:

    BASE_DIR = Path(__file__).parent.parent
    PROMPTS_DIR = BASE_DIR / "workspace" / "prompts"
    LOGS_DIR = BASE_DIR / "logs"

    ORCHESTRATOR_URL = os.getenv("ORCHESTRATOR_URL", "http://localhost:8000")
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3.2")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def ensure_directories(cls):
        cls.PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)