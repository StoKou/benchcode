import os
import sys
from dotenv import load_dotenv

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 加载环境变量
load_dotenv()

from runner import create_handler

def test_openrouter_handler():
    """测试OpenRouter处理器"""
    print("=== OpenRouter Handler 测试开始 ===")
    
    try:
        # 检查API密钥是否设置
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            print("警告：未设置 OPENROUTER_API_KEY 环境变量")
            print("请在 .env 文件中设置：OPENROUTER_API_KEY=your_api_key_here")
            return
        
        # 测试模型名称
        model_name = "qwen/qwen-2.5-72b-instruct:free"
        
        print(f"测试模型: {model_name}")
        print(f"API密钥前缀: {api_key[:10]}...")
        
        # 创建处理器
        print("创建处理器...")
        handler = create_handler(model_name, temperature=0.7)
        print(f"处理器类型: {type(handler).__name__}")
        print(f"模型名称: {handler.model_name}")
        print(f"基础URL: {handler.base_url}")
        print(f"API密钥已设置: {handler.api_key is not None}")
        
        # 准备测试消息
        test_messages = [
            {
                "role": "user", 
                "content": "你好！请用中文简单介绍一下你自己。"
            }
        ]
        
        print("\n发送测试消息...")
        print(f"消息内容: {test_messages[0]['content']}")
        
        # 使用inference方法（与runner.py中的调用方式一致）
        result = handler.inference(test_messages)
        
        print("\n=== 测试结果 ===")
        print(f"响应内容: {result['response']}")
        print(f"输入token数: {result['input_tokens']}")
        print(f"输出token数: {result['output_tokens']}")
        print(f"延迟时间: {result['latency']:.2f}秒")
        
        print("\n=== 测试成功完成 ===")
        
    except Exception as e:
        print(f"\n=== 测试失败 ===")
        print(f"错误信息: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 只运行inference测试
    test_openrouter_handler()
    
    print("\n=== 测试说明 ===")
    print("1. 确保已设置 OPENROUTER_API_KEY 环境变量")
    print("2. 确保网络连接正常，可以访问 https://openrouter.ai")
    print("3. 确保API密钥有足够的额度")
    print("4. 测试使用与runner.py相同的inference方法")
