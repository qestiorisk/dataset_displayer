#!/usr/bin/env python3
"""
Simple test script for Datasets Displayer API
Usage: python test_api.py
"""

import requests
import json
from datetime import datetime


BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    print("🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Health check passed: {data['status']}")
        return True
    else:
        print(f"❌ Health check failed: {response.text}")
        return False


def test_root():
    """Test root endpoint."""
    print("\n🔍 Testing root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Root endpoint working: {data['message']}")
        return True
    else:
        print(f"❌ Root endpoint failed: {response.text}")
        return False


def test_list_datasets():
    """Test list datasets endpoint."""
    print("\n🔍 Testing list datasets endpoint...")
    response = requests.get(f"{BASE_URL}/api/datasets/")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ List datasets working: Found {data['total']} datasets")
        return True
    else:
        print(f"❌ List datasets failed: {response.text}")
        return False


def test_create_dataset():
    """Test create dataset endpoint."""
    print("\n🔍 Testing create dataset endpoint...")
    
    dataset_data = {
        "name": f"test_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "source": "huggingface",
        "source_path": "imdb",
        "description": "Test dataset from HuggingFace"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/datasets/",
        json=dataset_data
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Dataset created: ID {data['id']}, Name: {data['name']}")
        return data['id']
    else:
        print(f"❌ Create dataset failed: {response.text}")
        return None


def test_api_docs():
    """Test API documentation endpoint."""
    print("\n🔍 Testing API docs endpoint...")
    response = requests.get(f"{BASE_URL}/docs")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ API docs are accessible at http://localhost:8000/docs")
        return True
    else:
        print(f"❌ API docs failed: {response.text}")
        return False


def main():
    """Run all tests."""
    print("🚀 Starting API tests...\n")
    
    tests = [
        test_health,
        test_root,
        test_list_datasets,
        test_create_dataset,
        test_api_docs
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            result = test()
            if result:
                passed += 1
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection failed. Make sure the server is running at {BASE_URL}")
            break
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your API is working correctly.")
        print("\n📚 Next steps:")
        print("1. Visit http://localhost:8000/docs for interactive API documentation")
        print("2. Try loading a dataset: POST /api/datasets/load")
        print("3. Check the README.md for more usage examples")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")


if __name__ == "__main__":
    main()