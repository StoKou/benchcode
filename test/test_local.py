import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constants.model_config import LOCAL_MODEL_CONFIG_MAPPING
from handler.local.qwen import QwenLocalHandler


def test_qwen_file_system_tools():
    """测试Qwen模型的文件系统工具调用"""
    
    # 获取模型配置
    model_config = LOCAL_MODEL_CONFIG_MAPPING["Qwen/Qwen2.5-7B-Instruct"]
    
    # 创建处理器
    handler = QwenLocalHandler(
        model_name=model_config.model_name,
        temperature=0.7,
        base_url=model_config.base_url,
        api_key=model_config.api_key
    )
    
    # 测试文件系统工具调用
    print("=== 测试文件系统工具调用 ===")
    messages = [
        {
            "role": "system",
            "content": """
You are an expert in handling tasks by using functions.You are given tasks and functions.Your target is to finish all tasks in the SHORTEST interaction.A tip is that when one function is not finished,you can invoke another function in other task.

YOU MUST ONLY CALL ONE FUNCTION IN ONE TASK IN YOUR RESPONSE.


If you decide to invoke one function in one task, you MUST put it in the JSON format of 
`{
    "id": "id of task",
    "func_name": "func_name",
    "params": {
        "params_name1": "params_value1",
        "params_name2": "params_value2"
    }
}`
where id of task is the id assigned to the task, and func_name is the name of the function you want to invoke.



Here is a list of functions in JSON format that you can invoke.
[{"name": "cat", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: Display the contents of a file of any extension from currrent directory.", "parameters": {"type": "dict", "properties": {"file_name": {"type": "string", "description": "The name of the file from current directory to display. No path is allowed. "}}, "required": ["file_name"]}, "response": {"type": "dict", "properties": {"file_content": {"type": "string", "description": "The content of the file."}}}}, {"name": "cd", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: Change the current working directory to the specified folder.", "parameters": {"type": "dict", "properties": {"folder": {"type": "string", "description": "The folder of the directory to change to. You can only change one folder at a time. "}}, "required": ["folder"]}, "response": {"type": "dict", "properties": {"current_working_directory": {"type": "string", "description": "The new current working directory path."}}}}, {"name": "ls", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: List the contents of the current directory.", "parameters": {"type": "dict", "properties": {"a": {"type": "boolean", "description": "Show hidden files and directories. Defaults to False. ", "default": false}}, "required": []}, "response": {"type": "dict", "properties": {"current_directory_content": {"type": "array", "description": "A list of the contents of the specified directory.", "items": {"type": "string"}}}}}, {"name": "sort", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: Sort the contents of a file line by line.", "parameters": {"type": "dict", "properties": {"file_name": {"type": "string", "description": "The name of the file appeared at current directory to sort. "}}, "required": ["file_name"]}, "response": {"type": "dict", "properties": {"sorted_content": {"type": "string", "description": "The sorted content of the file."}}}}, {"name": "echo", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: Write content to a file at current directory or display it in the terminal.", "parameters": {"type": "dict", "properties": {"content": {"type": "string", "description": "The content to write or display."}, "file_name": {"type": "string", "description": "The name of the file at current directory to write the content to. Defaults to None. ", "default": "None"}}, "required": ["content"]}, "response": {"type": "dict", "properties": {"terminal_output": {"type": "string", "description": "The content if no file name is provided, or None if written to file."}}}}, {"name": "wc", "description": "This tool belongs to the Gorilla file system. It is a simple file system that allows users to perform basic file operations such as navigating directories, creating files and directories, reading and writing to files, etc. Tool description: Count the number of lines, words, and characters in a file of any extension from current directory.", "parameters": {"type": "dict", "properties": {"file_name": {"type": "string", "description": "Name of the file of current directory to perform wc operation on."}, "mode": {"type": "string", "description": "Mode of operation ('l' for lines, 'w' for words, 'c' for characters). ", "default": "l"}}, "required": ["file_name"]}, "response": {"type": "dict", "properties": {"count": {"type": "integer", "description": "The count of the number of lines, words, or characters in the file."}, "type": {"type": "string", "description": "The type of unit we are counting. [Enum]: [\"lines\", \"words\", \"characters\"]"}}}}]
"""
        },
        {
            "role": "user",
            "content": "{\nid：file_0\nquestion：Please navigate to the `scientific_data` directory. Once inside, sort the contents of `experiment_log.txt`, save the sorted output to a new file named `sorted_log.txt`, and then count the number of lines in this new file.\n}"
        }
    ]
    
    try:
        # 测试prompt格式化
        formatted_prompt = handler._format_prompt(messages)
        print("格式化的prompt:")
        print(formatted_prompt)
        print("-" * 50)
        
        # 测试推理
        result = handler.inference(messages)
        print(f"回复: {result['response']}")
        print(f"输入token数: {result['input_tokens']}")
        print(f"输出token数: {result['output_tokens']}")
        print(f"延迟: {result['latency']:.2f}秒")
        if 'reasoning_content' in result and result['reasoning_content']:
            print(f"思考内容: {result['reasoning_content']}")
        
    except Exception as e:
        print(f"文件系统工具测试失败: {e}")
        print("请确保已启动vllm服务器:")
        print(f"vllm serve {model_config.model_name} --port 8000")
        return False
    
    return True


