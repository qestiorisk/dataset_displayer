@echo off
REM Quick Start Script for Windows - 快速啟動腳本 (Windows)

echo 🚀 Datasets Displayer - Quick Start (Windows)
echo =============================================

REM 0. 確保在專案目錄中
if not exist "pyproject.toml" (
    echo ❌ 請在專案根目錄執行此腳本
    exit /b 1
)

REM 0. 檢查並啟用虛擬環境
if "%VIRTUAL_ENV%"=="" (
    echo ⚠️  未檢測到虛擬環境，正在啟用...
    if exist ".venv\Scripts\activate.bat" (
        call .venv\Scripts\activate.bat
        echo ✅ 虛擬環境已啟用: %VIRTUAL_ENV%
    ) else (
        echo ❌ 找不到虛擬環境，請先執行 'uv sync'
        exit /b 1
    )
) else (
    echo ✅ 已在虛擬環境中: %VIRTUAL_ENV%
)

REM 1. 檢查資料集
echo.
echo 📋 步驟 1: 檢查必需資料集...
uv run check-datasets --required-datasets "squad"

if %errorlevel% equ 0 (
    echo ✅ 資料集檢查通過！
) else (
    echo ⚠️  發現缺少資料集，正在下載...
    echo.
    echo 📥 步驟 2: 下載 SQuAD 資料集...
    uv run download-dataset --dataset "squad" --cache-dir "./datasets"
    
    if %errorlevel% equ 0 (
        echo ✅ 資料集下載完成！
    ) else (
        echo ❌ 資料集下載失敗
        exit /b 1
    )
)

REM 2. 啟動伺服器
echo.
echo 🚀 步驟 3: 啟動 FastAPI 伺服器...
echo 📍 API 文檔將在: http://127.0.0.1:8000/docs
echo 🛑 按 Ctrl+C 停止伺服器
echo.

uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000