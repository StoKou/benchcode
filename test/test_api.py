import openai
import os
from dotenv import load_dotenv
BASE_URL='https://models.kclab.cloud/v1'
OPEN_API_KEY=''

# 配置API参数
MODEL_NAME = 'qwen2.5-14b-instruct'

# 初始化OpenAI客户端
client = openai.OpenAI(
        base_url=BASE_URL,
        api_key=OPEN_API_KEY,
    )

# 定义对话消息
messages = [
    {"role": "system", "content": "你是一个有帮助的助手。"},  # system prompt
    {"role": "user", "content": "你是什么模型。"}  # user message
]

try:
    # 调用API
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.7,  # 控制生成结果的随机性，0-1之间
        extra_body={"disable_search": True}  # 关闭模型思考
    )

    # 打印模型回复
    print("模型回复:")
    print(response.choices[0].message.content)

except Exception as e:
    print(f"调用API时出错: {e}")