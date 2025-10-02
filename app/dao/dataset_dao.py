from typing import List, Optional
from sqlmodel import Session, select
from app.dao.models import Dataset, DatasetStatus, DatasetSource
import json


class DatasetDAO:
    """Data access object for datasets."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_dataset(
        self, 
        name: str, 
        source: DatasetSource, 
        source_path: str,
        description: Optional[str] = None
    ) -> Dataset:
        """Create a new dataset record."""
        dataset = Dataset(
            name=name,
            source=source,
            source_path=source_path,
            description=description
        )
        self.session.add(dataset)
        self.session.commit()
        self.session.refresh(dataset)
        return dataset
    
    def get_dataset_by_id(self, dataset_id: int) -> Optional[Dataset]:
        """Get dataset by ID."""
        return self.session.get(Dataset, dataset_id)
    
    def get_dataset_by_name(self, name: str) -> Optional[Dataset]:
        """Get dataset by name."""
        statement = select(Dataset).where(Dataset.name == name)
        return self.session.exec(statement).first()
    
    def list_datasets(
        self, 
        skip: int = 0, 
        limit: int = 100,
        status: Optional[DatasetStatus] = None,
        source: Optional[DatasetSource] = None
    ) -> List[Dataset]:
        """List datasets with optional filtering."""
        statement = select(Dataset).offset(skip).limit(limit)
        
        if status:
            statement = statement.where(Dataset.status == status)
        if source:
            statement = statement.where(Dataset.source == source)
            
        return list(self.session.exec(statement))
    
    def update_dataset_status(
        self, 
        dataset_id: int, 
        status: DatasetStatus,
        error_message: Optional[str] = None
    ) -> Optional[Dataset]:
        """Update dataset status."""
        dataset = self.get_dataset_by_id(dataset_id)
        if dataset:
            dataset.status = status
            if error_message:
                dataset.error_message = error_message
            self.session.commit()
            self.session.refresh(dataset)
        return dataset
    
    def update_dataset_metadata(
        self,
        dataset_id: int,
        total_rows: Optional[int] = None,
        total_columns: Optional[int] = None,
        size_mb: Optional[float] = None,
        metadata: Optional[dict] = None
    ) -> Optional[Dataset]:
        """Update dataset metadata."""
        dataset = self.get_dataset_by_id(dataset_id)
        if dataset:
            if total_rows is not None:
                dataset.total_rows = total_rows
            if total_columns is not None:
                dataset.total_columns = total_columns
            if size_mb is not None:
                dataset.size_mb = size_mb
            if metadata is not None:
                dataset.metadata_json = json.dumps(metadata)
                
            from datetime import datetime
            dataset.updated_at = datetime.utcnow()
            
            self.session.commit()
            self.session.refresh(dataset)
        return dataset
    
    def delete_dataset(self, dataset_id: int) -> bool:
        """Delete dataset by ID."""
        dataset = self.get_dataset_by_id(dataset_id)
        if dataset:
            self.session.delete(dataset)
            self.session.commit()
            return True
        return False