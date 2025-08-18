import os
from dataclasses import dataclass
from handler.api.openai import OpenAIHandler
from handler.api.qwen import QwenHandler
from handler.api.kimi import KimiHandler
from handler.api.gemini import GeminiHandler
from handler.api.openrouter import OpenRouterHandler
from handler.api.ds import DeepSeekHandler
from handler.local.qwen import QwenLocalHandler
from handler.local.llama_3_1 import LlamaHandler_3_1
from handler.local.glm import GLMHandler
from dotenv import load_dotenv

load_dotenv()

@dataclass
class ModelConfig:
    """
    简化的模型配置类
    """
    model_name: str
    model_handler: type
    base_url: str = "http://rerverseapi.workergpt.cn/v1"  # 默认OpenAI API地址
    api_key: str = None  # API密钥
# TODO: 给一个官网的配置，免费模型不能使用时，使用官网配置
MODEL_CONFIG_MAPPING_OFFICIAL = {
    # OpenAI 官方配置
    "gpt-4.1-2025-04-14":ModelConfig(
        model_name="gpt-4.1-2025-04-14",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    "gpt-4o": ModelConfig(
        model_name="gpt-4o",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=os.getenv("OPENAI_API_KEY")
    ),
    "gpt-4o-2024-11-20": ModelConfig(
        model_name="gpt-4o-2024-11-20",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=None
    ),
    "gpt-4o-mini": ModelConfig(
        model_name="gpt-4o-mini",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=None
    ),
    "gpt-4o-mini-2024-07-18": ModelConfig(
        model_name="gpt-4o-mini-2024-07-18",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=None
    ),
    "gpt-4-turbo": ModelConfig(
        model_name="gpt-4-turbo",
        model_handler=OpenAIHandler,
        base_url="https://api.openai.com/v1",
        api_key=None
    ),


    # Qwen 系列
    "qwen-plus-2025-07-14": ModelConfig(
        model_name="qwen-plus-2025-07-14",
        model_handler=QwenHandler,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.getenv("DASHSCOPE_API_KEY") or os.getenv("QWEN_API_KEY")
    ),
    "qwen-plus": ModelConfig(
        model_name="qwen-plus",
        model_handler=QwenHandler,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=None
    ),
    "qwen-max": ModelConfig(
        model_name="qwen-max",
        model_handler=QwenHandler,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=None
    ),
    "qvq-max": ModelConfig( 
        model_name="qvq-max",
        model_handler=QwenHandler,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=None
    ),
    
    # Kimi 系列
    "kimi-k2-0711-preview": ModelConfig(
        model_name="kimi-k2-0711-preview",
        model_handler=KimiHandler,
        base_url="https://api.moonshot.cn/v1",
        api_key=None
    ),
    
    # Gemini 系列
    "gemini-2.5-flash": ModelConfig(
        model_name="gemini-2.5-flash",
        model_handler=GeminiHandler,
        base_url=None,  # Gemini不需要base_url
        api_key=os.getenv("GEMINI_API_KEY")
    ),
    "gemini-2.5-pro": ModelConfig(
        model_name="gemini-2.5-pro",
        model_handler=GeminiHandler,
        base_url=None,
        api_key=None
    ),

    # DeepSeek 系列
    "deepseek-chat": ModelConfig(
        model_name="deepseek-chat",
        model_handler=DeepSeekHandler,
        base_url="https://api.deepseek.com",
        api_key=os.getenv("DEEPSEEK_API_KEY")
    ),

    
}
# 只包含语言模型配置
OPENROUTER_MODEL_CONFIG_MAPPING = {
    # OpenRouter 模型
    "deepseek/deepseek-chat-v3-0324:free": ModelConfig(
        model_name="deepseek/deepseek-chat-v3-0324:free",
        model_handler=OpenRouterHandler,
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    ),
    "deepseek/deepseek-r1-0528:free": ModelConfig(
        model_name="deepseek/deepseek-r1-0528:free",
        model_handler=OpenRouterHandler,
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    ),
    "qwen/qwen-2.5-72b-instruct:free": ModelConfig(
        model_name="qwen/qwen-2.5-72b-instruct:free",
        model_handler=OpenRouterHandler,
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    ),
}

LOCAL_MODEL_CONFIG_MAPPING = {
    "Qwen/Qwen2.5-7B": ModelConfig(
        model_name="Qwen/Qwen2.5-7B-Instruct",
        model_handler=QwenLocalHandler, 
        base_url="http://localhost:8000/v1",  # vllm默认地址
        api_key="EMPTY"
    ),
    "Qwen/Qwen2.5-14B": ModelConfig(
        model_name="Qwen/Qwen2.5-14B-Instruct",
        model_handler=QwenLocalHandler,
        base_url="http://localhost:8000/v1",
        api_key="EMPTY"
    ),
    "Qwen/Qwen2.5-72B": ModelConfig(
        model_name="Qwen/Qwen2.5-72B-Instruct",
        model_handler=QwenLocalHandler,
        base_url="http://localhost:8000/v1",
        api_key="EMPTY"
    ),
    "LLM-Research/Meta-Llama-3.1-8B": ModelConfig(
        model_name="LLM-Research/Meta-Llama-3.1-8B",
        model_handler=LlamaHandler_3_1,
        base_url="http://localhost:8000/v1",
        api_key="EMPTY"
    ),
    "ZhipuAI/glm-4-9b-chat": ModelConfig(
        model_name="ZhipuAI/glm-4-9b-chat",
        model_handler=GLMHandler,
        base_url="http://localhost:8000/v1",
        api_key="EMPTY"
    )
}