# config.py
# Centralized configuration management for the application.

import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# --- Environment Variable Loading ---
# Load environment variables from a .env file located in the project's root directory.
# This allows for easy configuration management without hardcoding sensitive information.
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

# --- Settings Management ---
# Use Pydantic's BaseSettings to define and validate application settings.
# This provides type hints, validation, and default values for all configuration options.
class Settings(BaseSettings):
    """
    Defines all configuration settings for the application, loaded from environment variables.
    """
    # --- API Configuration ---
    API_V1_STR: str = "/api/v1"  # The versioned prefix for all API routes.
    PROJECT_NAME: str = "AI Diary Friend"  # The name of the project.
    
    # --- Security ---
    # It is crucial to change the default secret key in a production environment.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # Access tokens expire after 7 days.
    
    # --- Gemini API ---
    # Configuration for the Google Gemini API, used for AI-powered features.
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")  # The API key for accessing Gemini.
    GEMINI_MODEL: str = "gemini-1.5-flash"  # The specific Gemini model to use for generation tasks.
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"  # The model for generating text embeddings.
    
    # --- Database Configuration ---
    # Configuration for the primary PostgreSQL database, managed via Supabase.
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/diary_db")
    
    # --- Redis Configuration ---
    # Configuration for the Redis server, used for caching and session management.
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    REDIS_EXPIRE_TIME: int = 86400  # Default expiration time for cached items (24 hours).
    
    # --- ChromaDB Configuration ---
    # Configuration for the ChromaDB vector database.
    ANONYMIZED_TELEMETRY: bool = False  # Disable ChromaDB's telemetry to protect user privacy.
    
    # --- Vector Database ---
    CHROMA_PERSIST_DIRECTORY: str = "./data/chroma"  # The directory to persist ChromaDB data.
    CHROMA_COLLECTION_NAME: str = "diary_memories"  # The name of the collection for diary entries.
    
    # --- CORS Configuration ---
    # A list of allowed origins for Cross-Origin Resource Sharing (CORS).
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001", 
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]
    
    # --- Application-Specific Settings ---
    MAX_CONVERSATION_HISTORY: int = 20  # The maximum number of messages to store in the conversation history.
    MAX_MEMORY_RESULTS: int = 5  # The maximum number of relevant memories to retrieve for a query.
    EMOTION_INTENSITY_THRESHOLD: int = 7  # The threshold for considering an emotion as high intensity.
    
    class Config:
        """
        Pydantic configuration class.
        """
        case_sensitive = True  # Ensure that environment variable names are case-sensitive.
        env_file = "../../.env"  # Specify the path to the .env file.

# --- Singleton Instance ---
# Create a single, globally accessible instance of the Settings class.
settings = Settings()