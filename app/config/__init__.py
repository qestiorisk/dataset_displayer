from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    database_url: str = "sqlite:///./datasets_displayer.db"
    
    # Server
    app_name: str = "Datasets Displayer API"
    debug: bool = True
    
    # Dataset sources
    huggingface_cache_dir: Optional[str] = None
    max_dataset_size_mb: int = 1000  # Maximum dataset size to load
    
    # Dataset downloads
    default_dataset: str = "HuggingFaceH4/Multilingual-Thinking"
    default_original_dir: str = "./datasets/original"
    default_log_dir: str = "./logs"
    
    # API settings
    items_per_page: int = 50
    max_items_per_page: int = 1000
    
    class Config:
        env_file = ".env"


settings = Settings()