from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session
from typing import Optional, List

from app.dao.database import get_session
from app.dao.models import DatasetStatus, DatasetSource
from app.service.dataset_service import DatasetService
from app.schemas.dataset import (
    DatasetCreate, 
    DatasetOut, 
    DatasetList, 
    DatasetPreview, 
    DatasetInfo,
    LoadDatasetRequest
)
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/datasets")


def get_dataset_service(session: Session = Depends(get_session)) -> DatasetService:
    """Dependency to get DatasetService instance."""
    return DatasetService(session)


@router.post("/", response_model=DatasetOut)
async def create_dataset(
    dataset: DatasetCreate,
    service: DatasetService = Depends(get_dataset_service)
):
    """Create a new dataset record."""
    try:
        return service.create_dataset(dataset)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/load", response_model=DatasetOut)
async def load_dataset_from_source(
    request: LoadDatasetRequest,
    service: DatasetService = Depends(get_dataset_service)
):
    """Create and load a dataset from source in one step."""
    try:
        # First create the dataset record
        dataset_create = DatasetCreate(
            name=request.name,
            source=request.source,
            source_path=request.source_path,
            description=request.description
        )
        dataset = service.create_dataset(dataset_create)
        
        # Then load it
        loaded_dataset = service.load_dataset(dataset.id, max_rows=request.max_rows)
        return loaded_dataset
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/", response_model=DatasetList)
async def list_datasets(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(50, ge=1, le=1000, description="Number of items to return"),
    status: Optional[DatasetStatus] = Query(None, description="Filter by status"),
    source: Optional[DatasetSource] = Query(None, description="Filter by source"),
    service: DatasetService = Depends(get_dataset_service)
):
    """List datasets with optional filtering."""
    try:
        return service.list_datasets(
            skip=skip,
            limit=limit,
            status=status,
            source=source
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{dataset_id}", response_model=DatasetOut)
async def get_dataset(
    dataset_id: int,
    service: DatasetService = Depends(get_dataset_service)
):
    """Get dataset by ID."""
    try:
        dataset = service.get_dataset(dataset_id)
        if not dataset:
            raise HTTPException(status_code=404, detail="Dataset not found")
        return dataset
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/{dataset_id}/load", response_model=DatasetOut)
async def load_existing_dataset(
    dataset_id: int,
    max_rows: Optional[int] = Query(None, ge=1, description="Maximum number of rows to load"),
    service: DatasetService = Depends(get_dataset_service)
):
    """Load an existing dataset from its source."""
    try:
        return service.load_dataset(dataset_id, max_rows=max_rows)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{dataset_id}/preview", response_model=DatasetPreview)
async def get_dataset_preview(
    dataset_id: int,
    sample_size: int = Query(10, ge=1, le=100, description="Number of sample rows to return"),
    service: DatasetService = Depends(get_dataset_service)
):
    """Get a preview of dataset rows."""
    try:
        return service.get_dataset_preview(dataset_id, sample_size=sample_size)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{dataset_id}/info", response_model=DatasetInfo)
async def get_dataset_info(
    dataset_id: int,
    service: DatasetService = Depends(get_dataset_service)
):
    """Get detailed dataset information including column types and statistics."""
    try:
        return service.get_dataset_info(dataset_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/{dataset_id}", response_model=SuccessResponse)
async def delete_dataset(
    dataset_id: int,
    service: DatasetService = Depends(get_dataset_service)
):
    """Delete dataset by ID."""
    try:
        success = service.delete_dataset(dataset_id)
        if not success:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        return SuccessResponse(
            success=True,
            message=f"Dataset {dataset_id} deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/{dataset_id}/clear-cache", response_model=SuccessResponse)
async def clear_dataset_cache(
    dataset_id: int,
    service: DatasetService = Depends(get_dataset_service)
):
    """Clear dataset cache."""
    try:
        service.clear_cache(dataset_id)
        return SuccessResponse(
            success=True,
            message=f"Cache cleared for dataset {dataset_id}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")