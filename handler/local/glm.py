import json
from handler.local.base_oss_handler import OSSHandler


class GLMHandler(OSSHandler):
    def __init__(self, model_name, temperature=0.7, base_url=None, api_key=None, dtype="bfloat16") -> None:
        super().__init__(model_name, temperature, base_url, api_key, dtype)
        self.stop_token_ids = [151329, 151336, 151338]
        self.is_fc_model = True

    def _format_prompt(self, messages, function=None):
        """
        格式化GLM模型的提示词
        基于GLM-4的chat template格式
        """
        formatted_prompt = ""
        
        # 如果有函数工具，添加系统提示和工具描述
        if function and len(function) > 0:
            formatted_prompt = "[gMASK]<sop><|system|>\n你是一个名为 ChatGLM 的人工智能助手。你是基于智谱AI训练的语言模型 GLM-4 模型开发的，你的任务是针对用户的问题和要求提供适当的答复和支持。\n\n# 可用工具"
            
            for func in function:
                if isinstance(func, dict):
                    if 'name' in func:
                        formatted_prompt += f"\n\n## {func['name']}\n\n{json.dumps(func, indent=4)}"
                    elif 'function' in func:
                        formatted_prompt += f"\n\n## {func['function']['name']}\n\n{json.dumps(func['function'], indent=4)}"
                    formatted_prompt += "\n在调用上述函数时，请使用 Json 格式表示调用的参数。"
        else:
            formatted_prompt = "[gMASK]<sop>"

        # 添加对话消息
        for message in messages:
            role = message['role']
            content = message['content']
            
            if role == "system" and not function:
                formatted_prompt += f"<|system|>\n{content}"
            elif role in ["user", "assistant"]:
                formatted_prompt += f"<|{role}|>\n{content}"

        # 添加助手开始标记
        formatted_prompt += "<|assistant|>"

        return formatted_prompt

    def _parse_query_response_prompting(self, api_response) -> dict:
        """
        解析GLM模型的API响应
        """
        model_response = api_response.choices[0].text
        
        # GLM的响应通常比较直接，不需要特殊的解析
        result = {
            "model_responses": model_response,
            "input_token": api_response.usage.prompt_tokens,
            "output_token": api_response.usage.completion_tokens,
        }
        
        return result

    def decode_ast(self, result, language="Python"):
        """
        解码AST格式的函数调用
        """
        args = result.split("\n")
        if len(args) == 1:
            func = [args[0]]
        elif len(args) >= 2:
            try:
                func = [{args[0]: json.loads(args[1])}]
            except json.JSONDecodeError:
                func = [args[0]]
        return func

    def decode_execute(self, result):
        """
        解码执行格式的函数调用
        """
        args = result.split("\n")
        if len(args) == 1:
            func = args[0]
        elif len(args) >= 2:
            func = [{args[0]: args[1]}]
        
        # 这里可能需要根据具体需求转换为函数调用格式
        return func

    def inference(self, messages, functions=None):
        """
        GLM模型的推理方法
        """
        try:
            # 使用父类的推理方法
            return super().inference(messages)
        except Exception as e:
            # 如果父类方法失败，使用自定义实现
            formatted_prompt = self._format_prompt(messages, functions)
            
            import time
            
            start_time = time.time()
            
            try:
                api_response = self.client.completions.create(
                    model=self.model_name_huggingface,
                    temperature=self.temperature,
                    prompt=formatted_prompt,
                    max_tokens=4096,
                    timeout=72000,
                    stop=[self.stop_token_ids] if hasattr(self, 'stop_token_ids') else None
                )
                
                end_time = time.time()
                latency = end_time - start_time
                
                # 解析响应
                parsed_result = self._parse_query_response_prompting(api_response)
                
                return {
                    "response": parsed_result["model_responses"],
                    "input_tokens": parsed_result["input_token"],
                    "output_tokens": parsed_result["output_token"],
                    "latency": latency,
                }
                
            except Exception as e:
                raise Exception(f"GLM推理失败: {str(e)}")
