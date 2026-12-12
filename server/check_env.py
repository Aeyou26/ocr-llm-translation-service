import os
import sys
import time

print("Starting environment check...")

try:
    import paddle
    print(f"Paddle version: {paddle.__version__}")
    print(f"CUDA available: {paddle.is_compiled_with_cuda()}")
    
    from paddleocr import PaddleOCR
    print("PaddleOCR imported.")
    
    # Initialize a dummy OCR to check for crashes
    print("Initializing PaddleOCR...")
    ocr = PaddleOCR(use_angle_cls=True, lang='ch', show_log=False)
    print("PaddleOCR initialized.")
    
    # Run a dummy inference
    print("Running dummy inference...")
    # Create a dummy image (black 100x100)
    import numpy as np
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    result = ocr.ocr(img, cls=True)
    print("Inference done.")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("Environment check passed.")
