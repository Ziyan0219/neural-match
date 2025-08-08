import os
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    redis_url: str = Field(..., env="REDIS_URL")
    
    # API Keys
    anthropic_api_key: str = Field(..., env="ANTHROPIC_API_KEY")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    semantic_scholar_api_key: Optional[str] = Field(None, env="SEMANTIC_SCHOLAR_API_KEY")
    
    # LinkedIn Credentials
    linkedin_username: Optional[str] = Field(None, env="LINKEDIN_USERNAME")
    linkedin_password: Optional[str] = Field(None, env="LINKEDIN_PASSWORD")
    
    # Rate Limiting
    daily_connection_limit: int = Field(20, env="DAILY_CONNECTION_LIMIT")
    min_delay_seconds: int = Field(120, env="MIN_DELAY_SECONDS")
    max_delay_seconds: int = Field(300, env="MAX_DELAY_SECONDS")
    
    # Celery
    celery_broker_url: str = Field(..., env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., env="CELERY_RESULT_BACKEND")
    
    # Application
    debug: bool = Field(False, env="DEBUG")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    secret_key: str = Field(..., env="SECRET_KEY")
    
    # Compliance
    respect_robots_txt: bool = Field(True, env="RESPECT_ROBOTS_TXT")
    user_agent: str = Field(
        "NeuroConnect/1.0 (Neural AI Networking Tool)", 
        env="USER_AGENT"
    )
    
    # Target Search Parameters
    target_companies: List[str] = Field(
        default=[
            "Neuralink", "Meta", "Google", "Microsoft", "OpenAI", 
            "Anthropic", "Brain Corporation", "Kernel", "Paradromics"
        ]
    )
    target_universities: List[str] = Field(
        default=["Carnegie Mellon University", "Stanford", "MIT", "Berkeley"]
    )
    target_keywords: List[str] = Field(
        default=[
            "Brain-Computer Interface", "BCI", "Neural Engineering",
            "Computational Neuroscience", "Machine Learning", "AI",
            "Neurotechnology", "Neural Networks", "Deep Learning"
        ]
    )

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()