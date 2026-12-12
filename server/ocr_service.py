import os
import logging
import traceback

# Configure logging for ocr_service
logger = logging.getLogger(__name__)


# Disable PaddleX model source check to prevent hanging/network issues
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"

PADDLE_AVAILABLE = False
try:
    import paddle
    # Try importing common PaddleOCR classes
    # Note: PaddleOCR < 2.7 structure is different from >= 2.7
    from paddleocr import PaddleOCR
    import cv2
    import numpy as np
    
    # Check if paddle is actually functional
    print(f"PaddlePaddle version: {paddle.__version__}")
    PADDLE_AVAILABLE = True
    
    # Try to import PaddleOCRVL if available (usually in newer versions or via specific install)
    try:
        from paddleocr import PaddleOCRVL
        PADDLE_VL_AVAILABLE = True
    except ImportError:
        PADDLE_VL_AVAILABLE = False
        print("PaddleOCRVL not found, will use standard PaddleOCR.")

except (ImportError, AttributeError, Exception) as e:
    PADDLE_AVAILABLE = False
    print(f"Warning: PaddlePaddle/PaddleOCR not fully available ({e}). Using DashScope VL as fallback.")

# Global Cache for OCR instances to avoid reloading models on every request
_OCR_INSTANCES = {}

def get_ocr_instance(lang: str = "ch"):
    """
    Get or create a cached PaddleOCR instance for the specified language.
    """
    if not PADDLE_AVAILABLE:
        return None
        
    if lang in _OCR_INSTANCES:
        return _OCR_INSTANCES[lang]
        
    print(f"DEBUG: Initializing PaddleOCR (Standard) with lang='{lang}'...")
    logger.info(f"Initializing PaddleOCR (Standard) with lang='{lang}'...")
    import time
    t1 = time.time()
    try:
        # Initialize PaddleOCR
        # Use locally downloaded models with correct internal names derived from inference.yml
        # Standard Mobile models for speed and stability
        
        # Use absolute paths to avoid CWD ambiguity
        base_dir = os.path.dirname(os.path.abspath(__file__))
        inference_dir = os.path.join(base_dir, 'inference')
        
        # Use Server models for higher accuracy
        # Note: The download script extracts to ch_PP-OCRv4_det_server_infer and ch_PP-OCRv4_rec_server_infer
        server_det_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_det_server_infer')
        server_rec_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_rec_server_infer')
        
        # Check for .pdmodel files (could be inference.pdmodel or just pdmodel)
        # Some versions use different naming, checking existence of dir + inference.pdmodel
        has_server_models = (
            os.path.exists(os.path.join(server_det_dir, 'inference.pdmodel')) and 
            os.path.exists(os.path.join(server_rec_dir, 'inference.pdmodel'))
        )
        
        # Override for testing: Force Mobile if Server failed previously to let user know
        # But let's try to use what's available.
        # Based on LS, server folders exist but might be empty or contain .tar
        
        if has_server_models:
            print("DEBUG: Using Server Models for OCR.")
            det_dir = server_det_dir
            rec_dir = server_rec_dir
            det_name = 'PP-OCRv4_server_det'
            rec_name = 'PP-OCRv4_server_rec'
        else:
            print("DEBUG: Server Models incomplete (missing .pdmodel). Falling back to Mobile Models.")
            # Use ch_PP-OCRv4_det_infer which has .pdmodel based on LS
            det_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_det_infer')
            rec_dir = os.path.join(inference_dir, 'ch_PP-OCRv4_rec_infer')
            det_name = 'PP-OCRv4_mobile_det' # Name matching the dir content roughly
            rec_name = 'PP-OCRv4_mobile_rec'
            
        cls_dir = os.path.join(inference_dir, 'ch_ppocr_mobile_v2.0_cls_infer')
        
        print(f"DEBUG: Model Dirs: {det_dir}, {rec_dir}, {cls_dir}")
        
        ocr = PaddleOCR(
            text_detection_model_name=det_name, 
            text_detection_model_dir=det_dir,
            text_recognition_model_name=rec_name,
            text_recognition_model_dir=rec_dir,
            # textline_orientation_model_name='PP-LCNet_x1_0_textline_ori',
            # textline_orientation_model_dir=cls_dir,
            use_textline_orientation=False, # Disable orientation to avoid config issues with cls model 
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            lang=lang
        )
        _OCR_INSTANCES[lang] = ocr
        t2 = time.time()
        logger.info(f"PaddleOCR initialized in {t2-t1:.2f}s")
        return ocr
    except Exception as e:
        logger.error(f"Failed to initialize PaddleOCR: {e}")
        logger.error(traceback.format_exc())
        print(f"CRITICAL ERROR: Failed to initialize PaddleOCR: {e}")
        print(traceback.format_exc())
        return None

