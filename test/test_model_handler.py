import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()
from constants.model_config import MODEL_CONFIG_MAPPING
import traceback

def test_gemini_models():
    """测试多个Gemini模型"""
    # 确保设置了API密钥
    if not os.getenv("GEMINI_API_KEY"):
        print("请设置GEMINI_API_KEY环境变量")
        return
    
    # 测试消息
    test_messages = [
        {"role": "user", "content": "Explain how AI works in a few words"}
    ]
    
    # 测试的Gemini模型列表
    gemini_models = [
        "gemini-2.0-flash",
        "gemini-2.5-pro-preview-03-25", 
        "gemini-2.5-pro"  
    ]
    
    for model_name in gemini_models:
        if model_name in MODEL_CONFIG_MAPPING:
            print(f"\n{'='*60}")
            print(f"测试模型: {model_name}")
            print(f"{'='*60}")
            
            try:
                # 获取模型配置
                config = MODEL_CONFIG_MAPPING[model_name]
                print(f"模型配置:")
                print(f"  - 处理器: {config.model_handler.__name__}")
                print(f"  - 基础URL: {config.base_url}")
                print(f"  - API密钥: {'已设置' if config.api_key else '从环境变量获取'}")
                
                # 创建处理器
                handler = config.model_handler(
                    model_name=config.model_name,
                    temperature=0.7,
                    base_url=config.base_url,
                    api_key=config.api_key
                )
                print(f"✓ 处理器创建成功")
                
                # 调用API
                print(f"正在调用API...")
                response, latency = handler._query(test_messages)
                print(f"✓ API调用成功")
                
                # 解析响应
                parsed_response = handler._parse_query_response(response)
                
                # 输出结果
                print(f"\n结果:")
                print(f"  - 响应时间: {latency:.2f}秒")
                print(f"  - 输入Token: {parsed_response['input_token']}")
                print(f"  - 输出Token: {parsed_response['output_token']}")
                print(f"  - 模型响应: {parsed_response['model_responses']}")
                
            except Exception as e:
                print(f"✗ 测试失败: {str(e)}")
                print(f"错误详情: {traceback.format_exc()}")
        else:
            print(f"\n{'='*60}")
            print(f"模型 {model_name} 未在配置中找到")
            print(f"{'='*60}")

def test_conversation():
    """测试对话功能"""
    if not os.getenv("GEMINI_API_KEY"):
        print("请设置GEMINI_API_KEY环境变量")
        return
    
    # 多轮对话测试
    conversation_messages = [
        {"role": "user", "content": "Hello, what's your name?"},
        {"role": "assistant", "content": "Hello! I'm Claude, an AI assistant created by Anthropic."},
        {"role": "user", "content": "Can you help me with Python programming?"}
    ]
    
    model_name = "gemini-2.0-flash"  # 使用最快的模型测试对话
    
    if model_name in MODEL_CONFIG_MAPPING:
        print(f"\n{'='*60}")
        print(f"测试对话功能: {model_name}")
        print(f"{'='*60}")
        
        try:
            config = MODEL_CONFIG_MAPPING[model_name]
            handler = config.model_handler(
                model_name=config.model_name,
                temperature=0.7,
                base_url=config.base_url,
                api_key=config.api_key
            )
            
            response, latency = handler._query(conversation_messages)
            parsed_response = handler._parse_query_response(response)
            
            print(f"对话响应:")
            print(f"  - 响应时间: {latency:.2f}秒")
            print(f"  - 模型响应: {parsed_response['model_responses']}")
            
        except Exception as e:
            print(f"✗ 对话测试失败: {str(e)}")
            print(f"错误详情: {traceback.format_exc()}")

if __name__ == "__main__":
    print("开始测试Gemini模型...")
    test_gemini_models()
    
    print("\n" + "="*80)
    print("测试对话功能...")
    test_conversation()
