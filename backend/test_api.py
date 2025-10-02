#!/usr/bin/env python3
"""
Test script to verify the API endpoints work correctly.
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("Testing /api/health...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_list_files():
    """Test list files endpoint."""
    print("Testing /api/files...")
    response = requests.get(f"{BASE_URL}/api/files")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_upload(pdf_path: str):
    """Test PDF upload."""
    print(f"Testing upload of {pdf_path}...")
    
    if not Path(pdf_path).exists():
        print(f"Error: {pdf_path} does not exist")
        return None
    
    with open(pdf_path, 'rb') as f:
        files = {'file': (Path(pdf_path).name, f, 'application/pdf')}
        response = requests.post(f"{BASE_URL}/api/upload-pdf", files=files)
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    print()
    
    return data.get('filename') if response.status_code == 200 else None

def test_process(filename: str):
    """Test PDF processing."""
    print(f"Testing processing of {filename}...")
    response = requests.post(f"{BASE_URL}/api/process-pdf/{filename}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

if __name__ == "__main__":
    print("="*80)
    print("OSS Finder API Test Suite")
    print("="*80)
    print()
    
    # Test 1: Health check
    try:
        test_health()
    except Exception as e:
        print(f"Health check failed: {e}")
        print("Make sure the API server is running: python3 api.py")
        exit(1)
    
    # Test 2: List files
    try:
        test_list_files()
    except Exception as e:
        print(f"List files failed: {e}")
    
    # Test 3: Upload (if you have a test PDF)
    test_pdf = "files/sample.pdf"
    if Path(test_pdf).exists():
        try:
            filename = test_upload(test_pdf)
            
            if filename:
                # Test 4: Process
                test_process(filename)
        except Exception as e:
            print(f"Upload/Process failed: {e}")
    else:
        print(f"Skipping upload test - no test PDF at {test_pdf}")
    
    print("="*80)
    print("Tests complete!")
    print("="*80)
