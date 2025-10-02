#!/usr/bin/env bash
# Quick Start Script - 快速啟動腳本

echo "🚀 Datasets Displayer - Quick Start"
echo "=================================="

# 0. 確保在專案目錄中
if [[ ! -f "pyproject.toml" ]]; then
    echo "❌ 請在專案根目錄執行此腳本"
    exit 1
fi

# 0. 檢查並啟用虛擬環境
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  未檢測到虛擬環境，正在啟用..."
    if [[ -f ".venv/Scripts/activate" ]]; then
        # Windows
        source .venv/Scripts/activate
    elif [[ -f ".venv/bin/activate" ]]; then
        # Linux/Mac
        source .venv/bin/activate
    else
        echo "❌ 找不到虛擬環境，請先執行 'uv sync'"
        exit 1
    fi
    echo "✅ 虛擬環境已啟用: $VIRTUAL_ENV"
else
    echo "✅ 已在虛擬環境中: $VIRTUAL_ENV"
fi

# 1. 檢查資料集
echo ""
echo "📋 步驟 1: 檢查必需資料集..."
uv run check-datasets --required-datasets "squad"

if [ $? -eq 0 ]; then
    echo "✅ 資料集檢查通過！"
else
    echo "⚠️  發現缺少資料集，正在下載..."
    echo ""
    echo "📥 步驟 2: 下載 SQuAD 資料集..."
    uv run download-dataset --dataset "squad" --cache-dir "./datasets"
    
    if [ $? -eq 0 ]; then
        echo "✅ 資料集下載完成！"
    else
        echo "❌ 資料集下載失敗"
        exit 1
    fi
fi

# 2. 啟動伺服器
echo ""
echo "🚀 步驟 3: 啟動 FastAPI 伺服器..."
echo "📍 API 文檔將在: http://127.0.0.1:8000/docs"
echo "🛑 按 Ctrl+C 停止伺服器"
echo ""

uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000