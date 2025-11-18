"""
Configuration settings for the chatbot application
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    app_name: str = "chat-bot"
    server_port: int = 8020
    
    # Database - PostgreSQL
    database_url: str
    
    # MongoDB
    mongodb_host: str
    mongodb_port: int = 8228
    mongodb_database: str
    mongodb_username: str
    mongodb_password: str
    mongodb_auth_database: str = "admin"
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Similarity tuning
    similarity_threshold: float = 0.6
    similarity_top_k: int = 3
    similarity_margin: float = 0.07
    
    # Embedding retrieval
    embedding_enabled: bool = False
    embedding_weight: float = 0.6
    embedding_max_candidates: int = 200
    
    # OpenAI
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

