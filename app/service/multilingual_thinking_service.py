

import json
import os
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional, Any
from dotenv import load_dotenv

from app.schemas.multilingual_thinking import (
    MultilingualThinkingEntry, 
    DatasetInfo, 
    DatasetStats,
    Message
)

load_dotenv()


class MultilingualThinkingService:
    """多語言思維推理數據集服務"""
    
    def __init__(self):
        self.dataset_dir = Path(os.getenv('DEFAULT_ORIGINAL_DIR', './datasets/original'))
        self.jsonl_file = self.dataset_dir / "dataset.jsonl"
        self.info_file = self.dataset_dir / "dataset_info.json"
        self.parquet_file = self.dataset_dir / "dataset.parquet"
        
        # 快取數據
        self._data_cache: Optional[List[Dict]] = None
        self._info_cache: Optional[DatasetInfo] = None
        self._stats_cache: Optional[DatasetStats] = None
    
    def _load_jsonl_data(self) -> List[Dict]:
        """載入 JSONL 數據"""
        if self._data_cache is not None:
            return self._data_cache
            
        if not self.jsonl_file.exists():
            raise FileNotFoundError(f"數據集文件不存在: {self.jsonl_file}")
        
        data = []
        with open(self.jsonl_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        
        self._data_cache = data
        return data
    
    def _load_info(self) -> DatasetInfo:
        """載入數據集基本資訊"""
        if self._info_cache is not None:
            return self._info_cache
            
        if not self.info_file.exists():
            raise FileNotFoundError(f"數據集資訊文件不存在: {self.info_file}")
        
        with open(self.info_file, 'r', encoding='utf-8') as f:
            info_data = json.load(f)
        
        self._info_cache = DatasetInfo(**info_data)
        return self._info_cache
    
    def _calculate_stats(self) -> DatasetStats:
        """計算數據集統計資訊"""
        if self._stats_cache is not None:
            return self._stats_cache
        
        data = self._load_jsonl_data()
        
        # 基本統計
        total_records = len(data)
        
        # 語言統計
        language_counts = {}
        for entry in data:
            lang = entry.get("reasoning_language", "unknown")
            language_counts[lang] = language_counts.get(lang, 0) + 1
        
        available_languages = list(language_counts.keys())
        
        # 內容長度統計
        content_lengths = {
            "user": [],
            "analysis": [],
            "final": [],
            "developer": []
        }
        
        for entry in data:
            for field in content_lengths.keys():
                if field in entry and entry[field]:
                    content_lengths[field].append(len(entry[field]))
        
        avg_content_length = {}
        for field, lengths in content_lengths.items():
            avg_content_length[field] = sum(lengths) / len(lengths) if lengths else 0
        
        # 特徵資訊
        feature_info = {}
        if data:
            sample_entry = data[0]
            for key, value in sample_entry.items():
                if key == "messages" and isinstance(value, list):
                    feature_info[key] = {
                        "type": "list[object]",
                        "avg_length": sum(len(entry.get("messages", [])) for entry in data) / len(data),
                        "sample_structure": list(value[0].keys()) if value else []
                    }
                else:
                    feature_info[key] = {
                        "type": type(value).__name__,
                        "sample": str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                    }
        
        self._stats_cache = DatasetStats(
            total_records=total_records,
            available_languages=available_languages,
            language_counts=language_counts,
            avg_content_length=avg_content_length,
            feature_info=feature_info
        )
        
        return self._stats_cache
    
    def get_entries(self, start_index: int, end_index: int) -> List[MultilingualThinkingEntry]:
        """獲取指定範圍的數據條目"""
        data = self._load_jsonl_data()
        
        # 驗證範圍
        total_count = len(data)
        if start_index < 0:
            start_index = 0
        if end_index > total_count:
            end_index = total_count
        if start_index >= end_index:
            return []
        
        # 提取指定範圍的數據
        slice_data = data[start_index:end_index]
        
        # 轉換為 Pydantic 模型
        entries = []
        for item in slice_data:
            # 處理 messages 欄位
            messages = []
            for msg in item.get("messages", []):
                messages.append(Message(**msg))
            
            entry = MultilingualThinkingEntry(
                reasoning_language=item["reasoning_language"],
                developer=item["developer"],
                user=item["user"],
                analysis=item["analysis"],
                final=item["final"],
                messages=messages
            )
            entries.append(entry)
        
        return entries
    
    def get_info(self) -> DatasetInfo:
        """獲取數據集基本資訊"""
        return self._load_info()
    
    def get_stats(self) -> DatasetStats:
        """獲取數據集統計資訊"""
        return self._calculate_stats()
    
    def get_total_count(self) -> int:
        """獲取數據集總數"""
        data = self._load_jsonl_data()
        return len(data)
    
    def search_by_language(self, language: str) -> List[int]:
        """按語言搜索，返回索引列表"""
        data = self._load_jsonl_data()
        indices = []
        
        for i, entry in enumerate(data):
            if entry.get("reasoning_language", "").lower() == language.lower():
                indices.append(i)
        
        return indices
    
    def reload_data(self):
        """重新載入數據（清除快取）"""
        self._data_cache = None
        self._info_cache = None
        self._stats_cache = None