#!/usr/bin/env python3
"""
環境檢查腳本 - 確保開發環境正確設置
"""

import sys
import os
from pathlib import Path
import subprocess


def check_virtual_env():
    """檢查虛擬環境"""
    print("🔍 檢查虛擬環境...")
    
    virtual_env = os.environ.get('VIRTUAL_ENV')
    if not virtual_env:
        print("❌ 未檢測到虛擬環境")
        print("請執行以下指令啟用虛擬環境:")
        if os.name == 'nt':  # Windows
            print("  .venv\\Scripts\\activate.bat")
        else:  # Linux/Mac
            print("  source .venv/bin/activate")
        return False
    
    print(f"✅ 虛擬環境已啟用: {virtual_env}")
    
    # 檢查是否在正確的專案虛擬環境中
    current_dir = Path.cwd()
    expected_venv = current_dir / ".venv"
    
    if Path(virtual_env).resolve() == expected_venv.resolve():
        print("✅ 在正確的專案虛擬環境中")
        return True
    else:
        print(f"⚠️  可能在錯誤的虛擬環境中")
        print(f"   當前: {virtual_env}")
        print(f"   期望: {expected_venv}")
        return False


def check_python_version():
    """檢查 Python 版本"""
    print("\n🔍 檢查 Python 版本...")
    
    version = sys.version_info
    print(f"Python 版本: {version.major}.{version.minor}.{version.micro}")
    
    if version >= (3, 11):
        print("✅ Python 版本符合要求 (>=3.11)")
        return True
    else:
        print("❌ Python 版本不符合要求，需要 Python 3.11+")
        return False


def check_uv_installation():
    """檢查 uv 安裝"""
    print("\n🔍 檢查 uv 安裝...")
    
    try:
        result = subprocess.run(['uv', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ uv 版本: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ uv 未安裝或無法執行")
        print("請安裝 uv: https://docs.astral.sh/uv/getting-started/installation/")
        return False


def check_project_structure():
    """檢查專案結構"""
    print("\n🔍 檢查專案結構...")
    
    required_files = [
        "pyproject.toml",
        "app/main.py",
        "job/download_huggingface_dataset.py",
        "job/check_datasets.py"
    ]
    
    all_good = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} (缺失)")
            all_good = False
    
    return all_good


def check_dependencies():
    """檢查依賴套件"""
    print("\n🔍 檢查依賴套件...")
    
    try:
        import fastapi
        print(f"✅ FastAPI: {fastapi.__version__}")
    except ImportError:
        print("❌ FastAPI 未安裝")
        return False
    
    try:
        import datasets
        print(f"✅ Datasets: {datasets.__version__}")
    except ImportError:
        print("❌ Datasets 未安裝")
        return False
    
    try:
        import sqlmodel
        print(f"✅ SQLModel: {sqlmodel.__version__}")
    except ImportError:
        print("❌ SQLModel 未安裝")
        return False
    
    return True


def main():
    """主函數"""
    print("🔧 Datasets Displayer - 環境檢查")
    print("=" * 40)
    
    checks = [
        check_virtual_env(),
        check_python_version(),
        check_uv_installation(),
        check_project_structure(),
        check_dependencies()
    ]
    
    print("\n" + "=" * 40)
    
    if all(checks):
        print("🎉 所有檢查都通過！環境設置正確。")
        print("\n你可以執行以下指令啟動專案:")
        print("  uv run check-datasets")
        print("  uv run download-dataset --dataset squad")
        print("  uv run uvicorn app.main:app --reload")
        return 0
    else:
        print("❌ 發現問題，請修正上述錯誤後再試。")
        return 1


if __name__ == "__main__":
    sys.exit(main())