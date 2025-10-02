"""
Multilingual Thinking 數據集編輯服務 - 使用 DAO 層重構版
"""

from typing import List, Dict, Any, Optional

from app.schemas.multilingual_thinking_edit import (
    EditOperation, EditOperationType, BatchEditRequest, BatchEditResponse,
    EditResult, MultilingualThinkingCreate, MultilingualThinkingUpdate,
    MessageCreate, MessageUpdate, FieldUpdate, ValidationError
)
from app.service.multilingual_thinking_service import MultilingualThinkingService
from app.dao.jsonl_dao import JsonlDAO


class MultilingualThinkingEditService:
    """多語言思維推理數據集編輯服務"""
    
    def __init__(self):
        self.base_service = MultilingualThinkingService()
        self.dataset_dir = self.base_service.dataset_dir
        self.jsonl_file = self.base_service.jsonl_file
        
        # 初始化 DAO
        self.dao = JsonlDAO(self.jsonl_file)
    
    def _notify_data_change(self) -> None:
        """通知基礎服務數據已更改，需要重載快取"""
        self.base_service.reload_data()
    
    def validate_record(self, record_data: Dict) -> List[ValidationError]:
        """驗證記錄數據"""
        errors = []
        
        # 必要欄位檢查
        required_fields = ['reasoning_language', 'developer', 'user', 'analysis', 'final', 'messages']
        for field in required_fields:
            if field not in record_data or not record_data[field]:
                errors.append(ValidationError(
                    field=field,
                    message=f"Required field '{field}' is missing or empty",
                    value=record_data.get(field)
                ))
        
        # 語言驗證
        valid_languages = ['English', 'French', 'German', 'Spanish', 'Italian']
        if record_data.get('reasoning_language') not in valid_languages:
            errors.append(ValidationError(
                field='reasoning_language',
                message=f"Invalid language. Must be one of: {valid_languages}",
                value=record_data.get('reasoning_language')
            ))
        
        # Messages 驗證
        messages = record_data.get('messages', [])
        if not isinstance(messages, list) or len(messages) == 0:
            errors.append(ValidationError(
                field='messages',
                message="Messages must be a non-empty list",
                value=messages
            ))
        else:
            for i, msg in enumerate(messages):
                if not isinstance(msg, dict):
                    errors.append(ValidationError(
                        field=f'messages[{i}]',
                        message="Each message must be an object",
                        value=msg
                    ))
                    continue
                
                # 檢查 role
                if msg.get('role') not in ['system', 'user', 'assistant']:
                    errors.append(ValidationError(
                        field=f'messages[{i}].role',
                        message="Role must be 'system', 'user', or 'assistant'",
                        value=msg.get('role')
                    ))
                
                # 檢查 content
                if not msg.get('content'):
                    errors.append(ValidationError(
                        field=f'messages[{i}].content',
                        message="Content is required for each message",
                        value=msg.get('content')
                    ))
        
        return errors
    
    def execute_operation(self, operation: EditOperation) -> EditResult:
        """執行單一編輯操作"""
        try:
            if operation.operation_type == "create":
                return self._create_record(operation)
            elif operation.operation_type == "update":
                return self._update_record(operation)
            elif operation.operation_type == "update_field":
                return self._update_field(operation)
            elif operation.operation_type == "update_message":
                return self._update_message(operation)
            elif operation.operation_type == "add_message":
                return self._add_message(operation)
            elif operation.operation_type == "delete_message":
                return self._delete_message(operation)
            elif operation.operation_type == "delete":
                return self._delete_record(operation)
            else:
                return EditResult(
                    success=False,
                    operation_type=operation.operation_type,
                    error_message=f"Unsupported operation type: {operation.operation_type}"
                )
        except Exception as e:
            return EditResult(
                success=False,
                operation_type=operation.operation_type,
                record_index=operation.record_index,
                message_index=operation.message_index,
                error_message=str(e)
            )
    
    def _create_record(self, operation: EditOperation) -> EditResult:
        """新增記錄"""
        if not operation.create_data:
            raise ValueError("create_data is required for CREATE operation")
        
        # 轉換為字典
        new_record = operation.create_data.model_dump()
        
        # 驗證
        validation_errors = self.validate_record(new_record)
        if validation_errors:
            error_msg = "; ".join([f"{e.field}: {e.message}" for e in validation_errors])
            raise ValueError(f"Validation failed: {error_msg}")
        
        # 使用 DAO 新增記錄
        record_index = self.dao.add_record(new_record)
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="create",
            record_index=record_index,
            affected_count=1
        )
    
    def _update_record(self, operation: EditOperation) -> EditResult:
        """更新整個記錄"""
        if operation.record_index is None or not operation.update_data:
            raise ValueError("record_index and update_data are required for UPDATE operation")
        
        # 獲取現有記錄
        current_record = self.dao.get_record_by_index(operation.record_index)
        if current_record is None:
            raise ValueError(f"Record index {operation.record_index} not found")
        
        # 應用更新
        update_dict = operation.update_data.model_dump(exclude_none=True)
        current_record.update(update_dict)
        
        # 驗證
        validation_errors = self.validate_record(current_record)
        if validation_errors:
            error_msg = "; ".join([f"{e.field}: {e.message}" for e in validation_errors])
            raise ValueError(f"Validation failed: {error_msg}")
        
        # 使用 DAO 更新
        if not self.dao.update_record(operation.record_index, current_record):
            raise ValueError(f"Failed to update record {operation.record_index}")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="update",
            record_index=operation.record_index,
            affected_count=1
        )
    
    def _update_field(self, operation: EditOperation) -> EditResult:
        """更新特定欄位"""
        if operation.record_index is None or not operation.field_update:
            raise ValueError("record_index and field_update are required for UPDATE_FIELD operation")
        
        field_name = operation.field_update.field_name
        new_value = operation.field_update.new_value
        
        # 獲取現有記錄以進行驗證
        current_record = self.dao.get_record_by_index(operation.record_index)
        if current_record is None:
            raise ValueError(f"Record index {operation.record_index} not found")
        
        # 測試更新並驗證
        test_record = current_record.copy()
        test_record[field_name] = new_value
        
        validation_errors = self.validate_record(test_record)
        if validation_errors:
            error_msg = "; ".join([f"{e.field}: {e.message}" for e in validation_errors])
            raise ValueError(f"Validation failed: {error_msg}")
        
        # 使用 DAO 更新欄位
        if not self.dao.update_record_field(operation.record_index, field_name, new_value):
            raise ValueError(f"Failed to update field {field_name} in record {operation.record_index}")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="update_field",
            record_index=operation.record_index,
            affected_count=1
        )
    
    def _update_message(self, operation: EditOperation) -> EditResult:
        """更新特定消息"""
        if (operation.record_index is None or operation.message_index is None or 
            not operation.message_update):
            raise ValueError("record_index, message_index and message_update are required")
        
        # 獲取現有記錄
        current_record = self.dao.get_record_by_index(operation.record_index)
        if current_record is None:
            raise ValueError(f"Record index {operation.record_index} not found")
        
        messages = current_record.get('messages', [])
        if operation.message_index >= len(messages):
            raise ValueError(f"Message index {operation.message_index} out of range")
        
        # 應用更新
        update_dict = operation.message_update.model_dump(exclude_none=True)
        messages[operation.message_index].update(update_dict)
        
        # 保存更新後的記錄
        if not self.dao.update_record(operation.record_index, current_record):
            raise ValueError(f"Failed to update message in record {operation.record_index}")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="update_message",
            record_index=operation.record_index,
            message_index=operation.message_index,
            affected_count=1
        )
    
    def _add_message(self, operation: EditOperation) -> EditResult:
        """新增消息"""
        if operation.record_index is None or not operation.message_create:
            raise ValueError("record_index and message_create are required for ADD_MESSAGE operation")
        
        # 獲取現有記錄
        current_record = self.dao.get_record_by_index(operation.record_index)
        if current_record is None:
            raise ValueError(f"Record index {operation.record_index} not found")
        
        # 新增消息
        new_message = operation.message_create.model_dump()
        current_record['messages'].append(new_message)
        message_index = len(current_record['messages']) - 1
        
        # 保存更新後的記錄
        if not self.dao.update_record(operation.record_index, current_record):
            raise ValueError(f"Failed to add message to record {operation.record_index}")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="add_message",
            record_index=operation.record_index,
            message_index=message_index,
            affected_count=1
        )
    
    def _delete_message(self, operation: EditOperation) -> EditResult:
        """刪除消息"""
        if operation.record_index is None or operation.message_index is None:
            raise ValueError("record_index and message_index are required for DELETE_MESSAGE operation")
        
        # 獲取現有記錄
        current_record = self.dao.get_record_by_index(operation.record_index)
        if current_record is None:
            raise ValueError(f"Record index {operation.record_index} not found")
        
        messages = current_record.get('messages', [])
        if operation.message_index >= len(messages):
            raise ValueError(f"Message index {operation.message_index} out of range")
        
        # 檢查是否至少保留一個消息
        if len(messages) <= 1:
            raise ValueError("Cannot delete the last message. At least one message must remain.")
        
        # 刪除消息
        del messages[operation.message_index]
        
        # 保存更新後的記錄
        if not self.dao.update_record(operation.record_index, current_record):
            raise ValueError(f"Failed to delete message from record {operation.record_index}")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="delete_message",
            record_index=operation.record_index,
            message_index=operation.message_index,
            affected_count=1
        )
    
    def _delete_record(self, operation: EditOperation) -> EditResult:
        """刪除記錄"""
        if operation.record_index is None:
            raise ValueError("record_index is required for DELETE operation")
        
        # 使用 DAO 刪除記錄
        if not self.dao.delete_record(operation.record_index):
            raise ValueError(f"Failed to delete record {operation.record_index} or record not found")
        
        # 通知數據更改
        self._notify_data_change()
        
        return EditResult(
            success=True,
            operation_type="delete",
            record_index=operation.record_index,
            affected_count=1
        )
    
    def batch_edit(self, request: BatchEditRequest) -> BatchEditResponse:
        """批量編輯操作"""
        # 驗證模式 - 在不實際修改數據的情況下測試所有操作
        if request.validate_only:
            validation_errors = []
            for i, operation in enumerate(request.operations):
                try:
                    # 對於驗證模式，我們只檢查操作的基本合法性
                    if operation.operation_type == "create" and not operation.create_data:
                        validation_errors.append(f"Operation {i}: create_data is required for CREATE operation")
                    elif operation.operation_type in ["update", "update_field", "update_message", "add_message", "delete_message", "delete"] and operation.record_index is None:
                        validation_errors.append(f"Operation {i}: record_index is required")
                    elif operation.operation_type == "update" and not operation.update_data:
                        validation_errors.append(f"Operation {i}: update_data is required for UPDATE operation")
                    elif operation.operation_type == "update_field" and not operation.field_update:
                        validation_errors.append(f"Operation {i}: field_update is required for UPDATE_FIELD operation")
                    elif operation.operation_type == "update_message" and (operation.message_index is None or not operation.message_update):
                        validation_errors.append(f"Operation {i}: message_index and message_update are required for UPDATE_MESSAGE operation")
                    elif operation.operation_type == "add_message" and not operation.message_create:
                        validation_errors.append(f"Operation {i}: message_create is required for ADD_MESSAGE operation")
                    elif operation.operation_type == "delete_message" and operation.message_index is None:
                        validation_errors.append(f"Operation {i}: message_index is required for DELETE_MESSAGE operation")
                    
                    # 額外驗證：檢查索引範圍
                    if operation.record_index is not None:
                        record_count = self.dao.get_record_count()
                        if operation.record_index >= record_count:
                            validation_errors.append(f"Operation {i}: record_index {operation.record_index} out of range (max: {record_count - 1})")
                            
                except Exception as e:
                    validation_errors.append(f"Operation {i}: {str(e)}")
            
            return BatchEditResponse(
                success=len(validation_errors) == 0,
                total_operations=len(request.operations),
                successful_operations=len(request.operations) - len(validation_errors),
                failed_operations=len(validation_errors),
                results=[],
                validation_errors=validation_errors if validation_errors else None
            )
        
        # 執行操作
        results = []
        successful_count = 0
        
        for operation in request.operations:
            result = self.execute_operation(operation)
            results.append(result)
            if result.success:
                successful_count += 1
        
        return BatchEditResponse(
            success=successful_count == len(request.operations),
            total_operations=len(request.operations),
            successful_operations=successful_count,
            failed_operations=len(request.operations) - successful_count,
            results=results
        )