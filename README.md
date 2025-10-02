# Datasets Displayer - FastAPI Backend

## Overview

A FastAPI backend service for reading, processing, and serving dataset### Workflow

1. **Check datasets**: `uv run check-datasets`
2. **Download if missing**: `uv run download-dataset`
3. **Start server**: `uv run uvicorn app.main:app --reload`

## Multilingual Thinking Dataset

This project includes a complete implementation for the **HuggingFaceH4/Multilingual-Thinking** dataset.

### Download and Setup

```bash
# Download the dataset (default dataset)
uv run download-dataset

# Or download specific dataset
uv run download-dataset --dataset "HuggingFaceH4/Multilingual-Thinking"
```

### Register Dataset in API

After downloading, register the dataset to make it visible in `/api/datasets/`:

```bash
# Register multilingual-thinking dataset
curl -X POST "http://127.0.0.1:8000/api/datasets/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "multilingual-thinking", 
    "source": "LOCAL", 
    "source_path": "./datasets/original/dataset.jsonl", 
    "description": "HuggingFace Multilingual Thinking dataset - Multi-language reasoning conversations"
  }'
```

### Available API Endpoints

- **Dataset Management**: `/api/datasets/` (lists all registered datasets)
- **Multilingual Thinking Specific**:
  - `/api/multilingual-thinking/entries` - Paginated data access
  - `/api/multilingual-thinking/info` - Dataset statistics and metadata  
  - `/api/multilingual-thinking/languages` - Language distribution
  - `/api/multilingual-thinking/search/by-language/{lang}` - Search by language

### Dataset Features

- **1,000** multi-language reasoning conversations
- **5 languages**: English, French, German, Spanish, Italian (200 each)
- **Rich structure**: User queries, AI reasoning analysis, and final responses
- **Multiple formats**: Arrow, JSON Lines, and Parquet

## Available Datasets

### Datasetsarious sources like HuggingFace and others. Built with a layered architecture for maintainability and scalability

## Features

- 🔄 Dataset loading from multiple sources (HuggingFace, local files, etc.)
- 🏗️ Layered architecture (api / schemas / service / dao)
- 📊 Dataset preview and metadata endpoints
- 🔍 Dataset search and filtering capabilities
- 📋 RESTful API with automatic documentation
- 🛡️ Type safety with Pydantic and SQLModel

## Quick Start

### Prerequisites - Environment Setup

**⚠️ CRITICAL: Always work within the uv virtual environment!**

#### 1. Activate Environment (REQUIRED!)

```bash
# Ensure you're in the project directory
cd datasets_displayer

# Activate virtual environment (MUST do this first!)
source .venv/Scripts/activate  # Windows
# OR
source .venv/bin/activate      # Linux/Mac

# Verify you're in the correct environment
echo $VIRTUAL_ENV  # Should show: /path/to/datasets_displayer/.venv

# Quick environment check (recommended)
python check_env.py
```

#### 2. Dataset Management

**⚠️ IMPORTANT: Before starting the server, ensure datasets are downloaded!**

#### 1. Check Available Datasets

```bash
# Check if required datasets are already downloaded
uv run check-datasets

# Check both local and HuggingFace cache
uv run check-datasets --check-cache
```

#### 2. Download Required Datasets (if needed)

```bash
# Download default dataset (HuggingFaceH4/Multilingual-Thinking)
uv run download-dataset

# Download specific dataset
uv run download-dataset --dataset "squad"

# Download to specific directory
uv run download-dataset --dataset "squad" --cache-dir "./datasets"
```

### Quick Start (One Command)

```bash
# For Linux/Mac users
./start.sh

# For Windows users - Manual steps:
uv sync
uv run check-datasets --required-datasets "squad"
uv run download-dataset --dataset "squad" --cache-dir "./datasets"
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Manual Setup

```bash
# Install dependencies
uv sync

# Check datasets first (REQUIRED!)
uv run check-datasets

# If datasets are missing, download them:
uv run download-dataset --dataset "squad" --cache-dir "./datasets"

# Run the development server
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### API Documentation

- API Docs: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

## Project Structure

```
app/
├── main.py              # FastAPI application
├── api/                 # API endpoints
│   ├── datasets.py     # Dataset-related endpoints
│   └── health.py       # Health check endpoints
├── schemas/            # Pydantic schemas
│   ├── dataset.py      # Dataset request/response models
│   └── common.py       # Common schemas
├── service/           # Business logic
│   ├── dataset_service.py  # Dataset operations
│   └── loader_service.py   # Data loading logic
├── dao/               # Data access layer
│   ├── models.py      # Database models
│   ├── dataset_dao.py # Dataset data access
│   └── database.py    # Database configuration
├── config/           # Configuration
│   └── settings.py   # Application settings
└── utils/           # Utility functions
    └── helpers.py   # Common helper functions
```

## Dataset Management Commands

The project includes convenient commands for managing datasets:

### Available Commands

- `uv run check-datasets` - Check if required datasets are available
- `uv run download-dataset` - Download datasets from HuggingFace  
- `uv run register-dataset` - Register multilingual-thinking dataset to API
- `uv run download-dataset --dataset "squad"` - Download specific dataset
- `uv run check-datasets --check-cache` - Check both local and HuggingFace cache

### Workflow

1. **Check datasets**: `uv run check-datasets`
2. **Download if missing**: `uv run download-dataset`
3. **Start server**: `uv run uvicorn app.main:app --reload`
4. **Register datasets**: `uv run register-dataset` (optional, for API visibility)

## Available Endpoints

### Datasets

- `GET /datasets/` - List available datasets
- `GET /datasets/{dataset_id}` - Get dataset details
- `POST /datasets/load` - Load a dataset from source
- `GET /datasets/{dataset_id}/preview` - Preview dataset samples
- `GET /datasets/{dataset_id}/info` - Get dataset metadata

### Health

- `GET /health` - Health check

## Development

### Run tests

```bash
uv run pytest
```

### Code formatting

```bash
uv run black app/
uv run isort app/
```

### Type checking

```bash
uv run mypy app/
```
