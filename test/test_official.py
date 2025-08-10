#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
简化的官方模型测试
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()
from constants.model_config import MODEL_CONFIG_MAPPING_OFFICIAL


def test_openai_models():
    """测试OpenAI模型列表并发送请求"""
    print("=== OpenAI官方模型测试 ===")
    
    # OpenAI测试模型列表
    openai_test_models = [
        "gpt-4o",
        "gpt-4o-mini", 
        "gpt-3.5-turbo-1106",
        "gpt-4-turbo",
        "o1-mini"
    ]
    
    # 测试消息
    test_message = [{"role": "user", "content": "Hello, please respond with 'Test OK'"}]
    
    for model_name in openai_test_models:
        print(f"\n测试OpenAI模型: {model_name}")
        
        # 检查模型是否在配置中
        if model_name not in MODEL_CONFIG_MAPPING_OFFICIAL:
            print(f"  ❌ 模型 {model_name} 不在官方配置中")
            continue
            
        config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
        print(f"  ✓ 模型配置存在")
        print(f"  - base_url: {config.base_url}")
        print(f"  - handler: {config.model_handler.__name__}")
        
        # 尝试发送请求（需要API密钥）
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print(f"  ⚠️  未设置 OPENAI_API_KEY，跳过请求测试")
            continue
            
        try:
            # 创建处理器实例
            handler = config.model_handler(
                model_name=config.model_name,
                base_url=config.base_url,
                api_key=api_key
            )
            
            # 使用 inference 方法
            print(f"  - 尝试方法: inference")
            response = handler.inference(test_message)
            print(f"  ✅ 请求成功: {str(response)[:100]}...")
                
        except Exception as e:
            print(f"  ❌ 请求失败: {e}")
            # 打印更详细的错误信息
            import traceback
            print(f"  详细错误: {traceback.format_exc()}")


def test_qwen_models():
    """测试Qwen系列模型"""
    print("\n=== Qwen官方模型测试 ===")
    
    # Qwen测试模型列表
    qwen_test_models = [
        "qwen-plus",
        "qwen-max",
        "qwen2.5-72b-instruct",
        "qwen3-32b"
    ]
    
    # 测试消息
    test_message = [{"role": "user", "content": "你好，请回复'测试成功'"}]
    
    for model_name in qwen_test_models:
        print(f"\n测试Qwen模型: {model_name}")
        
        # 检查模型是否在配置中
        if model_name not in MODEL_CONFIG_MAPPING_OFFICIAL:
            print(f"  ❌ 模型 {model_name} 不在官方配置中")
            continue
            
        config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
        print(f"  ✓ 模型配置存在")
        print(f"  - base_url: {config.base_url}")
        print(f"  - handler: {config.model_handler.__name__}")
        
        # 尝试发送请求（需要API密钥）
        api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("QWEN_API_KEY")
        if not api_key:
            print(f"  ⚠️  未设置 DASHSCOPE_API_KEY 或 QWEN_API_KEY，跳过请求测试")
            continue
            
        try:
            # 创建处理器实例
            handler = config.model_handler(
                model_name=config.model_name,
                base_url=config.base_url,
                api_key=api_key
            )
            
            # 使用 inference 方法
            print(f"  - 尝试方法: inference")
            response = handler.inference(test_message)
            print(f"  ✅ 请求成功: {str(response)[:100]}...")
                
        except Exception as e:
            print(f"  ❌ 请求失败: {e}")
            # 打印更详细的错误信息
            import traceback
            print(f"  详细错误: {traceback.format_exc()}")


# def test_direct_openai():
#     """直接使用 OpenAI 客户端测试"""
#     print("\n=== 直接 OpenAI 测试 ===")
    
#     api_key = os.getenv("OPENAI_API_KEY")
#     if not api_key:
#         print("⚠️  未设置 OPENAI_API_KEY，跳过直接测试")
#         return
    
#     try:
#         from openai import OpenAI
        
#         client = OpenAI(
#             api_key=api_key,
#             base_url="https://api.openai.com/v1"
#         )
        
#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[{"role": "user", "content": "Hello, please respond with 'Test OK'"}],
#             max_tokens=50
#         )
        
#         print(f"✅ 直接 OpenAI 调用成功: {response.choices[0].message.content}")
        
#     except Exception as e:
#         print(f"❌ 直接 OpenAI 调用失败: {e}")


def test_direct_qwen():
    """直接使用 Qwen 客户端测试"""
    print("\n=== 直接 Qwen 测试 ===")
    
    api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("QWEN_API_KEY")
    if not api_key:
        print("⚠️  未设置 DASHSCOPE_API_KEY 或 QWEN_API_KEY，跳过直接测试")
        return
    
    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
        
        response = client.chat.completions.create(
            model="qwen-plus",
            messages=[{"role": "user", "content": "你好，请回复'测试成功'"}],
            max_tokens=50
        )
        
        print(f"✅ 直接 Qwen 调用成功: {response.choices[0].message.content}")
        
    except Exception as e:
        print(f"❌ 直接 Qwen 调用失败: {e}")


