"""
Application configuration settings
"""
import os
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Application
    app_name: str = "AI Product Recommendation API"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    
    # API
    api_v1_prefix: str = "/api/v1"
    
    # Database
    database_url: str = Field(env="DATABASE_URL", default="postgresql://user:password@localhost:5432/product_recommendation")
    
    # Redis
    redis_url: str = Field(env="REDIS_URL", default="redis://localhost:6379/0")
    
    # Pinecone
    pinecone_api_key: str = Field(env="PINECONE_API_KEY")
    pinecone_index_name: str = Field(default="product-multi-modal", env="PINECONE_INDEX_NAME")
    
    # Security
    secret_key: str = Field(env="SECRET_KEY", default="your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS
    cors_origins: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # ML Models
    clip_model_name: str = "clip-ViT-B-32"
    genai_model_name: str = "gpt2"
    
    # File Upload
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: list = ["image/jpeg", "image/png", "image/jpg"]
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
