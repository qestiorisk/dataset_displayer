# API Service Architecture

## Overview

**描述：**
A modular FastAPI backend using SQLModel, supporting user management and a flexible external API proxy for integration with FastMCP or other services.

**建議：**
- 考慮加入微服務架構準備，便於未來拆分
- 建議加入 API 版本控制策略
- 可考慮引入事件驅動架構來解耦外部服務整合

---

## Features

**描述：**
- 分層式架構（api / schemas / service / dao）
- SQLModel ORM + Pydantic schema
- 通用 external API proxy endpoint
- 可擴充多種外部 API
- SQLite 預設資料庫，易於切換 PostgreSQL

**建議：**
- 加入非同步支援以提升效能
- 實作 JWT 認證機制
- 加入 Rate Limiting 保護 API
- 考慮加入快取機制（Redis）
- 建議加入健康檢查端點

---

## Project Structure

**描述：**
```
app/
├── main.py                 # FastAPI application entry point
├── api/                    # API endpoints layer
│   ├── __init__.py
│   ├── users.py           # User management endpoints
│   └── external.py        # External API proxy endpoints
├── schemas/               # Pydantic models for request/response
│   ├── __init__.py
│   ├── user.py           # User-related schemas
│   └── external.py       # External API schemas
├── service/              # Business logic layer
│   ├── __init__.py
│   ├── user_service.py   # User business logic
│   └── external_service.py # External API logic
├── dao/                  # Data access layer
│   ├── __init__.py
│   ├── models.py         # SQLModel database models
│   ├── user_dao.py       # User data access
│   └── database.py       # Database configuration
├── config/               # Configuration management
│   ├── __init__.py
│   └── settings.py       # Environment settings
└── requirements.txt
```

**建議：**
- 加入 `tests/` 目錄進行單元測試和整合測試
- 加入 `utils/` 目錄存放通用工具函式
- 建議加入 `migrations/` 目錄管理資料庫遷移
- 考慮加入 `middleware/` 目錄處理認證、CORS 等
- 加入 `exceptions/` 目錄自訂異常處理

---

## Architecture Layers

### API Layer (api/)

**描述：**
- 接收 HTTP 請求，解析 URL、Query、Body
- 驗證請求資料（透過 schemas）
- 呼叫 service 層完成業務邏輯
- 回傳 HTTP Response

**建議：**
- 實作統一的異常處理機制
- 加入請求日誌記錄
- 實作 API 版本控制
- 加入輸入驗證和清理
- 考慮加入 OpenAPI 標籤分類

### Schema Layer (schemas/)

**描述：**
- 定義資料結構（Request / Response）
- 提供資料驗證與序列化
- 使用 Pydantic BaseModel

**建議：**
- 區分 Request、Response 和 Internal DTO
- 加入自訂驗證規則
- 實作 Schema 版本化
- 考慮加入資料轉換器
- 加入文檔字串提升 OpenAPI 品質

### Service Layer (service/)

**描述：**
- 實現核心商業邏輯
- 可以呼叫多個 DAO 來操作資料
- 不直接處理 HTTP，也不直接操作 DB

**建議：**
- 加入事務管理機制
- 實作業務規則驗證
- 加入快取策略
- 實作非同步處理
- 加入業務事件發布機制

### DAO Layer (dao/)

**描述：**
- 直接與資料庫互動
- 封裝 CRUD 操作
- 保持單一職責：只管資料庫

**建議：**
- 實作 Repository Pattern
- 加入資料庫連接池管理
- 實作軟刪除機制
- 加入查詢效能優化
- 考慮加入資料庫讀寫分離

---

## Installation & Setup

**描述：**
```bash
# Clone the repository
git clone <your-repo-url>
cd copilot_fastapi_attempt

# Install dependencies
pip install -r requirements.txt
```

**建議：**
```bash
# 建議使用虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 安裝開發依賴
pip install -r requirements-dev.txt

# 環境配置
cp .env.example .env
# 編輯 .env 檔案設定必要參數
```

---

## Environment Configuration

**描述：**
使用環境變數管理配置，建議建立 `.env` 檔案。

**建議：**
```python
# config/settings.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./app.db"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Server
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    
    # Logging
    log_level: str = "INFO"
    
    # External APIs
    external_api_timeout: int = 30
    rate_limit_per_minute: int = 60
    
    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Database Configuration

**描述：**
- SQLite 預設資料庫，易於切換 PostgreSQL
- 使用 SQLModel 作為 ORM

**建議：**
```python
# dao/database.py
from sqlmodel import SQLModel, create_engine, Session
from config.settings import settings

# 支援多種資料庫
if settings.database_url.startswith("postgresql"):
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=settings.log_level == "DEBUG"
    )
else:
    engine = create_engine(
        settings.database_url,
        echo=settings.log_level == "DEBUG"
    )

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        try:
            yield session
        finally:
            session.close()
