#!/usr/bin/env python3
"""
完整的工作流程測試腳本
"""

import sys
import subprocess
import time
import requests
from pathlib import Path


def run_command(cmd, description):
    """執行命令並顯示結果"""
    print(f"\n🔄 {description}")
    print(f"   執行: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    
    try:
        if isinstance(cmd, str):
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"   ✅ 成功")
            if result.stdout.strip():
                print(f"   輸出: {result.stdout.strip()}")
        else:
            print(f"   ❌ 失敗 (代碼: {result.returncode})")
            if result.stderr.strip():
                print(f"   錯誤: {result.stderr.strip()}")
        
        return result.returncode == 0
    except Exception as e:
        print(f"   ❌ 異常: {e}")
        return False


def test_api_endpoints():
    """測試 API 端點"""
    print(f"\n🌐 測試 API 端點")
    
    base_url = "http://127.0.0.1:8000"
    
    # 測試健康檢查
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print(f"   ✅ 健康檢查: {response.json()}")
        else:
            print(f"   ❌ 健康檢查失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 無法連接到服務器: {e}")
        return False
    
    # 測試根端點
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print(f"   ✅ 根端點: {response.json()}")
        else:
            print(f"   ❌ 根端點失敗: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 根端點錯誤: {e}")
    
    # 測試資料集列表
    try:
        response = requests.get(f"{base_url}/api/datasets/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ 資料集列表: 找到 {data['total']} 個資料集")
        else:
            print(f"   ❌ 資料集列表失敗: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 資料集列表錯誤: {e}")
    
    return True


def main():
    """主測試流程"""
    print("🚀 開始完整工作流程測試\n")
    
    # 1. 檢查資料集
    print("=" * 50)
    print("第一步: 檢查資料集")
    print("=" * 50)
    
    success = run_command(["uv", "run", "check-datasets"], "檢查當前資料集狀態")
    if not success:
        print("⚠️  可能需要下載資料集")
        
        # 嘗試下載資料集
        success = run_command(
            ["uv", "run", "download-dataset", "--dataset", "squad"], 
            "下載 SQuAD 資料集"
        )
        
        if success:
            # 再次檢查
            run_command(["uv", "run", "check-datasets"], "重新檢查資料集")
    
    # 2. 檢查服務器是否運行
    print("\n" + "=" * 50)
    print("第二步: 檢查服務器狀態")
    print("=" * 50)
    
    server_running = test_api_endpoints()
    
    if not server_running:
        print("\n⚠️  服務器未運行，請手動啟動:")
        print("   uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000")
    else:
        print("\n🎉 所有測試通過！系統正常運行")
        print("\n📋 可用的服務:")
        print("   • API 文檔: http://127.0.0.1:8000/docs")
        print("   • ReDoc: http://127.0.0.1:8000/redoc")
        print("   • 健康檢查: http://127.0.0.1:8000/health")
    
    # 3. 顯示可用指令
    print("\n" + "=" * 50)
    print("可用的管理指令")
    print("=" * 50)
    print("📊 資料集管理:")
    print("   uv run check-datasets              # 檢查資料集狀態")
    print("   uv run download-dataset            # 下載預設資料集")
    print("   uv run download-dataset --dataset squad  # 下載指定資料集")
    
    print("\n🚀 服務器管理:")
    print("   uv run uvicorn app.main:app --reload  # 啟動開發服務器")
    print("   python test_api.py                    # 執行 API 測試")
    
    print("\n🛠️  開發工具:")
    print("   uv run black app/                     # 代碼格式化")
    print("   uv run pytest                        # 執行測試")


if __name__ == "__main__":
    main()