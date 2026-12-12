import os
import logging
import sys
import time
import cv2
import numpy as np
from paddleocr import PaddleOCR

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Disable PaddleX model source check
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"

def test_ocr(image_path):
    print(f"Testing OCR on image: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"Error: Image file not found: {image_path}")
        return

    # Initialize PaddleOCR
    base_dir = os.path.dirname(os.path.abspath(__file__))
    inference_dir = os.path.join(base_dir, 'inference')
    
    # Server models paths
    server_det_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_det_server_infer')
    server_rec_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_rec_server_infer')
    cls_dir = os.path.join(inference_dir, 'ch_ppocr_mobile_v2.0_cls_infer')

    print(f"Checking for server models...")
    has_server_models = (
        os.path.exists(os.path.join(server_det_dir, 'inference.pdmodel')) and 
        os.path.exists(os.path.join(server_rec_dir, 'inference.pdmodel'))
    )

    if has_server_models:
        print("Using Server Models for OCR.")
        det_dir = server_det_dir
        rec_dir = server_rec_dir
        det_name = 'PP-OCRv4_server_det'
        rec_name = 'PP-OCRv4_server_rec'
    else:
        print("Server Models incomplete. Falling back to Mobile Models.")
        det_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_det_infer')
        rec_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_rec_infer')
        det_name = 'PP-OCRv4_mobile_det'
        rec_name = 'PP-OCRv4_mobile_rec'

    print(f"Model Dirs: \nDet: {det_dir}\nRec: {rec_dir}\nCls: {cls_dir}")

    try:
        ocr = PaddleOCR(
            text_detection_model_name=det_name, 
            text_detection_model_dir=det_dir,
            text_recognition_model_name=rec_name,
            text_recognition_model_dir=rec_dir,
            use_textline_orientation=False,
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            lang='ch'
        )
        
        print("PaddleOCR initialized successfully.")
        
        print("Running inference...")
        t_start = time.time()
        result = ocr.ocr(image_path)
        t_end = time.time()
        
        print(f"Inference finished in {t_end - t_start:.2f}s")
        
        if not result or result[0] is None:
            print("No text found.")
        else:
            print(f"Result type: {type(result)}")
            print(f"First item type: {type(result[0])}")
            print(f"First item: {result[0]}")
            
            # Try to handle PaddleX format or standard format
            first_item = result[0]
            is_paddlex_format = hasattr(first_item, 'keys') and 'dt_polys' in first_item and 'rec_texts' in first_item
            
            if is_paddlex_format:
                print("Detected PaddleX result format.")
                texts = first_item['rec_texts']
                scores = first_item['rec_scores']
                for text, score in zip(texts, scores):
                    print(f"Text: {text}, Confidence: {score}")
            else:
                print("Detected Standard result format.")
                # If result is just a list of dicts directly?
                if isinstance(first_item, dict) and 'rec_text' in first_item:
                     for item in result:
                        print(f"Text: {item['rec_text']}, Confidence: {item.get('rec_score', 0)}")
                # If result is list of lists
                elif isinstance(first_item, list):
                    for line in result[0]:
                        try:
                            print(f"Text: {line[1][0]}, Confidence: {line[1][1]}")
                        except Exception as e:
                            print(f"Error parsing line: {line}, Error: {e}")
                else:
                    print(f"Unknown format. First item: {first_item}")

    except Exception as e:
        print(f"Error initializing or running PaddleOCR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Use a hardcoded image path for testing
    test_image = r"D:\project\XWDTranslation\TestImage\3e19b8c095aee820da385ae40f0e463b.jpg"
    test_ocr(test_image)