```

---

## Logging Configuration

**描述：**
本專案使用 `logging.dev.json` 作為 logging 設定檔，支援自訂格式和多種輸出。

**建議：**
```json
{
  "version": 1,
  "formatters": {
    "detailed": {
      "format": "%(levelname)s|%(asctime)s|%(name)s|%(module)s:%(lineno)s|%(funcName)s()|%(message)s",
      "datefmt": "%Y-%m-%d %H:%M:%S"
    },
    "simple": {
      "format": "%(levelname)s - %(name)s - %(message)s"
    }
  },
  "handlers": {
    "console": {
      "class": "logging.StreamHandler",
      "formatter": "detailed",
      "level": "DEBUG"
    },
    "file": {
      "class": "logging.handlers.RotatingFileHandler",
      "filename": "logs/app.log",
      "maxBytes": 10485760,
      "backupCount": 5,
      "formatter": "detailed",
      "level": "INFO"
    }
  },
  "loggers": {
    "app": {
      "handlers": ["console", "file"],
      "level": "DEBUG",
      "propagate": false
    },
    "uvicorn": {
      "handlers": ["console"],
      "level": "INFO",
      "propagate": false
    }
  },
  "root": {
    "handlers": ["console"],
    "level": "WARNING"
  }
}
```

---

## External API Proxy

**描述：**
- 通用 external API proxy endpoint
- 可擴充多種外部 API
- 支援 FastMCP 或其他服務整合

**建議：**
```python
# API 使用範例
POST /api/external/fastmcp
{
  "service": "fastmcp",
  "endpoint": "/some/endpoint",
  "method": "GET",
  "headers": {...},
  "data": {...},
  "timeout": 30
}

# 支援的服務類型
- FastMCP integration
- Custom webhook endpoints  
- Third-party API forwarding
- GraphQL proxy
- WebSocket proxy (考慮未來支援)
```

**安全建議：**
- 加入服務白名單機制
- 實作 Rate Limiting
- 加入請求/回應日誌
- 實作熔斷器模式
- 加入認證令牌轉發

---

## Running the Service

**描述：**
```bash
# 啟動 FastAPI 服務（自動 reload + logging）
uvicorn app.main:app --reload --log-config logging.dev.json

# 預設服務網址
http://127.0.0.1:8000
# 自動產生 API docs
http://127.0.0.1:8000/docs
```

**建議：**
```bash
# 開發環境
uvicorn app.main:app --reload --log-config logging.dev.json --host 0.0.0.0 --port 8000

# 生產環境
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Docker 部署
docker build -t api-service .
docker run -p 8000:8000 -e DATABASE_URL=postgresql://... api-service

# 健康檢查
curl http://127.0.0.1:8000/health
```

---

## API Documentation

**描述：**
FastAPI 自動產生 OpenAPI 文檔，可透過 `/docs` 端點存取。

**建議：**
### Core Endpoints
- `GET /health` - Health check
- `GET /` - Root endpoint

### User Management
- `POST /users/` - Create new user
- `GET /users/{user_id}` - Get user by ID  
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Delete user
- `POST /users/login` - User authentication

### External API Proxy
- `POST /api/external/{service}` - Proxy request to external service
- `GET /api/external/services` - List supported services
- `GET /api/external/{service}/health` - Check external service status

---

## Testing Strategy

**描述：**
建議實作完整的測試策略以確保程式品質。

**建議：**
```python
# 測試結構
tests/
├── unit/              # 單元測試
│   ├── test_services.py
│   ├── test_daos.py
│   └── test_schemas.py
├── integration/       # 整合測試
│   ├── test_api_endpoints.py
│   └── test_database.py
├── fixtures/          # 測試資料
└── conftest.py       # pytest 配置

# 執行測試
pytest tests/
pytest tests/ --cov=app --cov-report=html
```

---

## Security Considerations

**描述：**
安全性是 API 服務的重要考量，特別是外部 API 代理功能。

**建議：**
- JWT token 認證機制
- Rate limiting 防止 API 濫用
- 輸入驗證和清理防止注入攻擊
- CORS 配置適當的來源
- HTTPS 強制使用（生產環境）
- 敏感資料加密存儲
- API 金鑰管理機制
- 審計日誌記錄

---

## Performance Optimization

**描述：**
效能優化建議以確保系統穩定運行。

**建議：**
- 實作資料庫連接池
- 加入 Redis 快取機制
- 使用非同步處理提升並發能力
- 實作資料庫查詢優化
- 加入 CDN 支援靜態資源
- 實作壓縮中間件
- 監控和效能指標收集
- 實作自動擴展機制

---

## Deployment

**描述：**
支援多種部署方式以適應不同環境需求。

**建議：**
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/apidb
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: apidb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    
volumes:
  postgres_data:
```