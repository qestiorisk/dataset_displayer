from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Text
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
import json


class DatasetStatus(str, Enum):
    """Dataset loading status."""
    PENDING = "pending"
    LOADING = "loading"
    LOADED = "loaded"
    ERROR = "error"


class DatasetSource(str, Enum):
    """Dataset source types."""
    HUGGINGFACE = "huggingface"
    LOCAL = "local"
    URL = "url"


class Dataset(SQLModel, table=True):
    """Dataset model for database storage."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    source: DatasetSource
    source_path: str  # HuggingFace dataset name, file path, or URL
    status: DatasetStatus = Field(default=DatasetStatus.PENDING)
    
    # Metadata
    description: Optional[str] = None
    total_rows: Optional[int] = None
    total_columns: Optional[int] = None
    size_mb: Optional[float] = None
    
    # Additional metadata as JSON string
    metadata_json: Optional[str] = Field(default=None)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default=None)
    loaded_at: Optional[datetime] = Field(default=None)
    
    # Error information
    error_message: Optional[str] = None