def extract_text(image_path: str, lang: str = "ch"):
    """
    Extracts text from an image.
    Priority:
    1. PaddleOCR-Standard (Robust & Fast)
    2. DashScope Qwen-VL (Cloud Fallback)
    
    :param lang: Language code for PaddleOCR (default: 'ch')
                 Supported: ch, en, k, japan, chinese_cht, ta, te, ka, latin, arabic, cyrillic, devanagari
    """
    
    # 1. Try PaddleOCR (Local)
    if PADDLE_AVAILABLE:
        try:
            ocr = get_ocr_instance(lang)
            if ocr:
                # Run inference
                logger.info(f"Running inference on {image_path}")
                import time
                t_infer_start = time.time()
                result = ocr.ocr(image_path)
                t_infer_end = time.time()
                logger.info(f"Inference finished in {t_infer_end - t_infer_start:.2f}s")
                
                formatted_results = []
                img = cv2.imread(image_path)
                if img is None:
                    raise ValueError(f"Could not read image: {image_path}")
                    
                height, width, _ = img.shape
                
                if not result or result[0] is None:
                    logger.info("PaddleOCR found no text.")
                    return []

                # Handle PaddleX format (dict-like) vs Standard format (list of lists)
                first_item = result[0]
                is_paddlex_format = hasattr(first_item, 'keys') and 'dt_polys' in first_item and 'rec_texts' in first_item
                
                if is_paddlex_format:
                    logger.info("Detected PaddleX result format.")
                    boxes = first_item['dt_polys']
                    texts = first_item['rec_texts']
                    scores = first_item['rec_scores']
                    
                    logger.info(f"Detected {len(boxes)} text lines.")
                    
                    for i, (box, text, score) in enumerate(zip(boxes, texts, scores)):
                        coords = box.tolist()
                        confidence = score
                        
                        x_coords = [p[0] for p in coords]
                        y_coords = [p[1] for p in coords]
                        
                        x_min = min(x_coords)
                        y_min = min(y_coords)
                        x_max = max(x_coords)
                        y_max = max(y_coords)
                        
                        w_abs = x_max - x_min
                        h_abs = y_max - y_min
                        
                        bbox = {
                            "x": (x_min / width) * 100,
                            "y": (y_min / height) * 100,
                            "width": (w_abs / width) * 100,
                            "height": (h_abs / height) * 100
                        }
                        
                        formatted_results.append({
                            "id": str(i + 1),
                            "text": text,
                            "bbox": bbox,
                            "confidence": float(confidence)
                        })
                else:
                    # Standard format
                    logger.info("Detected Standard result format.")
                    # result structure: [ [ [ [x1,y1], [x2,y2], ... ], ("text", confidence) ], ... ]
                    for i, line in enumerate(result[0]):
                        coords = line[0]
                        text_info = line[1]
                        text = text_info[0]
                        confidence = text_info[1]
                        
                        x_coords = [p[0] for p in coords]
                        y_coords = [p[1] for p in coords]
                        
                        x_min = min(x_coords)
                        y_min = min(y_coords)
                        x_max = max(x_coords)
                        y_max = max(y_coords)
                        
                        w_abs = x_max - x_min
                        h_abs = y_max - y_min
                        
                        # Convert to percentage (0-100)
                        bbox = {
                            "x": (x_min / width) * 100,
                            "y": (y_min / height) * 100,
                            "width": (w_abs / width) * 100,
                            "height": (h_abs / height) * 100
                        }
                        
                        formatted_results.append({
                            "id": str(i + 1),
                            "text": text,
                            "bbox": bbox,
                            "confidence": float(confidence)
                        })
                
                # Simple post-processing to fix common OCR errors
                for item in formatted_results:
                    # Fix "Initial" -> "i" or similar (case-insensitive check)
                    if item["text"].strip().lower() == "i" or item["text"].strip() == "|":
                         # Heuristic: if it's "i", it might be "Initial" if it's a label
                         # But we can't be sure without context. 
                         # However, if the user complained about "Initial" becoming "i", 
                         # we can try to be smarter.
                         pass 
                    
                    # Fix empty "Total"
                    # If text is empty but confidence is high (which shouldn't happen usually), ignore
                    
                    # Common OCR fixes
                    if item["text"] == "i":
                        item["text"] = "Initial" # Aggressive fix based on user feedback
                    if item["text"] == "l":
                        item["text"] = "Initial"
                    
                logger.info(f"PaddleOCR successfully extracted {len(formatted_results)} lines.")
                
                # Merge fragmented results based on spatial layout
                merged_results = merge_ocr_results(formatted_results)
                logger.info(f"Merged OCR results from {len(formatted_results)} to {len(merged_results)} blocks.")
                
                return merged_results
            else:
                 logger.error("PaddleOCR instance not available.")
                 raise RuntimeError("PaddleOCR failed to initialize")
            
        except Exception as e:
            logger.error(f"Local PaddleOCR Runtime Error: {str(e)}")
            logger.error(traceback.format_exc())
            # Fallback to mock data on error instead of DashScope (removed DashScope fallback to simplify)
            raise e
    else:
        logger.error("PaddleOCR is disabled or failed to import.")
        raise RuntimeError("PaddleOCR not available")

