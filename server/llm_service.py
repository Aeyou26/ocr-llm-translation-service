import os
import dashscope
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure API Key
dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"
dashscope.api_key = os.getenv('DASHSCOPE_API_KEY')

def translate_text(text: str, target_lang: str = "zh") -> str:
    """
    Translates the given text to the target language using Qwen LLM via DashScope.
    """
    try:
        messages = [
            {
                "role": "system",
                "content": "You are a professional translator. Translate the following text into Simplified Chinese (简体中文). Use ONLY Simplified Chinese. Traditional Chinese is strictly PROHIBITED. Only provide the translation, no explanations."
            },
            {
                "role": "user",
                "content": text
            }
        ]
        
        response = dashscope.Generation.call(
            model='qwen-turbo', # Using a faster/cheaper model for pure text translation
            messages=messages,
            result_format='message'  # Ensure correct response format
        )
        
        if response.status_code == 200:
            return response.output.choices[0].message.content
        else:
            print(f"Translation Error: {response.code} - {response.message}")
            return text  # Return original text on error
            
    except Exception as e:
        print(f"LLM Error: {str(e)}")
        return text

def translate_batch(texts: list[str], target_lang: str = "zh", batch_size: int = 20) -> list[str]:
    """
    Translates a list of texts in batches to avoid context window limits.
    Returns a list of translated strings corresponding to the input list.
    """
    if not texts:
        return []
        
    # Filter out empty strings to save tokens, but keep track of indices
    non_empty_indices = [i for i, t in enumerate(texts) if t.strip()]
    if not non_empty_indices:
        return list(texts) # All empty, return copy
        
    input_list = [texts[i] for i in non_empty_indices]
    translated_results = []
    
    import json
    
    # Process in chunks
    # Dynamically adjust batch size if needed
    current_idx = 0
    while current_idx < len(input_list):
        # Determine chunk size (default or reduced on retry)
        chunk_size = batch_size
        
        chunk = input_list[current_idx : current_idx + chunk_size]
        
        # Retry logic
        retry_count = 0
        max_retries = 2
        chunk_translation = None
        
        while retry_count <= max_retries:
            try:
                # Prompt Engineering: Explicitly ask for JSON Array
                prompt_content = json.dumps(chunk, ensure_ascii=False)
                
                messages = [
                    {
                        "role": "system",
                        "content": f"""You are a professional translator specializing in financial and business documents. 
Your task is to translate a JSON array of {len(chunk)} strings into Simplified Chinese (简体中文).

STRICT RULES:
1. Output format MUST be a valid JSON array containing exactly {len(chunk)} strings.
2. Translate ALL English content to Simplified Chinese (简体中文). Traditional Chinese (繁体中文) is strictly PROHIBITED.
3. Keep numbers, dates, and codes in their original format unless they need localization.
4. If a string is already in Chinese, convert it to Simplified Chinese if needed, and refine it for professional financial context.
5. Do NOT output any markdown code blocks (like ```json), explanations, or notes. Just the raw JSON array.
6. Maintain the exact order of the input array.
7. Ensure technical terms (e.g., "Invoice", "Tax", "Total") are translated accurately using Mainland China terminology.

Examples:
Input: ["Invoice No.", "Date", "Total Amount"]
Output: ["发票号码", "日期", "总金额"]

Input: ["A copy of these Trading Conditions is available at our office."]
Output: ["本交易条款的副本可在我司办公室查阅。"]"""
                    },
                    {
                        "role": "user",
                        "content": prompt_content
                    }
                ]
                
                response = dashscope.Generation.call(
                    model='qwen-turbo', 
                    messages=messages,
                    result_format='message'
                )
                
                if response.status_code == 200:
                    content = response.output.choices[0].message.content.strip()
                    # Clean up markdown
                    if content.startswith("```json"):
                        content = content[7:]
                    elif content.startswith("```"):
                        content = content[3:]
                    if content.endswith("```"):
                        content = content[:-3]
                    content = content.strip()
                    
                    try:
                        parsed = json.loads(content)
                        if isinstance(parsed, list) and len(parsed) == len(chunk):
                            chunk_translation = parsed
                            break
                        else:
                            print(f"Warning: Batch chunk mismatch. Expected {len(chunk)}, got {len(parsed) if isinstance(parsed, list) else 'invalid'}. Retrying...")
                    except json.JSONDecodeError:
                        print(f"Error: Failed to parse batch chunk as JSON. Retrying...")
                else:
                    print(f"Batch Translation Error: {response.code} - {response.message}")
            except Exception as e:
                print(f"LLM Batch Chunk Error: {str(e)}")
            
            retry_count += 1
            
        # If failed after retries, fallback to original (or empty strings to denote failure)
        if chunk_translation is None:
            print(f"Failed to translate chunk starting at {current_idx}. Using original text.")
            chunk_translation = chunk
            
        translated_results.extend(chunk_translation)
        current_idx += chunk_size
        
    # Reconstruct the full list
    final_results = list(texts)
    for idx, trans_text in zip(non_empty_indices, translated_results):
        final_results[idx] = trans_text
        
    return final_results

