
import os
import sys
import traceback
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Force disable PaddleX check
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"

print("Starting PaddleOCR standalone test...")

try:
    from paddleocr import PaddleOCR
    import paddle
    print(f"PaddlePaddle version: {paddle.__version__}")
    
    print("Initializing PaddleOCR with local Mobile models...")
    
    # Explicitly check paths first
    paths = {
        'det': './inference/ch_PP-OCRv4_det_infer',
        'rec': './inference/ch_PP-OCRv4_rec_infer',
        'cls': './inference/ch_ppocr_mobile_v2.0_cls_infer'
    }
    
    for name, path in paths.items():
        abs_path = os.path.abspath(path)
        exists = os.path.exists(abs_path)
        print(f"Checking {name} path: {abs_path} -> Exists: {exists}")
        if exists:
             print(f"Contents of {name}: {os.listdir(abs_path)}")
        else:
             print(f"ERROR: Path {abs_path} does not exist!")

    ocr = PaddleOCR(
        text_detection_model_name='PP-OCRv4_mobile_det', 
        text_detection_model_dir='./inference/ch_PP-OCRv4_det_infer',
        text_recognition_model_name='PP-OCRv4_mobile_rec', # Fixed name to match inference.yml
        text_recognition_model_dir='./inference/ch_PP-OCRv4_rec_infer',
        textline_orientation_model_name='PP-LCNet_x1_0_textline_ori',
        textline_orientation_model_dir='./inference/ch_ppocr_mobile_v2.0_cls_infer',
        use_textline_orientation=True, 
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        # use_angle_cls=True, # REMOVED THIS
        lang='ch',
        # use_gpu=False, # REMOVED THIS
        # show_log=True # REMOVED THIS
    )
    
    print("PaddleOCR initialized successfully.")
    
    image_path = r"d:\project\XWDTranslation\TestImage\1.png"
    if os.path.exists(image_path):
        print(f"Running inference on {image_path}...")
        result = ocr.ocr(image_path)
        print("Inference result:")
        print(result)
    else:
        print(f"Test image not found at {image_path}")

except Exception as e:
    print("CRITICAL ERROR CAUGHT:")
    print(f"Type: {type(e)}")
    print(f"Message: {e}")
    traceback.print_exc()

print("Test script finished.")
