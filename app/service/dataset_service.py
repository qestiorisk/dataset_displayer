from typing import List, Optional, Dict, Any
from sqlmodel import Session
import pandas as pd
from datetime import datetime

from app.dao.dataset_dao import DatasetDAO
from app.dao.models import Dataset, DatasetStatus, DatasetSource
from app.service.loader_service import LoaderService
from app.schemas.dataset import DatasetCreate, DatasetOut, DatasetList, DatasetPreview, DatasetInfo
from app.config.settings import settings


class DatasetService:
    """Service for dataset operations."""
    
    def __init__(self, session: Session):
        self.dao = DatasetDAO(session)
        self.loader = LoaderService()
        self._dataset_cache: Dict[int, pd.DataFrame] = {}
    
    def create_dataset(self, dataset_data: DatasetCreate) -> DatasetOut:
        """Create a new dataset record."""
        # Check if dataset with same name exists
        existing = self.dao.get_dataset_by_name(dataset_data.name)
        if existing:
            raise ValueError(f"Dataset with name '{dataset_data.name}' already exists")
        
        dataset = self.dao.create_dataset(
            name=dataset_data.name,
            source=dataset_data.source,
            source_path=dataset_data.source_path,
            description=dataset_data.description
        )
        
        return DatasetOut.from_orm(dataset)
    
    def load_dataset(self, dataset_id: int, max_rows: Optional[int] = None) -> DatasetOut:
        """Load dataset from its source."""
        dataset = self.dao.get_dataset_by_id(dataset_id)
        if not dataset:
            raise ValueError(f"Dataset with ID {dataset_id} not found")
        
        try:
            # Update status to loading
            self.dao.update_dataset_status(dataset_id, DatasetStatus.LOADING)
            
            # Load the dataset
            df, metadata = self.loader.load_dataset(
                source=dataset.source,
                source_path=dataset.source_path,
                max_rows=max_rows or settings.max_dataset_size_mb * 1000  # rough estimate
            )
            
            # Calculate size
            size_mb = self.loader.calculate_dataframe_size_mb(df)
            
            # Check size limit
            if size_mb > settings.max_dataset_size_mb:
                raise ValueError(f"Dataset too large: {size_mb:.2f}MB > {settings.max_dataset_size_mb}MB")
            
            # Update dataset metadata
            updated_dataset = self.dao.update_dataset_metadata(
                dataset_id=dataset_id,
                total_rows=len(df),
                total_columns=len(df.columns),
                size_mb=size_mb,
                metadata=metadata
            )
            
            # Cache the DataFrame
            self._dataset_cache[dataset_id] = df
            
            # Update status to loaded
            self.dao.update_dataset_status(dataset_id, DatasetStatus.LOADED)
            updated_dataset.loaded_at = datetime.utcnow()
            
            return DatasetOut.from_orm(updated_dataset)
            
        except Exception as e:
            # Update status to error
            self.dao.update_dataset_status(
                dataset_id, 
                DatasetStatus.ERROR, 
                error_message=str(e)
            )
            raise RuntimeError(f"Failed to load dataset: {str(e)}")
    
    def get_dataset(self, dataset_id: int) -> Optional[DatasetOut]:
        """Get dataset by ID."""
        dataset = self.dao.get_dataset_by_id(dataset_id)
        return DatasetOut.from_orm(dataset) if dataset else None
    
    def list_datasets(
        self,
        skip: int = 0,
        limit: int = 50,
        status: Optional[DatasetStatus] = None,
        source: Optional[DatasetSource] = None
    ) -> DatasetList:
        """List datasets with optional filtering."""
        datasets = self.dao.list_datasets(
            skip=skip,
            limit=min(limit, settings.max_items_per_page),
            status=status,
            source=source
        )
        
        # Get total count (simplified - in production, use a separate count query)
        total_datasets = self.dao.list_datasets(status=status, source=source)
        
        return DatasetList(
            datasets=[DatasetOut.from_orm(d) for d in datasets],
            total=len(total_datasets),
            skip=skip,
            limit=limit
        )
    
    def get_dataset_preview(
        self, 
        dataset_id: int, 
        sample_size: int = 10
    ) -> DatasetPreview:
        """Get a preview of dataset rows."""
        dataset = self.dao.get_dataset_by_id(dataset_id)
        if not dataset:
            raise ValueError(f"Dataset with ID {dataset_id} not found")
        
        if dataset.status != DatasetStatus.LOADED:
            raise ValueError(f"Dataset is not loaded. Current status: {dataset.status}")
        
        # Get DataFrame from cache or load it
        if dataset_id not in self._dataset_cache:
            self.load_dataset(dataset_id)
        
        df = self._dataset_cache[dataset_id]
        
        # Get sample rows
        sample_df = df.head(sample_size)
        
        # Convert to list of dictionaries
        rows = sample_df.to_dict('records')
        
        return DatasetPreview(
            dataset_id=dataset_id,
            columns=df.columns.tolist(),
            rows=rows,
            total_rows=len(df),
            sample_size=len(sample_df)
        )
    
    def get_dataset_info(self, dataset_id: int) -> DatasetInfo:
        """Get detailed dataset information."""
        dataset = self.dao.get_dataset_by_id(dataset_id)
        if not dataset:
            raise ValueError(f"Dataset with ID {dataset_id} not found")
        
        if dataset.status != DatasetStatus.LOADED:
            raise ValueError(f"Dataset is not loaded. Current status: {dataset.status}")
        
        # Get DataFrame from cache or load it
        if dataset_id not in self._dataset_cache:
            self.load_dataset(dataset_id)
        
        df = self._dataset_cache[dataset_id]
        
        return DatasetInfo(
            dataset_id=dataset_id,
            name=dataset.name,
            source=dataset.source,
            source_path=dataset.source_path,
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            total_rows=len(df),
            total_columns=len(df.columns),
            size_mb=self.loader.calculate_dataframe_size_mb(df),
            metadata=dataset.metadata
        )
    
    def delete_dataset(self, dataset_id: int) -> bool:
        """Delete dataset and clear cache."""
        # Remove from cache
        if dataset_id in self._dataset_cache:
            del self._dataset_cache[dataset_id]
        
        # Delete from database
        return self.dao.delete_dataset(dataset_id)
    
    def clear_cache(self, dataset_id: Optional[int] = None):
        """Clear dataset cache."""
        if dataset_id:
            if dataset_id in self._dataset_cache:
                del self._dataset_cache[dataset_id]
        else:
            self._dataset_cache.clear()