#!/usr/bin/env python3
"""
註冊 Multilingual Thinking 數據集到 API 數據庫
"""

import json
import requests
import sys
from pathlib import Path


def register_multilingual_thinking_dataset():
    """註冊 multilingual thinking 數據集"""
    
    # 檢查數據集文件是否存在
    dataset_file = Path("./datasets/original/dataset.jsonl")
    info_file = Path("./datasets/original/dataset_info.json")
    
    if not dataset_file.exists():
        print(f"❌ 數據集文件不存在: {dataset_file}")
        print("請先運行: uv run download-dataset")
        return False
    
    if not info_file.exists():
        print(f"❌ 數據集資訊文件不存在: {info_file}")
        print("請先運行: uv run download-dataset")
        return False
    
    # 讀取數據集資訊
    try:
        with open(info_file, 'r', encoding='utf-8') as f:
            dataset_info = json.load(f)
    except Exception as e:
        print(f"❌ 讀取數據集資訊失敗: {e}")
        return False
    
    # 準備註冊數據
    register_data = {
        "name": "multilingual-thinking",
        "source": "local",
        "source_path": str(dataset_file),
        "description": f"HuggingFace Multilingual Thinking dataset - Multi-language reasoning conversations. Total: {dataset_info.get('total_samples', 'unknown')} samples across {len(dataset_info.get('language_distribution', {}))} languages."
    }
    
    # 發送註冊請求
    api_url = "http://127.0.0.1:8000/api/datasets/"
    
    try:
        print("🔄 正在註冊數據集到 API...")
        response = requests.post(api_url, json=register_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 數據集註冊成功！")
            print(f"   ID: {result.get('id')}")
            print(f"   名稱: {result.get('name')}")
            print(f"   狀態: {result.get('status')}")
            print(f"   來源: {result.get('source')}")
            print("\n🚀 現在可以在 /api/datasets/ 中看到此數據集了！")
            return True
            
        elif response.status_code == 400:
            error_detail = response.json().get('detail', 'Unknown error')
            if "already exists" in error_detail.lower():
                print("ℹ️  數據集已經註冊過了")
                return True
            else:
                print(f"❌ 註冊失敗: {error_detail}")
                return False
        else:
            print(f"❌ 註冊失敗: HTTP {response.status_code}")
            print(f"   回應: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 無法連接到 API 服務器")
        print("請確認服務器正在運行: uv run uvicorn app.main:app --reload")
        return False
    except requests.exceptions.Timeout:
        print("❌ 請求超時")
        return False
    except Exception as e:
        print(f"❌ 註冊過程中發生錯誤: {e}")
        return False


def main():
    print("=" * 60)
    print("🗂️  註冊 Multilingual Thinking 數據集")
    print("=" * 60)
    
    success = register_multilingual_thinking_dataset()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ 完成！你現在可以:")
        print("1. 訪問 http://127.0.0.1:8000/docs 查看完整 API")
        print("2. 使用 GET /api/datasets/ 列出所有數據集")
        print("3. 使用 /api/multilingual-thinking/ 的專用端點")
        print("=" * 60)
        return 0
    else:
        print("\n❌ 註冊失敗")
        return 1


if __name__ == "__main__":
    exit(main())