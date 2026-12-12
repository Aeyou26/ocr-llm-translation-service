import os
import logging
import pandas as pd
import pdfplumber
from docx import Document
from llm_service import translate_batch

logger = logging.getLogger(__name__)

def process_document(file_path: str):
    """
    Process a document (PDF, DOCX, XLSX) and return original and translated content.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.docx' or ext == '.doc':
        return _process_docx(file_path)
    elif ext == '.pdf':
        return _process_pdf(file_path)
    elif ext == '.xlsx' or ext == '.xls':
        return _process_excel(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

def _process_docx(file_path):
    logger.info(f"Processing Word document: {file_path}")
    doc = Document(file_path)
    
    paragraphs = []
    valid_indices = []
    
    # Extract non-empty paragraphs
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if text:
            paragraphs.append(text)
            valid_indices.append(i)
            
    if not paragraphs:
        return {"type": "docx", "content": []}
        
    # Batch translate
    logger.info(f"Translating {len(paragraphs)} paragraphs...")
    translations = translate_batch(paragraphs)
    
    results = []
    trans_idx = 0
    
    # Reconstruct with original structure (including empty ones if needed, but for side-by-side we usually just show content)
    # For side-by-side view, we want a list of pairs.
    for text, trans in zip(paragraphs, translations):
        results.append({
            "original": text,
            "translation": trans
        })
        
    return {"type": "docx", "content": results}

def _process_pdf(file_path):
    logger.info(f"Processing PDF document: {file_path}")
    results = []
    
    with pdfplumber.open(file_path) as pdf:
        all_text_blocks = []
        
        # Strategy: Extract text page by page. 
        # For finer granularity, we could extract text lines, but paragraph detection in PDF is hard.
        # Let's try to extract "blocks" if possible, or just pages.
        # pdfplumber sends pages.
        
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                # Split by double newlines to approximate paragraphs
                blocks = [b.strip() for b in text.split('\n\n') if b.strip()]
                if not blocks:
                    blocks = [text.strip()]
                
                for block in blocks:
                    all_text_blocks.append({
                        "page": page_num + 1,
                        "text": block
                    })
        
        if not all_text_blocks:
             return {"type": "pdf", "content": []}
             
        # Batch translate
        texts_to_translate = [item["text"] for item in all_text_blocks]
        logger.info(f"Translating {len(texts_to_translate)} PDF blocks...")
        translations = translate_batch(texts_to_translate)
        
        for i, item in enumerate(all_text_blocks):
            results.append({
                "page": item["page"],
                "original": item["text"],
                "translation": translations[i]
            })
            
    return {"type": "pdf", "content": results}

def _process_excel(file_path):
    logger.info(f"Processing Excel document: {file_path}")
    
    # Read all sheets
    xls = pd.read_excel(file_path, sheet_name=None, header=None) # header=None to treat everything as data
    
    processed_sheets = []
    
    for sheet_name, df in xls.items():
        logger.info(f"Processing sheet: {sheet_name}")
        
        # Fill NaN with empty string
        df = df.fillna('')
        
        # Flatten data to find strings to translate
        rows = df.values.tolist()
        
        # Identify translatable cells
        cells_to_translate = []
        coords = [] # (row_idx, col_idx)
        
        for r_idx, row in enumerate(rows):
            for c_idx, cell in enumerate(row):
                if isinstance(cell, str) and cell.strip():
                    cells_to_translate.append(cell.strip())
                    coords.append((r_idx, c_idx))
        
        # Batch translate
        if cells_to_translate:
            logger.info(f"Translating {len(cells_to_translate)} cells in sheet '{sheet_name}'...")
            translations = translate_batch(cells_to_translate)
            
            # Map back
            trans_map = {} # (r, c) -> translation
            for (r, c), trans in zip(coords, translations):
                trans_map[(r, c)] = trans
                
            # Construct result rows
            # Each cell will be { "original": val, "translation": val_trans }
            processed_rows = []
            for r_idx, row in enumerate(rows):
                new_row = []
                for c_idx, cell in enumerate(row):
                    trans = trans_map.get((r_idx, c_idx), None)
                    # If no translation (number or empty), use original as translation
                    if trans is None:
                        trans = str(cell) if cell != '' else ''
                        
                    new_row.append({
                        "original": str(cell),
                        "translation": trans
                    })
                processed_rows.append(new_row)
                
            processed_sheets.append({
                "name": sheet_name,
                "rows": processed_rows
            })
        else:
             # No text to translate, just return original
             processed_rows = []
             for row in rows:
                 new_row = [{"original": str(c), "translation": str(c)} for c in row]
                 processed_rows.append(new_row)
                 
             processed_sheets.append({
                "name": sheet_name,
                "rows": processed_rows
            })
            
    return {"type": "xlsx", "sheets": processed_sheets}
