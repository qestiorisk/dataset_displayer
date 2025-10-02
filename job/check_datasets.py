#!/usr/bin/env python3
"""
檢查已下載的 HuggingFace 資料集腳本
"""

import argparse
import sys
import os
import logging
from pathlib import Path
from datasets import load_from_disk
from datasets.utils.file_utils import cached_path
import json


def setup_logging(log_level: str):
    """設置日誌配置"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    return logging.getLogger(__name__)


def check_huggingface_cache():
    """檢查 HuggingFace 快取目錄中的資料集"""
    logger = logging.getLogger(__name__)
    
    # 獲取 HuggingFace 快取目錄
    from datasets.config import HF_DATASETS_CACHE
    cache_dir = Path(HF_DATASETS_CACHE)
    
    logger.info(f"HuggingFace 快取目錄: {cache_dir}")
    
    if not cache_dir.exists():
        logger.warning("HuggingFace 快取目錄不存在")
        return []
    
    datasets_found = []
    
    # 搜尋已下載的資料集
    for item in cache_dir.rglob("*"):
        if item.is_dir() and "datasets" in str(item):
            # 查找資料集配置文件
            config_files = list(item.rglob("dataset_info.json"))
            for config_file in config_files:
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        info = json.load(f)
                    
                    dataset_name = info.get('dataset_name', 'Unknown')
                    dataset_size = info.get('dataset_size', 0)
                    
                    datasets_found.append({
                        'name': dataset_name,
                        'path': str(item),
                        'size': dataset_size,
                        'config_file': str(config_file)
                    })
                    
                except Exception as e:
                    logger.debug(f"無法讀取配置文件 {config_file}: {e}")
    
    return datasets_found


def check_local_datasets(datasets_dir: str):
    """檢查本地資料集目錄"""
    logger = logging.getLogger(__name__)
    
    datasets_path = Path(datasets_dir)
    
    if not datasets_path.exists():
        logger.warning(f"本地資料集目錄不存在: {datasets_path}")
        return []
    
    logger.info(f"檢查本地資料集目錄: {datasets_path}")
    
    local_datasets = []
    
    # 搜尋本地資料集
    for item in datasets_path.iterdir():
        if item.is_dir():
            # 檢查是否包含資料集文件
            dataset_files = list(item.rglob("*.arrow")) + list(item.rglob("*.parquet")) + list(item.rglob("*.json"))
            
            if dataset_files:
                total_size = sum(f.stat().st_size for f in dataset_files if f.exists())
                
                local_datasets.append({
                    'name': item.name,
                    'path': str(item),
                    'files': len(dataset_files),
                    'size': total_size
                })
    
    return local_datasets


def format_size(size_bytes):
    """格式化檔案大小"""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"


def main():
    parser = argparse.ArgumentParser(description="檢查已下載的資料集")
    parser.add_argument(
        "--datasets-dir",
        default="./datasets",
        help="本地資料集目錄 (預設: ./datasets)"
    )
    parser.add_argument(
        "--check-cache",
        action="store_true",
        help="檢查 HuggingFace 快取目錄"
    )
    parser.add_argument(
        "--required-datasets",
        nargs="+",
        default=["HuggingFaceH4/Multilingual-Thinking"],
        help="必需的資料集列表"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="日誌級別 (預設: INFO)"
    )
    
    args = parser.parse_args()
    
    # 設置日誌
    logger = setup_logging(args.log_level)
    
    logger.info("開始檢查資料集狀態...")
    
    # 檢查本地資料集
    local_datasets = check_local_datasets(args.datasets_dir)
    
    logger.info(f"\n本地資料集 (在 {args.datasets_dir}):")
    if local_datasets:
        for ds in local_datasets:
            logger.info(f"  [OK] {ds['name']}")
            logger.info(f"     路徑: {ds['path']}")
            logger.info(f"     檔案數: {ds['files']}")
            logger.info(f"     大小: {format_size(ds['size'])}")
    else:
        logger.info("  [NONE] 未找到本地資料集")
    
    # 檢查 HuggingFace 快取
    if args.check_cache:
        cached_datasets = check_huggingface_cache()
        
        logger.info(f"\nHuggingFace 快取資料集:")
        if cached_datasets:
            for ds in cached_datasets:
                logger.info(f"  [OK] {ds['name']}")
                logger.info(f"     路徑: {ds['path']}")
                logger.info(f"     大小: {format_size(ds['size'])}")
        else:
            logger.info("  [NONE] 未找到快取資料集")
    
    # 檢查必需資料集
    logger.info(f"\n必需資料集檢查:")
    all_found_datasets = set()
    
    # 收集所有找到的資料集名稱
    for ds in local_datasets:
        all_found_datasets.add(ds['name'])
    
    if args.check_cache:
        for ds in cached_datasets:
            all_found_datasets.add(ds['name'])
    
    missing_datasets = []
    for required in args.required_datasets:
        # 檢查完整名稱或部分匹配
        found = any(required in found or found in required for found in all_found_datasets)
        
        if found:
            logger.info(f"  [OK] {required}")
        else:
            logger.warning(f"  [MISSING] {required} (未找到)")
            missing_datasets.append(required)
    
    # 總結
    if missing_datasets:
        logger.error(f"\n[ERROR] 缺少必需資料集: {missing_datasets}")
        logger.error("請執行以下指令下載資料集:")
        for dataset in missing_datasets:
            logger.error(f"  uv run download-dataset --dataset {dataset}")
        sys.exit(1)
    else:
        logger.info(f"\n[SUCCESS] 所有必需資料集都已準備就緒！")
        logger.info("可以安全啟動服務器。")


if __name__ == "__main__":
    main()