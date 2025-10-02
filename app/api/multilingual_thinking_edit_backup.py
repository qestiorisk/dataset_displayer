"""
Multilingual Thinking 編輯 API 端點
"""

from typing import List
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.schemas.multilingual_thinking_edit import (
    BatchEditRequest, BatchEditResponse, EditOperation,
    MultilingualThinkingCreate, MultilingualThinkingUpdate, 
    MessageCreate, MessageUpdate, FieldUpdate
)
from app.service.multilingual_thinking_edit_service import MultilingualThinkingEditService

router = APIRouter(prefix="/api/multilingual-thinking", tags=["multilingual-thinking-edit"])

edit_service = MultilingualThinkingEditService()


@router.post("/create", response_model=dict, summary="創建新記錄")
async def create_record(record_data: MultilingualThinkingCreate):
    """
    創建新的 multilingual-thinking 記錄
    """
    try:
        # 建立編輯操作
        operation = EditOperation(
            operation_type="CREATE",
            create_data=record_data
        )
        
        # 建立批量請求
        batch_request = BatchEditRequest(
            operations=[operation],
            validate_only=False
        )
        
        # 執行操作
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": "Failed to create record",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": "Record created successfully",
            "record_index": response.results[0].record_index if response.results else None
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.put("/update/{record_index}", response_model=dict, summary="更新記錄")
async def update_record(record_index: int, update_data: MultilingualThinkingUpdate):
    """
    更新指定索引的記錄
    """
    try:
        operation = EditOperation(
            operation_type="UPDATE",
            record_index=record_index,
            update_data=update_data
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to update record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Record {record_index} updated successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.patch("/update-field/{record_index}", response_model=dict, summary="更新特定欄位")
async def update_field(record_index: int, field_update: FieldUpdate):
    """
    更新記錄的特定欄位
    """
    try:
        operation = EditOperation(
            operation_type="UPDATE_FIELD",
            record_index=record_index,
            field_update=field_update
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to update field {field_update.field_name} in record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Field {field_update.field_name} in record {record_index} updated successfully",
            "backup_file": response.backup_file
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/message/{record_index}/add", response_model=dict, summary="新增消息")
async def add_message(record_index: int, message_data: MessageCreate):
    """
    為指定記錄新增消息
    """
    try:
        operation = EditOperation(
            operation_type="ADD_MESSAGE",
            record_index=record_index,
            message_create=message_data
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to add message to record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Message added to record {record_index} successfully",
            "message_index": response.results[0].message_index if response.results else None,
            "backup_file": response.backup_file
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.put("/message/{record_index}/{message_index}", response_model=dict, summary="更新消息")
async def update_message(record_index: int, message_index: int, message_update: MessageUpdate):
    """
    更新指定記錄的特定消息
    """
    try:
        operation = EditOperation(
            operation_type="UPDATE_MESSAGE",
            record_index=record_index,
            message_index=message_index,
            message_update=message_update
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to update message {message_index} in record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Message {message_index} in record {record_index} updated successfully",
            "backup_file": response.backup_file
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/message/{record_index}/{message_index}", response_model=dict, summary="刪除消息")
async def delete_message(record_index: int, message_index: int):
    """
    刪除指定記錄的特定消息
    """
    try:
        operation = EditOperation(
            operation_type="DELETE_MESSAGE",
            record_index=record_index,
            message_index=message_index
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to delete message {message_index} from record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Message {message_index} deleted from record {record_index} successfully",
            "backup_file": response.backup_file
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/{record_index}", response_model=dict, summary="刪除記錄")
async def delete_record(record_index: int):
    """
    刪除指定索引的記錄
    """
    try:
        operation = EditOperation(
            operation_type="DELETE",
            record_index=record_index
        )
        
        batch_request = BatchEditRequest(
            operations=[operation],
            backup=True,
            validate_only=False
        )
        
        response = edit_service.batch_edit(batch_request)
        
        if not response.success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": f"Failed to delete record {record_index}",
                    "errors": response.validation_errors,
                    "results": [r.error_message for r in response.results if not r.success]
                }
            )
        
        return {
            "success": True,
            "message": f"Record {record_index} deleted successfully",
            "backup_file": response.backup_file
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/batch-edit", response_model=BatchEditResponse, summary="批量編輯")
async def batch_edit(request: BatchEditRequest):
    """
    批量執行編輯操作
    支援多種操作類型的組合
    """
    try:
        response = edit_service.batch_edit(request)
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/validate", response_model=BatchEditResponse, summary="驗證操作")
async def validate_operations(request: BatchEditRequest):
    """
    驗證編輯操作而不實際執行
    """
    try:
        # 強制設定為驗證模式
        request.validate_only = True
        response = edit_service.batch_edit(request)
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/backups", response_model=List[DatasetBackup], summary="獲取備份列表")
async def get_backups():
    """
    獲取數據集備份列表
    """
    try:
        backups = edit_service.get_backups()
        return backups
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/backup", response_model=DatasetBackup, summary="創建備份")
async def create_backup(description: str = None):
    """
    創建數據集備份
    """
    try:
        backup = edit_service.create_backup(description)
        return backup
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )