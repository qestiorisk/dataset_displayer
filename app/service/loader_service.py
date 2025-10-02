import pandas as pd
import datasets
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import os
from app.dao.models import DatasetSource


class LoaderService:
    """Service for loading datasets from various sources."""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self._load_csv,
            'json': self._load_json,
            'jsonl': self._load_jsonl,
            'parquet': self._load_parquet,
            'xlsx': self._load_excel,
            'tsv': self._load_tsv
        }
    
    def load_dataset(
        self, 
        source: DatasetSource, 
        source_path: str,
        max_rows: Optional[int] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Load dataset from various sources.
        
        Returns:
            Tuple of (DataFrame, metadata_dict)
        """
        if source == DatasetSource.HUGGINGFACE:
            return self._load_huggingface_dataset(source_path, max_rows)
        elif source == DatasetSource.LOCAL:
            return self._load_local_file(source_path, max_rows)
        elif source == DatasetSource.URL:
            return self._load_from_url(source_path, max_rows)
        else:
            raise ValueError(f"Unsupported source: {source}")
    
    def _load_huggingface_dataset(
        self, 
        dataset_name: str,
        max_rows: Optional[int] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Load dataset from HuggingFace."""
        try:
            # Load dataset
            dataset = datasets.load_dataset(dataset_name, split='train')
            
            # Convert to pandas DataFrame
            if max_rows:
                dataset = dataset.select(range(min(max_rows, len(dataset))))
            
            df = dataset.to_pandas()
            
            # Prepare metadata
            metadata = {
                'source': 'huggingface',
                'dataset_name': dataset_name,
                'features': str(dataset.features),
                'num_rows': len(dataset),
                'num_columns': len(dataset.column_names),
                'columns': dataset.column_names,
                'cache_files': getattr(dataset, 'cache_files', [])
            }
            
            return df, metadata
            
        except Exception as e:
            raise RuntimeError(f"Failed to load HuggingFace dataset '{dataset_name}': {str(e)}")
    
    def _load_local_file(
        self, 
        file_path: str,
        max_rows: Optional[int] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Load dataset from local file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = path.suffix.lower().lstrip('.')
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        # Load using appropriate method
        df = self.supported_formats[file_extension](str(path), max_rows)
        
        # Prepare metadata
        metadata = {
            'source': 'local',
            'file_path': str(path.absolute()),
            'file_size_mb': path.stat().st_size / (1024 * 1024),
            'file_extension': file_extension,
            'columns': df.columns.tolist(),
            'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()}
        }
        
        return df, metadata
    
    def _load_from_url(
        self, 
        url: str,
        max_rows: Optional[int] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Load dataset from URL."""
        try:
            # Determine file type from URL
            if url.endswith('.csv'):
                df = pd.read_csv(url, nrows=max_rows)
            elif url.endswith('.json'):
                df = pd.read_json(url)
                if max_rows:
                    df = df.head(max_rows)
            elif url.endswith('.parquet'):
                df = pd.read_parquet(url)
                if max_rows:
                    df = df.head(max_rows)
            else:
                # Try CSV as default
                df = pd.read_csv(url, nrows=max_rows)
            
            metadata = {
                'source': 'url',
                'url': url,
                'columns': df.columns.tolist(),
                'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()}
            }
            
            return df, metadata
            
        except Exception as e:
            raise RuntimeError(f"Failed to load dataset from URL '{url}': {str(e)}")
    
    # File format specific loaders
    def _load_csv(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load CSV file."""
        return pd.read_csv(file_path, nrows=max_rows)
    
    def _load_json(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load JSON file."""
        df = pd.read_json(file_path)
        return df.head(max_rows) if max_rows else df
    
    def _load_jsonl(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load JSON Lines file."""
        import json
        
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if max_rows and i >= max_rows:
                    break
                if line.strip():  # Skip empty lines
                    try:
                        data.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        # Skip invalid JSON lines but continue processing
                        print(f"Warning: Skipping invalid JSON line {i+1}: {e}")
                        continue
        
        if not data:
            # Return empty DataFrame with no columns if no valid data
            return pd.DataFrame()
        
        # Create DataFrame from list of dictionaries
        df = pd.DataFrame(data)
        return df
    
    def _load_parquet(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load Parquet file."""
        df = pd.read_parquet(file_path)
        return df.head(max_rows) if max_rows else df
    
    def _load_excel(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load Excel file."""
        return pd.read_excel(file_path, nrows=max_rows)
    
    def _load_tsv(self, file_path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
        """Load TSV file."""
        return pd.read_csv(file_path, sep='\t', nrows=max_rows)
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return list(self.supported_formats.keys())
    
    def calculate_dataframe_size_mb(self, df: pd.DataFrame) -> float:
        """Calculate DataFrame size in MB."""
        return df.memory_usage(deep=True).sum() / (1024 * 1024)