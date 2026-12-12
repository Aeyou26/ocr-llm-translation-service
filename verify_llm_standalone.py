
import os
import dashscope
from dashscope import Generation

# 从环境变量读取 API Key，避免将凭据写入源码
API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

dashscope.api_key = API_KEY
dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"

def test_llm():
    print("Testing DashScope LLM connection...")
    try:
        messages = [
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'user', 'content': 'Say "Hello World" if you can hear me.'}
        ]
        
        response = Generation.call(
            model='qwen-turbo',
            messages=messages,
            result_format='message'
        )
        
        if response.status_code == 200:
            print("Success!")
            print(f"Response: {response.output.choices[0].message.content}")
        else:
            print(f"Failed with status code: {response.status_code}")
            print(f"Message: {response.message}")
            print(f"Code: {response.code}")
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")

if __name__ == "__main__":
    test_llm()