def test_qwen_multi_turn_conversation():
    """测试多轮对话和工具调用"""
    
    # 获取模型配置
    model_config = LOCAL_MODEL_CONFIG_MAPPING["Qwen/Qwen2.5-7B-Instruct"]
    
    # 创建处理器
    handler = QwenLocalHandler(
        model_name=model_config.model_name,
        temperature=0.7,
        base_url=model_config.base_url,
        api_key=model_config.api_key
    )
    
    print("\n=== 测试多轮对话 ===")
    conversation = [
        {
            "role": "system",
            "content": """
You are an expert in handling tasks by using functions.You are given tasks and functions.Your target is to finish all tasks in the SHORTEST interaction.A tip is that when one function is not finished,you can invoke another function in other task.

YOU MUST ONLY CALL ONE FUNCTION IN ONE TASK IN YOUR RESPONSE.

If you decide to invoke one function in one task, you MUST put it in the JSON format of 
`{
    "id": "id of task",
    "func_name": "func_name",
    "params": {
        "params_name1": "params_value1",
        "params_name2": "params_value2"
    }
}`
where id of task is the id assigned to the task, and func_name is the name of the function you want to invoke.

Here is a list of functions in JSON format that you can invoke.
[{"name": "ls", "description": "List the contents of the current directory.", "parameters": {"type": "dict", "properties": {"a": {"type": "boolean", "description": "Show hidden files and directories. Defaults to False. ", "default": false}}, "required": []}, "response": {"type": "dict", "properties": {"current_directory_content": {"type": "array", "description": "A list of the contents of the specified directory.", "items": {"type": "string"}}}}}, {"name": "cd", "description": "Change the current working directory to the specified folder.", "parameters": {"type": "dict", "properties": {"folder": {"type": "string", "description": "The folder of the directory to change to. You can only change one folder at a time. "}}, "required": ["folder"]}, "response": {"type": "dict", "properties": {"current_working_directory": {"type": "string", "description": "The new current working directory path."}}}}]
"""
        },
        {
            "role": "user",
            "content": "{\nid：task_1\nquestion：Please list the current directory contents.\n}"
        },
        {
            "role": "assistant",
            "content": "{\n    \"id\": \"task_1\",\n    \"func_name\": \"ls\",\n    \"params\": {}\n}"
        },
        {
            "role": "tool",
            "content": "{\"current_directory_content\": [\"experiment_log.txt\", \"previous_study_log.txt\"]}"
        },
        {
            "role": "user",
            "content": "{\nid：task_2\nquestion：Now try to navigate to scientific_data directory.\n}"
        }
    ]
    
    try:
        # 测试多轮对话格式化
        formatted_conversation = handler._format_prompt(conversation)
        print("多轮对话格式化结果:")
        print(formatted_conversation)
        print("-" * 50)
        
        # 测试推理
        result = handler.inference(conversation)
        print(f"回复: {result['response']}")
        print(f"输入token数: {result['input_tokens']}")
        print(f"输出token数: {result['output_tokens']}")
        print(f"延迟: {result['latency']:.2f}秒")
        if 'reasoning_content' in result and result['reasoning_content']:
            print(f"思考内容: {result['reasoning_content']}")
        
    except Exception as e:
        print(f"多轮对话测试失败: {e}")
        return False
    
    return True


if __name__ == "__main__":
    print("开始测试Qwen本地模型...")
    
    # 测试文件系统工具调用
    success1 = test_qwen_file_system_tools()
    
    # 测试多轮对话
    success2 = test_qwen_multi_turn_conversation()
    
    if success1 and success2:
        print("\n所有测试通过!")
    else:
        print("\n部分测试失败!")
    
    print("测试完成!") 