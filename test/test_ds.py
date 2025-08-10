#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
DeepSeek create_handler 测试
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()
from runner import create_handler

def test_deepseek_create_handler():
    """测试create_handler创建DeepSeek处理器"""
    try:
        # 测试 deepseek-chat 模型
        handler = create_handler("deepseek-chat", temperature=0.7)
        print(f"✅ 成功创建DeepSeek处理器: {type(handler)}")
        print(f"模型名称: {handler.model_name}")
        print(f"base_url: {handler.base_url}")
        print(f"temperature: {handler.temperature}")
        
        # 测试推理功能（如果有API密钥）
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if api_key:
            test_message = [{"role": "user", "content": "你好，请回复'测试成功'"}]
            response = handler.inference(test_message)
            print(f"推理结果: {response}")
        else:
            print("未设置DEEPSEEK_API_KEY，跳过推理测试")
            
    except Exception as e:
        print(f"❌ 创建DeepSeek处理器失败: {e}")

if __name__ == "__main__":
    test_deepseek_create_handler()
