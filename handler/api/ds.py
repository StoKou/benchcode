import os
import time
import json
import ast
from openai import OpenAI, RateLimitError
from handler.base_handler import BaseHandler

def retry_with_backoff(error_type, max_retries=3, base_delay=1):
    """简单的重试装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except error_type as e:
                    if attempt == max_retries - 1:
                        raise e
                    time.sleep(base_delay * (2 ** attempt))
            return func(*args, **kwargs)
        return wrapper
    return decorator

class DeepSeekHandler(BaseHandler):
    def __init__(self, model_name, temperature=0.7, base_url="https://api.deepseek.com", api_key=None) -> None:
        super().__init__(model_name, temperature, base_url, api_key)
        # 优先使用传入的api_key，其次使用环境变量
        api_key_to_use = self.api_key or os.getenv("DEEPSEEK_API_KEY")
        self.client = OpenAI(
            api_key=api_key_to_use,
            base_url=self.base_url
        )

    @retry_with_backoff(error_type=RateLimitError)
    def _query(self, messages: list[dict]):
        """调用DeepSeek API"""
        start_time = time.time()
        
        api_response = self.client.chat.completions.create(
            messages=messages,
            model=self.model_name,
            temperature=self.temperature,
        )
        
        end_time = time.time()
        return api_response, end_time - start_time

    def _parse_query_response(self, api_response) -> dict:
        """解析DeepSeek API响应"""
        raw_data = api_response.choices[0].message.content
        if type(raw_data) != str:
            # the data has been evaluated
            return raw_data
        if "```json" in raw_data:
            raw_data = raw_data[raw_data.find("```json") + len("```json"):]
            raw_data = raw_data.strip("`")
        successful_parse = False
        try:
            data = ast.literal_eval(raw_data)
            successful_parse = True
        except Exception as e:
            pass
        try:
            if not successful_parse:
                data = json.loads(raw_data)
            successful_parse = True
        except Exception as e:
            pass
        try:
            if not successful_parse:
                data = json.loads(raw_data.replace("\'", "\""))
            successful_parse = True
        except Exception as e:
            pass
        if not successful_parse:
            raise Exception("Cannot parse raw data")
        return {
            "model_responses": data,
            "input_token": api_response.usage.prompt_tokens,
            "output_token": api_response.usage.completion_tokens,
        }
