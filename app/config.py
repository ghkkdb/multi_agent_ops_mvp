\
from functools import lru_cache
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class Settings:
    app_name: str = os.getenv("APP_NAME", "Multi-Agent Ops Automation")
    database_url: str = os.getenv("DATABASE_URL", "./ops_agent.db")
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock").lower()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    risk_auto_execute_max: str = os.getenv("RISK_AUTO_EXECUTE_MAX", "low").lower()

    @property
    def db_path(self) -> Path:
        return Path(self.database_url).expanduser().resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
