"""
Configuration module for Book Assistant
Loads environment variables and provides configuration settings
"""
import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    # Groq API Configuration
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    
    # FastAPI Configuration
    fastapi_host: str = os.getenv("FASTAPI_HOST", "127.0.0.1")
    fastapi_port: int = int(os.getenv("FASTAPI_PORT", "8000"))
    
    # Vector Store Configuration
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", "./vectordb")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Data Configuration
    books_data_path: str = os.getenv("BOOKS_DATA_PATH", "./data/books.json")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Create global settings instance
settings = Settings()

# Validate critical settings
if not settings.groq_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables. Please set it in .env file")