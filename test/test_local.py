import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constants.model_config import LOCAL_MODEL_CONFIG_MAPPING

def create_handler(model_name, temperature=0.7):
    """
    创建模型处理器实例 - 与runner.py中相同的函数
    
    Args:
        model_name (str): 模型名称
        temperature (float): 温度参数，默认0.7
    
    Returns:
        handler: 模型处理器实例
    """
    if model_name in LOCAL_MODEL_CONFIG_MAPPING:
        model_config = LOCAL_MODEL_CONFIG_MAPPING[model_name]
    else:
        raise ValueError(f"不支持的本地模型: {model_name}。请检查模型名称是否在 LOCAL_MODEL_CONFIG_MAPPING 中")
    
    # 创建处理器实例
    handler = model_config.model_handler(
        model_name=model_config.model_name,
        temperature=temperature,
        base_url=model_config.base_url,
        api_key=model_config.api_key
    )
    
    return handler

def test_local_model():
    """
    测试本地模型调用
    """
    print("开始测试本地模型...")
    
    # 测试的模型名称
    model_name = "LLM-Research/Meta-Llama-3.1-8B"
    
    try:
        # 创建模型处理器 - 使用与runner相同的方式
        print(f"创建模型处理器: {model_name}")
        modelHandler = create_handler(model_name)
        
        # 准备测试数据 - 模拟runner中的inference_data格式
        test_messages = [
            {
                "role": "system",
                "content": "你是一个有用的助手。"
            },
            {
                "role": "user", 
                "content": "你好，请介绍一下你自己。"
            }
        ]
        
        print("发送测试请求...")
        print(f"测试消息: {json.dumps(test_messages, ensure_ascii=False, indent=2)}")
        
        # 调用模型推理 - 使用与runner相同的方式
        result = modelHandler.inference(test_messages)
        
        # 提取结果 - 与runner中相同的处理方式
        model_response = result['response']
        input_token = result['input_tokens']
        output_token = result['output_tokens']
        query_latency = result['latency']
        
        # 输出测试结果
        print("\n=== 测试结果 ===")
        print(f"模型响应: {model_response}")
        print(f"输入token数: {input_token}")
        print(f"输出token数: {output_token}")
        print(f"延迟时间: {query_latency}ms")
        
        print("\n本地模型测试成功！")
        return True
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_local_model_with_functions():
    """
    测试本地模型的函数调用能力
    """
    print("\n开始测试本地模型函数调用...")
    
    model_name = "LLM-Research/Meta-Llama-3.1-8B"
    
    try:
        # 创建模型处理器
        print(f"创建模型处理器: {model_name}")
        modelHandler = create_handler(model_name)
        
        # 准备包含函数的系统提示
        functions_text = """
Here is a list of functions in JSON format that you can invoke.
[
  {
    "type": "function",
    "function": {
      "name": "get_weather",
      "description": "获取指定城市的天气信息",
      "parameters": {
        "type": "object",
        "properties": {
          "city": {
            "type": "string",
            "description": "城市名称"
          }
        },
        "required": ["city"]
      }
    }
  }
]
"""
        
        system_prompt = "你是一个有用的助手，可以调用提供的函数来帮助用户。" + functions_text
        
        test_messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": "请帮我查询北京的天气情况。"
            }
        ]
        
        print("发送函数调用测试请求...")
        
        # 调用模型推理
        result = modelHandler.inference(test_messages)
        
        # 提取结果
        model_response = result['response']
        input_token = result['input_tokens']
        output_token = result['output_tokens']
        query_latency = result['latency']
        
        # 输出测试结果
        print("\n=== 函数调用测试结果 ===")
        print(f"模型响应: {model_response}")
        print(f"输入token数: {input_token}")
        print(f"输出token数: {output_token}")
        print(f"延迟时间: {query_latency}ms")
        
        print("\n本地模型函数调用测试完成！")
        return True
        
    except Exception as e:
        print(f"函数调用测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """
    主测试函数
    """
    print("=== 本地模型测试开始 ===")
    
    # 检查可用的本地模型
    print("可用的本地模型:")
    for model_name in LOCAL_MODEL_CONFIG_MAPPING.keys():
        print(f"  - {model_name}")
    
    # 测试基本对话
    success1 = test_local_model()
    
    # 测试函数调用
    success2 = test_local_model_with_functions()
    
    print("\n=== 测试总结 ===")
    print(f"基本对话测试: {'成功' if success1 else '失败'}")
    print(f"函数调用测试: {'成功' if success2 else '失败'}")
    
    if success1 and success2:
        print("所有测试通过！")
    else:
        print("部分测试失败，请检查本地模型服务是否正常运行。")

if __name__ == "__main__":
    main()

