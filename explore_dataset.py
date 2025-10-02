#!/usr/bin/env python3
"""
探索 HuggingFace 數據集內容
"""

import json
from datasets import load_dataset
from pathlib import Path


def explore_multilingual_thinking():
    """探索 Multilingual-Thinking 數據集"""
    print("🔍 載入 HuggingFaceH4/Multilingual-Thinking 數據集...")
    
    # 載入數據集
    dataset = load_dataset("HuggingFaceH4/Multilingual-Thinking")
    train_data = dataset['train']
    
    print(f"📊 數據集基本資訊:")
    print(f"  - 總筆數: {len(train_data)}")
    print(f"  - 欄位: {list(train_data.features.keys())}")
    print()
    
    # 查看欄位詳細資訊
    print("📋 欄位詳細資訊:")
    for feature_name, feature_type in train_data.features.items():
        print(f"  - {feature_name}: {feature_type}")
    print()
    
    # 語言分布統計
    print("🌍 語言分布:")
    lang_counts = {}
    for example in train_data:
        lang = example["reasoning_language"]
        lang_counts[lang] = lang_counts.get(lang, 0) + 1
    
    for lang, count in sorted(lang_counts.items()):
        percentage = count / len(train_data) * 100
        print(f"  - {lang}: {count} 筆 ({percentage:.1f}%)")
    print()
    
    # 查看第一筆資料的結構
    print("📝 第一筆資料結構:")
    first_example = train_data[0]
    
    for key, value in first_example.items():
        if isinstance(value, str):
            preview = value[:100] + "..." if len(value) > 100 else value
            print(f"  - {key}: '{preview}' (字串, 長度: {len(value)})")
        elif isinstance(value, list):
            print(f"  - {key}: 列表, 長度: {len(value)}")
            if value and isinstance(value[0], dict):
                print(f"    └─ 每個元素包含: {list(value[0].keys())}")
        else:
            print(f"  - {key}: {type(value).__name__} = {value}")
    print()
    
    # 深入查看 messages 結構（如果存在）
    if "messages" in first_example and first_example["messages"]:
        print("💬 Messages 結構樣本:")
        messages = first_example["messages"][:2]  # 只看前兩個
        for i, msg in enumerate(messages):
            print(f"  Message {i+1}:")
            for key, value in msg.items():
                preview = value[:80] + "..." if isinstance(value, str) and len(value) > 80 else value
                print(f"    - {key}: {preview}")
        print()
    
    # 查看不同語言的樣本
    print("🔤 各語言樣本 (user 欄位):")
    seen_languages = set()
    for example in train_data:
        lang = example["reasoning_language"]
        if lang not in seen_languages and len(seen_languages) < 3:
            seen_languages.add(lang)
            user_content = example["user"][:150] + "..." if len(example["user"]) > 150 else example["user"]
            print(f"  {lang}: {user_content}")
    print()
    
    return dataset


def main():
    """主函數"""
    print("=" * 60)
    print("🚀 探索 HuggingFaceH4/Multilingual-Thinking 數據集")
    print("=" * 60)
    print()
    
    try:
        dataset = explore_multilingual_thinking()
        
        print("✅ 數據集探索完成！")
        print("💡 這個數據集包含多語言思維推理對話，適合用來:")
        print("  - 多語言對話系統訓練")
        print("  - 推理能力分析")
        print("  - 語言間思維模式比較")
        
    except Exception as e:
        print(f"❌ 探索數據集時發生錯誤: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())