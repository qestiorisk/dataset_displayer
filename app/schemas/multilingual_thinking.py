"""
Multilingual Thinking 數據集相關的 Schema
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from app.schemas.common import PaginationParams, PaginatedResponse


class Message(BaseModel):
    """對話消息"""
    content: str
    role: str  # system, user, assistant
    thinking: Optional[str] = None


class MultilingualThinkingEntry(BaseModel):
    """多語言思維推理條目"""
    reasoning_language: str
    developer: str  # 系統提示
    user: str      # 用戶輸入
    analysis: str  # 思維分析過程
    final: str     # 最終回答
    messages: List[Message]


class DatasetInfo(BaseModel):
    """數據集基本資訊"""
    name: str
    original_name: str
    description: str
    total_samples: int
    language_distribution: Dict[str, int]
    downloaded_at: str
    features: List[str]
    version: str


class DatasetStats(BaseModel):
    """數據集統計資訊"""
    total_records: int
    available_languages: List[str]
    language_counts: Dict[str, int]
    avg_content_length: Dict[str, float]  # 各欄位平均長度
    feature_info: Dict[str, Any]


class MultilingualThinkingResponse(PaginatedResponse):
    """多語言思維推理分頁回應"""
    items: List[MultilingualThinkingEntry]


class DatasetInfoResponse(BaseModel):
    """數據集完整資訊回應"""
    basic_info: DatasetInfo
    statistics: DatasetStats