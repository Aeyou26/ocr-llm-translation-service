import requests
import time
import os

def test_api():
    base_url = "http://localhost:8001"
    
    # 1. Test Health/Docs
    print(f"Checking server health at {base_url}/docs ...")
    try:
        resp = requests.get(f"{base_url}/docs", timeout=5)
        print(f"Health check status: {resp.status_code}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return

    # 2. Test OCR
    url = f"{base_url}/api/ocr"
    file_path = r"D:\project\XWDTranslation\TestImage\3e19b8c095aee820da385ae40f0e463b.jpg"
    
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    print(f"Sending request to {url} with file {file_path}...")
    
    t_start = time.time()
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            # Add lang parameter explicitly
            data = {'lang': 'ch'}
            response = requests.post(url, files=files, data=data, timeout=600) 
            
        t_end = time.time()
        print(f"Request finished in {t_end - t_start:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print("Response Status: 200 OK")
            print(f"Results count: {len(data.get('results', []))}")
        else:
            print(f"Error: Status Code {response.status_code}")
            print(response.text[:200]) # Print first 200 chars of error
            
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_api()
