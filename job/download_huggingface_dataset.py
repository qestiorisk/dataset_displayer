#!/usr/bin/env python3
"""
下載 HuggingFace 數據集腳本
"""

import argparse
import sys
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from datasets import load_dataset

# 載入 .env 文件
load_dotenv()


def setup_logging(log_file: str, log_level: str):
    """設置日誌配置"""
    # 創建 logs 目錄
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 配置日誌
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="下載 HuggingFace 數據集")
    parser.add_argument(
        "--dataset", 
        default=os.getenv('DEFAULT_DATASET', 'HuggingFaceH4/Multilingual-Thinking'),
        help=f"HuggingFace 數據集名稱 (預設: {os.getenv('DEFAULT_DATASET', 'HuggingFaceH4/Multilingual-Thinking')})"
    )
    parser.add_argument(
        "--save-dir",
        default=os.getenv('DEFAULT_ORIGINAL_DIR', './datasets/original'),
        help=f"原始數據集保存目錄 (預設: {os.getenv('DEFAULT_ORIGINAL_DIR', './datasets/original')})"
    )
    parser.add_argument(
        "--cache-dir",
        default=None,
        help="數據集快取目錄"
    )
    parser.add_argument(
        "--log-file",
        default=os.path.join(os.getenv('DEFAULT_LOG_DIR', './logs'), 'download.log'),
        help=f"日誌文件路徑 (預設: {os.path.join(os.getenv('DEFAULT_LOG_DIR', './logs'), 'download.log')})"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="日誌級別 (預設: INFO)"
    )
    
    args = parser.parse_args()
    
    # 設置日誌
    logger = setup_logging(args.log_file, args.log_level)
    
    try:
        logger.info(f"開始下載數據集: {args.dataset}")
        
        # 下載數據集
        ds = load_dataset(args.dataset, cache_dir=args.cache_dir)
        
        logger.info(f"數據集下載成功！")
        logger.info(f"數據集類型: {type(ds)}")
        logger.info(f"數據集分割: {list(ds.keys())}")
        
        # 保存原始數據集
        save_dir = os.path.abspath(args.save_dir)
        os.makedirs(save_dir, exist_ok=True)
        
        logger.info(f"保存原始數據集到: {save_dir}")
        ds.save_to_disk(save_dir)
        logger.info("✓ 原始數據集已保存為 Arrow 格式")
        
        # 分析和保存其他格式
        if 'train' in ds:
            logger.info(f"訓練集大小: {len(ds['train'])} 筆數據")
            logger.info(f"特徵欄位: {list(ds['train'].features.keys())}")
            
            # 保存為 JSON Lines 格式（方便人工檢視）
            json_file = os.path.join(save_dir, "dataset.jsonl")
            ds['train'].to_json(json_file)
            logger.info(f"✓ 已保存為 JSON 格式: {json_file}")
            
            # 保存為 Parquet 格式
            parquet_file = os.path.join(save_dir, "dataset.parquet")
            ds['train'].to_parquet(parquet_file)
            logger.info(f"✓ 已保存為 Parquet 格式: {parquet_file}")
            
            # 統計語言分布（如果有 reasoning_language 欄位）
            lang_counts = {}
            if "reasoning_language" in ds["train"].features:
                for example in ds["train"]:
                    lang = example["reasoning_language"]
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
                
                logger.info("語言分布統計:")
                for lang, count in lang_counts.items():
                    percentage = count / len(ds['train']) * 100
                    logger.info(f"  {lang}: {count} 筆 ({percentage:.1f}%)")
            else:
                logger.info("此資料集沒有語言分布資訊")
            
            # 保存數據集資訊
            info_file = os.path.join(save_dir, "dataset_info.json")
            dataset_info = {
                "name": args.dataset.split('/')[-1] if '/' in args.dataset else args.dataset,
                "original_name": args.dataset,
                "description": f"Original dataset downloaded from {args.dataset}",
                "total_samples": len(ds['train']),
                "language_distribution": lang_counts,
                "downloaded_at": datetime.now().isoformat(),
                "features": list(ds['train'].features.keys()),
                "version": "original"
            }
            
            with open(info_file, 'w', encoding='utf-8') as f:
                json.dump(dataset_info, f, ensure_ascii=False, indent=2)
            logger.info(f"✓ 數據集資訊已保存: {info_file}")
        
        logger.info("數據集下載、保存和分析完成！")
        
    except Exception as e:
        logger.error(f"下載數據集時發生錯誤: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
