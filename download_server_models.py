import os
import requests
import tarfile
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("model_downloader")

MODELS = {
    "ch_PP-OCRv4_server_det_infer": "https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_det_server_infer.tar",
    "ch_PP-OCRv4_server_rec_infer": "https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_rec_server_infer.tar"
}

INFERENCE_DIR = os.path.join(os.getcwd(), "inference")

def download_and_extract(name, url):
    target_dir = os.path.join(INFERENCE_DIR, name)
    os.makedirs(target_dir, exist_ok=True)
    
    tar_path = os.path.join(INFERENCE_DIR, f"{name}.tar")
    
    if os.path.exists(os.path.join(target_dir, "inference.pdmodel")):
        logger.info(f"Model {name} already exists and seems complete. Skipping.")
        return

    logger.info(f"Downloading {name} from {url}...")
    try:
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
        with open(tar_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"Extracting {tar_path}...")
        with tarfile.open(tar_path) as tar:
            # The tar usually contains a folder with the same name or slightly different
            # Let's extract to inference dir and then rename if necessary
            tar.extractall(path=INFERENCE_DIR)
        
        # Cleanup
        os.remove(tar_path)
        logger.info(f"Successfully downloaded and extracted {name}")
        
    except Exception as e:
        logger.error(f"Failed to download or extract {name}: {e}")

if __name__ == "__main__":
    os.makedirs(INFERENCE_DIR, exist_ok=True)
    for name, url in MODELS.items():
        download_and_extract(name, url)
