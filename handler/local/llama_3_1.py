import json
from handler.local.base_oss_handler import OSSHandler



class LlamaHandler_3_1(OSSHandler):
    """
    Llama 3.1 系列模型的本地处理器，支持函数调用功能
    参考官方文档：https://www.llama.com/docs/model-cards-and-prompt-formats/llama3_1/#json-based-tool-calling
    """
    
    def __init__(self, model_name, temperature=0.7, base_url=None, api_key=None) -> None:
        super().__init__(model_name, temperature, base_url, api_key)
        self.model_name_huggingface = model_name.replace("-FC", "")
        self.is_fc_model = True  # 标记为函数调用模型

    def _format_prompt(self, messages, function=None):
        """
        格式化 Llama 3.1 模型的提示词，支持函数调用
        """
        formatted_prompt = "<|begin_of_text|>"

        system_message = ""
        remaining_messages = messages
        if messages[0]["role"] == "system":
            system_message = messages[0]["content"].strip()
            remaining_messages = messages[1:]

        # 添加系统消息
        formatted_prompt += "<|start_header_id|>system<|end_header_id|>\n\n"
        formatted_prompt += "Environment: ipython\n"
        formatted_prompt += "Cutting Knowledge Date: December 2023\n"
        formatted_prompt += "Today Date: 26 Jul 2024\n\n"
        formatted_prompt += system_message + "<|eot_id|>"

        # Llama 3.1 在第一个用户消息中传递自定义工具
        is_first_user_message = True
        for message in remaining_messages:
            if message["role"] == "user" and is_first_user_message:
                is_first_user_message = False
                formatted_prompt += "<|start_header_id|>user<|end_header_id|>\n\n"
                
                # 如果有函数定义，添加函数调用指令
                if function:
                    formatted_prompt += "Given the following functions, please respond with a JSON for a function call "
                    formatted_prompt += "with its proper arguments that best answers the given prompt.\n\n"
                    formatted_prompt += 'Respond in the format {"name": function name, "parameters": dictionary of argument name and its value}.'
                    formatted_prompt += "Do not use variables.\n\n"
                    for func in function:
                        formatted_prompt += json.dumps(func, indent=4) + "\n\n"
                
                formatted_prompt += f"{message['content'].strip()}<|eot_id|>"

            elif message["role"] == "tool":
                formatted_prompt += "<|start_header_id|>ipython<|end_header_id|>\n\n"
                if isinstance(message["content"], (dict, list)):
                    formatted_prompt += json.dumps(message["content"])
                else:
                    formatted_prompt += message["content"]
                formatted_prompt += "<|eot_id|>"

            else:
                formatted_prompt += f"<|start_header_id|>{message['role']}<|end_header_id|>\n\n{message['content'].strip()}<|eot_id|>"

        formatted_prompt += "<|start_header_id|>assistant<|end_header_id|>\n\n"
        return formatted_prompt


    def decode_ast(self, result, language="Python"):
        """
        解析函数调用结果为 AST 格式
        """
        result = result.replace("<|python_tag|>", "")
        # Llama 有时用 `;` 分隔函数调用，有时用 `,`
        if ";" in result:
            function_calls = result.split(";")
            function_calls = [json.loads(func_call.strip()) for func_call in function_calls if func_call.strip()]
        else:
            try:
                function_calls = json.loads(result)
                if isinstance(function_calls, dict):
                    function_calls = [function_calls]
            except json.JSONDecodeError:
                # 如果 JSON 解析失败，尝试使用 eval
                function_calls = eval(result)
                if isinstance(function_calls, dict):
                    function_calls = [function_calls]

        decoded_output = []
        for func_call in function_calls:
            name = func_call["name"]
            params = func_call["parameters"]
            decoded_output.append({name: params})

        return decoded_output


    def decode_execute(self, result):
        """
        解析函数调用结果为执行格式
        """
        result = result.replace("<|python_tag|>", "")
        # Llama 有时用 `;` 分隔函数调用，有时用 `,`
        if ";" in result:
            function_calls = result.split(";")
            function_calls = [json.loads(func_call.strip()) for func_call in function_calls if func_call.strip()]
        else:
            try:
                function_calls = json.loads(result)
                if isinstance(function_calls, dict):
                    function_calls = [function_calls]
            except json.JSONDecodeError:
                function_calls = eval(result)
                if isinstance(function_calls, dict):
                    function_calls = [function_calls]

        execution_list = []
        for func_call in function_calls:
            name = func_call["name"]
            params = func_call["parameters"]
            execution_list.append(
                f"{name}({','.join([f'{k}={repr(v)}' for k,v in params.items()])})"
            )

        return execution_list

    def _parse_query_response_prompting(self, api_response) -> dict:
        """
        解析 Llama 3.1 模型的响应
        """
        model_response = api_response.choices[0].text

        reasoning_content = ""
        cleaned_response = model_response
        
        # 提取思考内容
        if "</think>" in model_response:
            parts = model_response.split("</think>")
            reasoning_content = parts[0].rstrip("\n").split("<think>")[-1].lstrip("\n")
            cleaned_response = parts[-1].lstrip("\n")

        # 清理可能的结束标记
        cleaned_response = cleaned_response.replace("<|eot_id|>", "").strip()

        result = {
            "model_responses": cleaned_response,
            "input_token": api_response.usage.prompt_tokens,
            "output_token": api_response.usage.completion_tokens,
        }
        
        if reasoning_content:
            result["reasoning_content"] = reasoning_content
            
        return result

    def inference(self, messages, functions=None):
        """
        推理方法，支持函数调用
        """
        try:
            # 如果父类有 inference 方法
            return super().inference(messages)
        except:
            # 使用自己的实现
            formatted_prompt = self._format_prompt(messages, functions)
            
            # 构造请求数据
            data = {
                "model": self.model_name,
                "prompt": formatted_prompt,
                "temperature": self.temperature,
                "max_tokens": 2048,
                "stop": ["<|eot_id|>", "<|end_of_text|>"]
            }
            
            import time
            import requests
            
            start_time = time.time()
            
            try:
                # 发送请求到本地 vllm 服务
                response = requests.post(
                    f"{self.base_url}/completions",
                    json=data,
                    headers={"Content-Type": "application/json"}
                )
                response.raise_for_status()
                
                api_response_data = response.json()
                
                # 创建类似 openai 响应的对象
                class MockResponse:
                    def __init__(self, data):
                        self.choices = [MockChoice(data['choices'][0])]
                        self.usage = MockUsage(data['usage'])
                
                class MockChoice:
                    def __init__(self, choice_data):
                        self.text = choice_data['text']
                
                class MockUsage:
                    def __init__(self, usage_data):
                        self.prompt_tokens = usage_data['prompt_tokens']
                        self.completion_tokens = usage_data['completion_tokens']
                
                api_response = MockResponse(api_response_data)
                
                # 解析响应
                parsed_result = self._parse_query_response_prompting(api_response)
                
                end_time = time.time()
                latency = end_time - start_time
                
                return {
                    "response": parsed_result["model_responses"],
                    "input_tokens": parsed_result["input_token"],
                    "output_tokens": parsed_result["output_token"],
                    "latency": latency,
                    "reasoning_content": parsed_result.get("reasoning_content", "")
                }
                
            except Exception as e:
                raise Exception(f"推理失败: {str(e)}")


    def _pre_query_processing_prompting(self, test_entry: dict) -> dict:
        """
        预处理查询，支持函数调用
        """
        functions = test_entry.get("function", [])
        
        # 这里可以添加语言特定的预处理逻辑
        # functions = func_doc_language_specific_pre_processing(functions, test_category)
        
        return {"message": [], "function": functions}
