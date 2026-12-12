from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os
import uuid
from typing import List
from pydantic import BaseModel
import uvicorn
import pypdfium2 as pdfium
from PIL import Image

# Import services
from ocr_service import extract_text
from llm_service import translate_text, translate_batch
from document_service import process_document

import logging
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Smart Invoice OCR Backend")


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount static files for serving images
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

class BBox(BaseModel):
    x: float
    y: float
    width: float
    height: float

class OCRResultItem(BaseModel):
    id: str
    text: str
    translation: str
    bbox: BBox

class OCRResponse(BaseModel):
    id: str
    name: str
    language: str
    imageUrl: str
    results: List[OCRResultItem]

@app.post("/api/document")
async def process_document_endpoint(file: UploadFile = File(...)):
    logger.info(f"Received document processing request for file: {file.filename}")
    try:
        # 1. Save uploaded file
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        logger.info(f"Saving file to {file_path}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Process Document
        result = process_document(file_path)
        
        # 3. Construct response
        response = {
            "id": unique_filename,
            "name": file.filename,
            "type": result.get("type"),
            "content": result.get("content"),
            "sheets": result.get("sheets") # For Excel
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.post("/api/ocr", response_model=OCRResponse)
async def perform_ocr(file: UploadFile = File(...), lang: str = "ch"):
    logger.info(f"Received OCR request for file: {file.filename}, lang: {lang}")
    try:
        # 1. Save uploaded file
        file_extension = os.path.splitext(file.filename)[1].lower()
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        logger.info(f"Saving file to {file_path}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Check for PDF and convert to image
        if file_extension == '.pdf':
            logger.info(f"Detected PDF file: {file.filename}. Converting to image for OCR...")
            try:
                # Load PDF
                pdf = pdfium.PdfDocument(file_path)
                n_pages = len(pdf)
                logger.info(f"PDF has {n_pages} pages. Processing...")
                
                images = []
                total_height = 0
                max_width = 0
                
                for i, page in enumerate(pdf):
                    bitmap = page.render(scale=2)
                    pil_img = bitmap.to_pil()
                    images.append(pil_img)
                    total_height += pil_img.height
                    max_width = max(max_width, pil_img.width)
                
                # Create combined image
                combined_image = Image.new('RGB', (max_width, total_height), (255, 255, 255))
                
                y_offset = 0
                for img in images:
                    combined_image.paste(img, (0, y_offset))
                    y_offset += img.height
                
                # Save as PNG
                image_filename = f"{uuid.uuid4()}.png"
                image_path = os.path.join(UPLOAD_DIR, image_filename)
                combined_image.save(image_path)
                
                logger.info(f"PDF converted to stitched image: {image_path}")
                
                # Update file_path and unique_filename to point to the new image
                # The original PDF is kept on disk but we process the image
                file_path = image_path
                unique_filename = image_filename
                
            except Exception as e:
                logger.error(f"Error converting PDF to image: {e}")
                raise HTTPException(status_code=400, detail=f"Failed to convert PDF to image: {str(e)}")

        # 2. Perform OCR (Text Extraction)
        # Using PaddleOCR with specified language
        logger.info("Starting OCR extraction...")
        import time
        t1 = time.time()
        raw_results = extract_text(file_path, lang=lang)
        t2 = time.time()
        logger.info(f"OCR completed in {t2-t1:.2f}s. Found {len(raw_results)} text blocks.")
        
        # 3. Process results and translate
        processed_results = []
        
        # Prepare batch for translation
        all_texts = [item["text"] for item in raw_results]
        
        # Translate all texts in one go
        # This is much faster than translating line-by-line
        logger.info(f"Batch translating {len(all_texts)} lines...")
        t3 = time.time()
        translated_texts = translate_batch(all_texts, batch_size=5) # Smaller batch size for better accuracy
        t4 = time.time()
        logger.info(f"Translation completed in {t4-t3:.2f}s.")
        
        # If batch translation failed (returned empty or mismatched), fallback to original
        if len(translated_texts) != len(all_texts):
             logger.warning(f"Batch translation mismatch. Input: {len(all_texts)}, Output: {len(translated_texts)}. Falling back to original texts.")
             translated_texts = all_texts

        for i, item in enumerate(raw_results):
            original_text = item["text"]
            translation = translated_texts[i]
            
            processed_results.append({
                "id": item["id"],
                "text": original_text,
                "translation": translation,
                "bbox": item["bbox"]
            })
            
        # 4. Construct response
        # Detect language logic could be improved, for now default to 'Detected'
        response = {
            "id": unique_filename,
            "name": file.filename,
            "language": "Auto-Detected", # Could use langdetect or LLM to refine
            "imageUrl": f"http://localhost:8001/uploads/{unique_filename}",
            "results": processed_results
        }
        
        logger.info("Request processed successfully.")
        return response

    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
