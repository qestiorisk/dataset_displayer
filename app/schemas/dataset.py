from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.dao.models import DatasetStatus, DatasetSource


class DatasetBase(BaseModel):
    """Base dataset schema."""
    name: str
    source: DatasetSource
    source_path: str
    description: Optional[str] = None


class DatasetCreate(DatasetBase):
    """Schema for creating a dataset."""
    pass


class DatasetUpdate(BaseModel):
    """Schema for updating a dataset."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[DatasetStatus] = None


class DatasetOut(DatasetBase):
    """Dataset output schema."""
    id: int
    status: DatasetStatus
    total_rows: Optional[int] = None
    total_columns: Optional[int] = None
    size_mb: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    loaded_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True
    
    @classmethod
    def from_orm(cls, obj):
        """Create from ORM object with JSON deserialization."""
        data = obj.__dict__.copy()
        # Handle metadata JSON deserialization
        if hasattr(obj, 'metadata_json') and obj.metadata_json:
            try:
                import json
                data['metadata'] = json.loads(obj.metadata_json)
            except json.JSONDecodeError:
                data['metadata'] = None
        else:
            data['metadata'] = None
        return cls(**data)


class DatasetList(BaseModel):
    """Dataset list response schema."""
    datasets: List[DatasetOut]
    total: int
    skip: int
    limit: int


class DatasetPreview(BaseModel):
    """Dataset preview schema."""
    dataset_id: int
    columns: List[str]
    rows: List[Dict[str, Any]]
    total_rows: int
    sample_size: int


class DatasetInfo(BaseModel):
    """Dataset information schema."""
    dataset_id: int
    name: str
    source: DatasetSource
    source_path: str
    columns: List[str]
    dtypes: Dict[str, str]
    total_rows: int
    total_columns: int
    size_mb: float
    metadata: Optional[Dict[str, Any]] = None


class LoadDatasetRequest(BaseModel):
    """Request schema for loading a dataset."""
    name: str
    source: DatasetSource
    source_path: str
    description: Optional[str] = None
    max_rows: Optional[int] = None  # Limit rows to load