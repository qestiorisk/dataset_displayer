"""
Multilingual Thinking 數據集 API 端點
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List

from app.schemas.multilingual_thinking import (
    MultilingualThinkingResponse,
    DatasetInfoResponse,
    MultilingualThinkingEntry
)
from app.schemas.common import PaginationParams
from app.service.multilingual_thinking_service import MultilingualThinkingService

router = APIRouter(prefix="/multilingual-thinking", tags=["Multilingual Thinking Dataset"])

# 服務實例
mt_service = MultilingualThinkingService()


@router.get("/entries", response_model=MultilingualThinkingResponse)
async def get_entries(
    start_index: int = Query(0, ge=0, description="起始索引 (從 0 開始)"),
    end_index: Optional[int] = Query(None, description="結束索引 (不包含)"),
    page: Optional[int] = Query(None, ge=1, description="頁數 (從 1 開始, 與 start_index 二選一)"),
    page_size: int = Query(20, ge=1, le=100, description="每頁數量")
):
    """
    獲取多語言思維推理數據集條目 (支援索引範圍或分頁模式)
    
    **兩種模式:**
    1. **索引模式**: 使用 start_index 和 end_index
    2. **分頁模式**: 使用 page 和 page_size
    
    **範例:**
    - `/entries?start_index=0&end_index=10` - 獲取索引 0-9 的數據
    - `/entries?page=1&page_size=20` - 獲取第 1 頁，每頁 20 筆
    """
    try:
        total_count = mt_service.get_total_count()
        
        # 分頁模式
        if page is not None:
            start_index = (page - 1) * page_size
            end_index = start_index + page_size
        else:
            # 索引模式 - 如果沒有指定 end_index，默認返回 page_size 筆數據
            if end_index is None:
                end_index = start_index + page_size
        
        # 驗證範圍
        if start_index >= total_count:
            return MultilingualThinkingResponse(
                items=[],
                total=total_count,
                page=page or (start_index // page_size + 1),
                page_size=page_size,
                total_pages=(total_count + page_size - 1) // page_size
            )
        
        # 調整 end_index
        if end_index > total_count:
            end_index = total_count
        
        # 獲取數據
        entries = mt_service.get_entries(start_index, end_index)
        
        # 計算分頁資訊
        current_page = page or (start_index // page_size + 1)
        total_pages = (total_count + page_size - 1) // page_size
        
        return MultilingualThinkingResponse(
            items=entries,
            total=total_count,
            page=current_page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"讀取數據時發生錯誤: {str(e)}")


@router.get("/info", response_model=DatasetInfoResponse)
async def get_dataset_info():
    """
    獲取 Multilingual Thinking 數據集完整資訊
    
    **包含內容:**
    - 基本資訊 (名稱、描述、下載時間等)
    - 統計資訊 (總數、語言分布、欄位資訊等)
    - 內容長度統計
    """
    try:
        basic_info = mt_service.get_info()
        statistics = mt_service.get_stats()
        
        return DatasetInfoResponse(
            basic_info=basic_info,
            statistics=statistics
        )
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"讀取數據集資訊時發生錯誤: {str(e)}")


@router.get("/languages")
async def get_available_languages():
    """
    獲取可用的推理語言列表
    
    **回傳格式:**
    ```json
    {
        "languages": ["English", "French", "German", "Spanish", "Italian"],
        "counts": {"English": 200, "French": 200, ...}
    }
    ```
    """
    try:
        stats = mt_service.get_stats()
        
        return {
            "languages": stats.available_languages,
            "counts": stats.language_counts,
            "total": sum(stats.language_counts.values())
        }
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"讀取語言資訊時發生錯誤: {str(e)}")


@router.get("/search/by-language/{language}")
async def search_by_language(
    language: str,
    page: int = Query(1, ge=1, description="頁數"),
    page_size: int = Query(20, ge=1, le=100, description="每頁數量")
):
    """
    按推理語言搜索數據條目
    
    **參數:**
    - `language`: 推理語言 (如: English, French, German, Spanish, Italian)
    - `page`: 頁數 (從 1 開始)
    - `page_size`: 每頁數量
    """
    try:
        # 搜索該語言的所有索引
        indices = mt_service.search_by_language(language)
        
        if not indices:
            return MultilingualThinkingResponse(
                items=[],
                total=0,
                page=page,
                page_size=page_size,
                total_pages=0
            )
        
        # 分頁處理
        total_count = len(indices)
        total_pages = (total_count + page_size - 1) // page_size
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        if start_idx >= total_count:
            return MultilingualThinkingResponse(
                items=[],
                total=total_count,
                page=page,
                page_size=page_size,
                total_pages=total_pages
            )
        
        # 取得該頁的索引範圍
        page_indices = indices[start_idx:end_idx]
        
        # 獲取對應的條目
        entries = []
        for idx in page_indices:
            entry_list = mt_service.get_entries(idx, idx + 1)
            if entry_list:
                entries.extend(entry_list)
        
        return MultilingualThinkingResponse(
            items=entries,
            total=total_count,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索時發生錯誤: {str(e)}")


@router.post("/reload")
async def reload_dataset():
    """
    重新載入數據集 (清除快取)
    
    **用途:**
    - 當數據集文件更新時使用
    - 強制重新讀取最新數據
    """
    try:
        mt_service.reload_data()
        return {"message": "數據集已重新載入", "status": "success"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重新載入數據時發生錯誤: {str(e)}")