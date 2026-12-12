
from server.llm_service import translate_text
import time

print("Testing LLM Translation...")
start_time = time.time()
try:
    result = translate_text("Hello world")
    end_time = time.time()
    print(f"Translation Result: {result}")
    print(f"Time taken: {end_time - start_time:.2f} seconds")
except Exception as e:
    print(f"LLM Test Failed: {e}")
