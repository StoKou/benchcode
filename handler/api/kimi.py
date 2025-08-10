import os
import time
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

class KimiHandler(BaseHandler):
    def __init__(self, model_name, temperature=0.7, base_url="https://api.moonshot.cn/v1", api_key=None) -> None:
        super().__init__(model_name, temperature, base_url, api_key)
        # 优先使用传入的api_key，其次使用环境变量
        api_key_to_use = self.api_key or os.getenv("MOONSHOT_API_KEY")
        self.client = OpenAI(
            api_key=api_key_to_use,
            base_url=self.base_url
        )

    @retry_with_backoff(error_type=RateLimitError)
    def _query(self, messages: list[dict]):
        """调用Kimi API"""
        start_time = time.time()
        
        api_response = self.client.chat.completions.create(
            messages=messages,
            model=self.model_name,
            temperature=self.temperature,
        )
        
        end_time = time.time()
        return api_response, end_time - start_time

    def _parse_query_response(self, api_response) -> dict:
        '''
        ChatCompletion(id='chatcmpl-687b5bcdc1a06185036c5ea4', choices=[Choice(finish_reason='stop', index=0, logprobs=None, message=ChatCompletionMessage(content="<start_of_task>async_0<interval>wc(file_name='report.txt', mode='w')<end_of_task>\n<start_of_task>async_1<interval>mkdir(dir_name='Archive')<end_of_task>", refusal=None, role='assistant', annotations=None, audio=None, function_call=None, tool_calls=None))], created=1752914894, model='kimi-k2-0711-preview', object='chat.completion', service_tier=None, system_fingerprint=None, usage=CompletionUsage(completion_tokens=50, prompt_tokens=3509, total_tokens=3559, completion_tokens_details=None, prompt_tokens_details=None, cached_tokens=3509))
        '''
        
        """解析Kimi API响应"""
        return {
            "model_responses": api_response.choices[0].message.content,
            "input_token": api_response.usage.prompt_tokens,
            "output_token": api_response.usage.completion_tokens,
        }