
import requests
import os

def test_ocr_api():
    url = "http://localhost:3000/api/ocr"
    file_path = r"d:\project\XWDTranslation\TestImage\1.png"
    
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return

    print(f"Sending request to {url} with file {file_path}...")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files, params={'lang': 'ch'})
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response JSON:")
            print(response.json())
        else:
            print("Error Response:")
            print(response.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_ocr_api()
