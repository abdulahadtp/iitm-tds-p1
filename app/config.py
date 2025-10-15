from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    student_secret: str
    github_token: str
    llm_api_key: str
    llm_provider: str = "openai"
    github_username: str
    
    # Optional settings
    log_level: str = "INFO"
    max_retries: int = 5
    github_pages_wait_time: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()