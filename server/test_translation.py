import time
import os
import sys

# Add server directory to path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from llm_service import translate_batch

def test_translation_speed():
    print("Generating mock OCR text data...")
    # Generate 50 lines of mock text
    mock_texts = [f"This is test sentence number {i} for translation performance check." for i in range(50)]
    
    print(f"Starting batch translation of {len(mock_texts)} lines...")
    t_start = time.time()
    
    results = translate_batch(mock_texts, batch_size=20)
    
    t_end = time.time()
    duration = t_end - t_start
    
    print(f"Translation finished in {duration:.2f}s")
    print(f"Average time per line: {duration / len(mock_texts):.4f}s")
    
    if results and len(results) == len(mock_texts):
        print("Translation success: Count matches.")
        print(f"Sample: {results[0]}")
    else:
        print(f"Translation mismatch: Input {len(mock_texts)}, Output {len(results) if results else 0}")

if __name__ == "__main__":
    test_translation_speed()