def test_kimi_models():
    """测试Kimi系列模型"""
    print("\n=== Kimi官方模型测试 ===")
    
    # Kimi测试模型列表
    kimi_test_models = [
        "moonshot-v1-8k",
        "moonshot-v1-32k",
        "moonshot-v1-128k",
        "kimi-k2-0711-preview"
    ]
    
    # 测试消息
    test_message = [
        {"role": "system", "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。"},
        {"role": "user", "content": "你好，请回复'测试成功'"}
    ]
    
    for model_name in kimi_test_models:
        print(f"\n测试Kimi模型: {model_name}")
        
        # 检查模型是否在配置中
        if model_name not in MODEL_CONFIG_MAPPING_OFFICIAL:
            print(f"  ❌ 模型 {model_name} 不在官方配置中")
            continue
            
        config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
        print(f"  ✓ 模型配置存在")
        print(f"  - base_url: {config.base_url}")
        print(f"  - handler: {config.model_handler.__name__}")
        
        # 尝试发送请求（需要API密钥）
        api_key = os.getenv("MOONSHOT_API_KEY")
        if not api_key:
            print(f"  ⚠️  未设置 MOONSHOT_API_KEY，跳过请求测试")
            continue
            
        try:
            # 创建处理器实例
            handler = config.model_handler(
                model_name=config.model_name,
                base_url=config.base_url,
                api_key=api_key
            )
            
            # 使用 inference 方法
            print(f"  - 尝试方法: inference")
            response = handler.inference(test_message)
            print(f"  ✅ 请求成功: {str(response)[:100]}...")
                
        except Exception as e:
            print(f"  ❌ 请求失败: {e}")
            # 打印更详细的错误信息
            import traceback
            print(f"  详细错误: {traceback.format_exc()}")


def test_direct_kimi():
    """直接使用 Kimi 客户端测试"""
    print("\n=== 直接 Kimi 测试 ===")
    
    api_key = os.getenv("MOONSHOT_API_KEY")
    if not api_key:
        print("⚠️  未设置 MOONSHOT_API_KEY，跳过直接测试")
        return
    
    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.moonshot.cn/v1"
        )
        
        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system", "content": "你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。"},
                {"role": "user", "content": "你好，我叫李雷，1+1等于多少？"}
            ],
            temperature=0.3
        )
        
        print(f"✅ 直接 Kimi 调用成功: {response.choices[0].message.content}")
        
    except Exception as e:
        print(f"❌ 直接 Kimi 调用失败: {e}")


def test_gemini_models():
    """测试Gemini系列模型"""
    print("\n=== Gemini官方模型测试 ===")
    
    # Gemini测试模型列表
    gemini_test_models = [
        "gemini-2.5-flash",
        # "gemini-1.5-pro", 
        # "gemini-1.5-flash",
        "gemini-2.5-pro",
        "gemini-2.0-flash"
    ]
    
    # 测试消息
    test_message = [{"role": "user", "content": "Hello, please respond with 'Test OK'"}]
    
    for model_name in gemini_test_models:
        print(f"\n测试Gemini模型: {model_name}")
        
        # 检查模型是否在配置中
        if model_name not in MODEL_CONFIG_MAPPING_OFFICIAL:
            print(f"  ❌ 模型 {model_name} 不在官方配置中")
            continue
            
        config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
        print(f"  ✓ 模型配置存在")
        print(f"  - base_url: {config.base_url}")
        print(f"  - handler: {config.model_handler.__name__}")
        
        # 尝试发送请求（需要API密钥）
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print(f"  ⚠️  未设置 GEMINI_API_KEY，跳过请求测试")
            continue
            
        try:
            # 创建处理器实例
            handler = config.model_handler(
                model_name=config.model_name,
                base_url=config.base_url,
                api_key=api_key
            )
            
            # 使用 inference 方法
            print(f"  - 尝试方法: inference")
            response = handler.inference(test_message)
            print(f"  ✅ 请求成功: {str(response)[:100]}...")
                
        except Exception as e:
            print(f"  ❌ 请求失败: {e}")
            # 打印更详细的错误信息
            import traceback
            print(f"  详细错误: {traceback.format_exc()}")


def test_direct_gemini():
    """直接使用 Gemini 客户端测试"""
    print("\n=== 直接 Gemini 测试 ===")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⚠️  未设置 GEMINI_API_KEY，跳过直接测试")
        return
    
    try:
        from google import genai
        
        client = genai.Client(api_key=api_key)
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Hello, please respond with 'Test OK'"
        )
        
        print(f"✅ 直接 Gemini 调用成功: {response.text}")
        
    except Exception as e:
        print(f"❌ 直接 Gemini 调用失败: {e}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")


def debug_handler():
    """调试处理器的详细信息"""
    print("\n=== 调试处理器 ===")
    
    # 优先测试 Qwen 模型
    api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("QWEN_API_KEY")
    model_name = "qwen-plus"
    
    if not api_key:
        print("⚠️  未设置 DASHSCOPE_API_KEY，尝试 OpenAI")
        api_key = os.getenv("OPENAI_API_KEY")
        model_name = "gpt-4o-mini"
        
    if not api_key:
        print("⚠️  未设置任何 API KEY，跳过调试")
        return
    
    config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
    
    try:
        handler = config.model_handler(
            model_name=config.model_name,
            base_url=config.base_url,
            api_key=api_key
        )
        
        print(f"处理器类型: {type(handler)}")
        print(f"处理器属性:")
        for attr in dir(handler):
            if not attr.startswith('_'):
                value = getattr(handler, attr)
                print(f"  {attr}: {type(value)} = {value}")
        
        # 检查 inference 方法的签名
        import inspect
        if hasattr(handler, 'inference'):
            sig = inspect.signature(handler.inference)
            print(f"inference 方法签名: {sig}")
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("开始测试官方模型...")
    
    # 测试 OpenAI 模型（注释掉，需要时可取消注释）
    # test_openai_models()
    # test_direct_openai()
    
    # 测试 Qwen 模型
    # test_qwen_models()
    # test_direct_qwen()
    
    # 测试 Kimi 模型
    # test_kimi_models()
    # test_direct_kimi()
    
    # 测试 Gemini 模型
    test_gemini_models()
    test_direct_gemini()
    
    debug_handler()
    print("\n测试完成！")
