import os
import time
from google import genai
from google.genai import types
from handler.base_handler import BaseHandler

class GeminiHandler(BaseHandler):
    def __init__(self, model_name, temperature=0.7, base_url=None, api_key=None) -> None:
        # 注意：Gemini不需要base_url，所以我们忽略它
        super().__init__(model_name, temperature, base_url, api_key)
        
        # 优先使用传入的api_key，其次使用环境变量
        self.api_key = self.api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY 环境变量未设置或未提供api_key参数")
        
        # 不在初始化时创建客户端，而是在需要时创建
        self.client = None

    def _get_client(self):
        """获取或创建客户端实例"""
        if self.client is None:
            self.client = genai.Client(api_key=self.api_key)
        return self.client

    def _query(self, messages: list[dict]):
        """调用Gemini API"""
        start_time = time.time()
        
        # 将消息转换为Gemini格式
        contents, system_instruction = self._convert_messages_to_gemini_format(messages)
        
        # 重试机制
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 每次调用时重新获取客户端
                client = self._get_client()
                
                # 构建生成配置
                generate_content_config = types.GenerateContentConfig(
                    response_mime_type="text/plain",
                    temperature=self.temperature,
                )
                
                # 如果有系统指令，添加到配置中
                if system_instruction:
                    generate_content_config.system_instruction = [
                        types.Part.from_text(text=system_instruction)
                    ]
                
                # 使用流式生成获取完整响应
                response_content = ""
                for chunk in client.models.generate_content_stream(
                    model=self.model_name,
                    contents=contents,
                    config=generate_content_config,
                ):
                    if chunk.text:
                        response_content += chunk.text
                
                # 创建类似于原始API响应的对象
                class MockResponse:
                    def __init__(self, text, usage_metadata=None):
                        self.text = text
                        self.usage_metadata = usage_metadata
                
                # 构建模拟的响应对象
                mock_response = MockResponse(response_content)
                
                end_time = time.time()
                return mock_response, end_time - start_time
                
            except Exception as e:
                error_str = str(e)
                print(f"Gemini API调用失败 (尝试 {attempt + 1}/{max_retries}): {error_str}")
                
                # 如果是SSL错误，重新创建客户端
                if "SSL" in error_str or "EOF" in error_str or "protocol" in error_str:
                    print("检测到SSL错误，重新创建客户端...")
                    self.client = None  # 重置客户端
                    if attempt < max_retries - 1:
                        time.sleep(1)  # 等待1秒后重试
                        continue
                
                # 如果是最后一次尝试，抛出异常
                if attempt == max_retries - 1:
                    end_time = time.time()
                    raise Exception(f"Gemini API调用失败 (已重试{max_retries}次): {error_str}")

    def _convert_messages_to_gemini_format(self, messages: list[dict]):
        """将标准消息格式转换为Gemini格式"""
        contents = []
        system_instruction = None
        
        for message in messages:
            role = message["role"]
            content = message["content"]
            
            if role == "system":
                # Gemini的系统指令是单独处理的
                if system_instruction is None:
                    system_instruction = content
                else:
                    system_instruction += "\n" + content
            elif role == "user":
                contents.append(types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=content)]
                ))
            elif role == "assistant":
                contents.append(types.Content(
                    role="model",  # Gemini使用"model"而不是"assistant"
                    parts=[types.Part.from_text(text=content)]
                ))
        
        # 如果没有用户消息，添加一个默认的
        if not any(content.role == "user" for content in contents):
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text="请回答以下问题。")]
            ))
        
        return contents, system_instruction

    def _parse_query_response(self, api_response) -> dict:
        """解析Gemini API响应"""
        try:
            # 获取响应文本
            if hasattr(api_response, 'text') and api_response.text:
                model_responses = api_response.text
            else:
                model_responses = "模型没有返回文本内容。"
                
        except Exception as e:
            model_responses = f"解析响应时出错: {str(e)}"
        
        # Gemini API可能不提供详细的token信息，设置默认值
        input_token = 0
        output_token = 0
        
        # 尝试获取使用信息（如果可用）
        try:
            if hasattr(api_response, 'usage_metadata'):
                usage = api_response.usage_metadata
                input_token = getattr(usage, 'prompt_token_count', 0)
                output_token = getattr(usage, 'candidates_token_count', 0)
        except Exception:
            pass
        
        return {
            "model_responses": model_responses,
            "input_token": input_token,
            "output_token": output_token,
        }