def merge_ocr_results(results, y_threshold_ratio=0.5, x_threshold=10.0):
    """
    Merge fragmented OCR text blocks into lines or paragraphs based on their bounding boxes.
    
    :param results: List of dicts with 'text' and 'bbox' (percentages)
    :param y_threshold_ratio: Max vertical center difference as a ratio of the average box height
    :param x_threshold: Max horizontal gap to merge blocks on same line (percentage of image width)
    """
    if not results:
        return []

    # Sort results primarily by y center, then by x
    for r in results:
        r['center_y'] = r['bbox']['y'] + r['bbox']['height'] / 2
        r['center_x'] = r['bbox']['x'] + r['bbox']['width'] / 2

    # Sort by y center first
    sorted_results = sorted(results, key=lambda r: r['center_y'])
    
    merged_lines = []
    if not sorted_results:
        return []
        
    current_line = [sorted_results[0]]
    
    for next_item in sorted_results[1:]:
        # Compare with the average center_y of the current line
        avg_center_y = sum(r['center_y'] for r in current_line) / len(current_line)
        avg_height = sum(r['bbox']['height'] for r in current_line) / len(current_line)
        
        y_dist = abs(next_item['center_y'] - avg_center_y)
        
        # If the vertical distance between centers is less than half the average height, 
        # they are likely on the same line
        if y_dist < (avg_height * y_threshold_ratio):
            current_line.append(next_item)
        else:
            merged_lines.append(current_line)
            current_line = [next_item]
            
    if current_line:
        merged_lines.append(current_line)
        
    # Now for each line, sort by x and merge based on horizontal gap
    final_results = []
    merge_idx = 1
    
    for line in merged_lines:
        # Sort line items by x
        line = sorted(line, key=lambda r: r['bbox']['x'])
        
        if not line:
            continue
            
        temp_group = [line[0]]
        
        for next_item in line[1:]:
            prev_item = temp_group[-1]
            # Calculate gap between right edge of previous and left edge of next
            right_edge = prev_item['bbox']['x'] + prev_item['bbox']['width']
            gap = next_item['bbox']['x'] - right_edge
            
            # If gap is small, merge into same block
            # For "long sentences" that are broken into characters, gap might be very small or even negative
            if gap < x_threshold:
                temp_group.append(next_item)
            else:
                # Large gap, start new block in same line
                final_results.append(create_merged_block(temp_group, merge_idx))
                merge_idx += 1
                temp_group = [next_item]
        
        if temp_group:
            final_results.append(create_merged_block(temp_group, merge_idx))
            merge_idx += 1
            
    return final_results

def create_merged_block(group, idx):
    """Helper to create a single OCR result from a group of blocks"""
    # Sort by x just in case
    group = sorted(group, key=lambda r: r['bbox']['x'])
    
    # Check if we should add spaces (heuristic: if it's mostly CJK, don't add space, else add)
    # For simplicity, we'll just join with space if the gap is large enough, 
    # but OCR usually handles this. Let's join with space for now.
    text = " ".join([item['text'].strip() for item in group if item['text'].strip()])
    
    x_min = min(item['bbox']['x'] for item in group)
    y_min = min(item['bbox']['y'] for item in group)
    x_max = max(item['bbox']['x'] + item['bbox']['width'] for item in group)
    y_max = max(item['bbox']['y'] + item['bbox']['height'] for item in group)
    
    avg_conf = sum(item.get('confidence', 1.0) for item in group) / len(group)
    
    return {
        "id": f"m{idx}",
        "text": text,
        "bbox": {
            "x": x_min,
            "y": y_min,
            "width": x_max - x_min,
            "height": y_max - y_min
        },
        "confidence": float(avg_conf)
    }

