"""
Configuration management for the OWL AI Agent.
"""
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List, Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Keys
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemma-3-27b-it", env="GEMINI_MODEL")
    google_api_key: str = Field(..., env="GOOGLE_API_KEY") 
    google_cse_id: str = Field(..., env="GOOGLE_CSE_ID")
    php_api_base_url: str = Field(default="http://localhost:8080/api", env="PHP_API_BASE_URL")
    
    # Application Settings
    app_name: str = Field(default="OWL AI Agent", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Agent Configuration
    agent_name: str = Field(default="ProductionOwlAgent", env="AGENT_NAME")
    agent_description: str = Field(
        default="Production-ready OWL AI agent with Gemini LLM and PHP API tools",
        env="AGENT_DESCRIPTION"
    )
    max_iterations: int = Field(default=10, env="MAX_ITERATIONS")
    temperature: float = Field(default=0.7, env="TEMPERATURE")
    
    # Security
    api_key_header: str = Field(default="X-API-Key", env="API_KEY_HEADER")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        env="CORS_ORIGINS"
    )
    
    # Monitoring
    enable_logging: bool = Field(default=True, env="ENABLE_LOGGING")
    log_file_path: str = Field(default="logs/agent.log", env="LOG_FILE_PATH")
    metrics_enabled: bool = Field(default=True, env="METRICS_ENABLED")
    
    @validator('log_level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'Invalid log level. Must be one of {valid_levels}')
        return v.upper()
    
    @validator('cors_origins', pre=True)
    def validate_cors_origins(cls, v):
        if isinstance(v, str):
            # Parse string representation of list
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # Fallback: split by comma
                return [origin.strip() for origin in v.split(',')]
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent.parent


def ensure_log_directory():
    """Ensure log directory exists."""
    log_path = Path(settings.log_file_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)


# Initialize logging directory on import
ensure_log_directory()
