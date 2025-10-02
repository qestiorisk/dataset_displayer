"""
Multilingual Thinking 數據集編輯功能 Schema
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class EditOperationType(str, Enum):
    """編輯操作類型"""
    CREATE = "create"           # 新增記錄
    UPDATE = "update"           # 更新整個記錄
    UPDATE_FIELD = "update_field"  # 更新特定欄位
    UPDATE_MESSAGE = "update_message"  # 更新特定消息
    ADD_MESSAGE = "add_message"     # 新增消息
    DELETE_MESSAGE = "delete_message"  # 刪除消息
    DELETE = "delete"           # 刪除記錄


class MessageUpdate(BaseModel):
    """消息更新模型"""
    role: Optional[str] = Field(None, pattern="^(system|user|assistant)$")
    content: Optional[str] = None
    thinking: Optional[str] = None


class MessageCreate(BaseModel):
    """新增消息模型"""
    role: str = Field(..., pattern="^(system|user|assistant)$")
    content: str
    thinking: Optional[str] = None


class FieldUpdate(BaseModel):
    """單一欄位更新模型"""
    field_name: str = Field(..., pattern="^(reasoning_language|developer|user|analysis|final)$")
    new_value: str


class MultilingualThinkingUpdate(BaseModel):
    """完整記錄更新模型"""
    reasoning_language: Optional[str] = None
    developer: Optional[str] = None
    user: Optional[str] = None
    analysis: Optional[str] = None
    final: Optional[str] = None
    messages: Optional[List[MessageUpdate]] = None


class MultilingualThinkingCreate(BaseModel):
    """新增記錄模型"""
    reasoning_language: str = Field(..., description="推理語言")
    developer: str = Field(..., description="系統提示")
    user: str = Field(..., description="用戶輸入")
    analysis: str = Field(..., description="思維分析過程")
    final: str = Field(..., description="最終回答")
    messages: List[MessageCreate] = Field(..., min_items=1, description="對話消息列表")


class EditOperation(BaseModel):
    """編輯操作模型"""
    operation_type: EditOperationType
    record_index: Optional[int] = Field(None, ge=0, description="記錄索引 (0-based)")
    
    # 不同操作類型的參數
    create_data: Optional[MultilingualThinkingCreate] = None
    update_data: Optional[MultilingualThinkingUpdate] = None
    field_update: Optional[FieldUpdate] = None
    
    # 消息相關操作
    message_index: Optional[int] = Field(None, ge=0, description="消息索引 (0-based)")
    message_update: Optional[MessageUpdate] = None
    message_create: Optional[MessageCreate] = None


class BatchEditRequest(BaseModel):
    """批量編輯請求"""
    operations: List[EditOperation] = Field(..., min_items=1, max_items=100)
    validate_only: bool = Field(False, description="僅驗證，不執行")


class EditResult(BaseModel):
    """編輯結果"""
    success: bool
    operation_type: EditOperationType
    record_index: Optional[int] = None
    message_index: Optional[int] = None
    error_message: Optional[str] = None
    affected_count: int = 0


class BatchEditResponse(BaseModel):
    """批量編輯回應"""
    success: bool
    total_operations: int
    successful_operations: int
    failed_operations: int
    results: List[EditResult]
    validation_errors: Optional[List[str]] = None


class ValidationError(BaseModel):
    """驗證錯誤"""
    field: str
    message: str
    value: Any