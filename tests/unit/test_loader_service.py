import pytest
from app.service.loader_service import LoaderService
from app.dao.models import DatasetSource


def test_loader_service_initialization():
    """Test LoaderService initialization."""
    loader = LoaderService()
    assert loader is not None
    
    supported_formats = loader.get_supported_formats()
    assert isinstance(supported_formats, list)
    assert len(supported_formats) > 0
    assert 'csv' in supported_formats


def test_get_supported_formats():
    """Test get_supported_formats method."""
    loader = LoaderService()
    formats = loader.get_supported_formats()
    
    expected_formats = ['csv', 'json', 'parquet', 'xlsx', 'tsv']
    for fmt in expected_formats:
        assert fmt in formats