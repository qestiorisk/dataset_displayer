"""
JSONL 數據存取物件 - 處理 JSONL 格式文件的 CRUD 操作
"""

import json
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime


class JsonlDAO:
    """JSONL 文件數據存取物件"""
    
    def __init__(self, file_path: Path):
        """
        初始化 JSONL DAO
        
        Args:
            file_path: JSONL 文件路徑
        """
        self.file_path = Path(file_path)
        self.backup_dir = self.file_path.parent / "backups"
        
    def _ensure_file_exists(self) -> None:
        """確保文件存在"""
        if not self.file_path.exists():
            # 創建空文件
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self.file_path.touch()
    
    def load_all(self) -> List[Dict[str, Any]]:
        """
        載入所有記錄
        
        Returns:
            所有記錄的列表
        """
        self._ensure_file_exists()
        records = []
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line:
                        try:
                            record = json.loads(line)
                            records.append(record)
                        except json.JSONDecodeError as e:
                            print(f"Warning: Invalid JSON at line {line_num}: {e}")
                            continue
        except FileNotFoundError:
            pass  # 文件不存在時返回空列表
            
        return records
    
    def save_all(self, records: List[Dict[str, Any]]) -> None:
        """
        保存所有記錄到文件
        
        Args:
            records: 要保存的記錄列表
        """
        self._ensure_file_exists()
        
        # 寫入臨時文件，然後替換原文件（原子操作）
        temp_file = self.file_path.with_suffix('.tmp')
        
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                for record in records:
                    json_line = json.dumps(record, ensure_ascii=False)
                    f.write(json_line + '\n')
            
            # 原子性替換文件
            shutil.move(str(temp_file), str(self.file_path))
            
        except Exception as e:
            # 清理臨時文件
            if temp_file.exists():
                temp_file.unlink()
            raise e
    
    def get_record_by_index(self, index: int) -> Optional[Dict[str, Any]]:
        """
        根據索引獲取記錄
        
        Args:
            index: 記錄索引 (0-based)
            
        Returns:
            記錄數據或 None
        """
        records = self.load_all()
        if 0 <= index < len(records):
            return records[index]
        return None
    
    def add_record(self, record: Dict[str, Any]) -> int:
        """
        新增記錄
        
        Args:
            record: 要新增的記錄
            
        Returns:
            新增記錄的索引
        """
        records = self.load_all()
        records.append(record)
        self.save_all(records)
        return len(records) - 1
    
    def update_record(self, index: int, record: Dict[str, Any]) -> bool:
        """
        更新指定索引的記錄
        
        Args:
            index: 記錄索引 (0-based)
            record: 新的記錄數據
            
        Returns:
            是否更新成功
        """
        records = self.load_all()
        if 0 <= index < len(records):
            records[index] = record
            self.save_all(records)
            return True
        return False
    
    def update_record_field(self, index: int, field_name: str, field_value: Any) -> bool:
        """
        更新記錄的特定欄位
        
        Args:
            index: 記錄索引 (0-based)
            field_name: 欄位名稱
            field_value: 新的欄位值
            
        Returns:
            是否更新成功
        """
        records = self.load_all()
        if 0 <= index < len(records):
            records[index][field_name] = field_value
            self.save_all(records)
            return True
        return False
    
    def delete_record(self, index: int) -> bool:
        """
        刪除指定索引的記錄
        
        Args:
            index: 記錄索引 (0-based)
            
        Returns:
            是否刪除成功
        """
        records = self.load_all()
        if 0 <= index < len(records):
            del records[index]
            self.save_all(records)
            return True
        return False
    
    def get_record_count(self) -> int:
        """
        獲取記錄總數
        
        Returns:
            記錄總數
        """
        return len(self.load_all())
    
    def search_records(self, field_name: str, field_value: Any) -> List[tuple[int, Dict[str, Any]]]:
        """
        搜索記錄
        
        Args:
            field_name: 搜索的欄位名稱
            field_value: 搜索的欄位值
            
        Returns:
            符合條件的記錄列表，每項包含 (索引, 記錄數據)
        """
        records = self.load_all()
        results = []
        
        for i, record in enumerate(records):
            if record.get(field_name) == field_value:
                results.append((i, record))
                
        return results
    
    def create_backup(self, description: Optional[str] = None) -> str:
        """
        創建數據備份
        
        Args:
            description: 備份描述
            
        Returns:
            備份文件路徑
        """
        if not self.file_path.exists():
            raise FileNotFoundError(f"Source file {self.file_path} does not exist")
        
        # 創建備份目錄
        self.backup_dir.mkdir(exist_ok=True)
        
        # 生成備份文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"backup_{timestamp}.jsonl"
        backup_path = self.backup_dir / backup_filename
        
        # 複製文件
        shutil.copy2(self.file_path, backup_path)
        
        # 保存備份元數據
        metadata = {
            "created_at": datetime.now().isoformat(),
            "source_file": str(self.file_path),
            "record_count": self.get_record_count(),
            "description": description or f"Backup created at {timestamp}"
        }
        
        metadata_path = backup_path.with_suffix('.json')
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        return str(backup_path)
    
    def validate_json_structure(self) -> List[str]:
        """
        驗證 JSONL 文件結構
        
        Returns:
            錯誤訊息列表，空列表表示沒有錯誤
        """
        errors = []
        
        if not self.file_path.exists():
            return ["File does not exist"]
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line:
                        try:
                            json.loads(line)
                        except json.JSONDecodeError as e:
                            errors.append(f"Line {line_num}: Invalid JSON - {e}")
        except Exception as e:
            errors.append(f"File read error: {e}")
            
        return errors