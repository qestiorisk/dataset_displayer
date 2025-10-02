from pydantic import BaseModel
from typing import Optional, Any, Dict, List, Generic, TypeVar

T = TypeVar('T')


class HealthStatus(BaseModel):
    """Health check response schema."""
    status: str
    timestamp: str
    version: str
    database: str


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


class SuccessResponse(BaseModel):
    """Success response schema."""
    success: bool
    message: str
    data: Optional[Any] = None


class PaginationParams(BaseModel):
    """分頁參數"""
    page: int = 1
    page_size: int = 20


class PaginatedResponse(BaseModel, Generic[T]):
    """分頁回應基類"""
    total: int  # 總筆數
    page: int   # 當前頁數
    page_size: int  # 每頁筆數
    total_pages: int  # 總頁數