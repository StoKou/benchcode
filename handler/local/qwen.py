from handler.local.base_oss_handler import OSSHandler


class QwenLocalHandler(OSSHandler):
    def __init__(self, model_name, temperature=0.7, base_url=None, api_key=None) -> None:
        super().__init__(model_name, temperature, base_url, api_key)
        self.is_fc_model = False

    def _format_prompt(self, messages, function=None):
        """
        格式化Qwen模型的提示词
        """
        formatted_prompt = ""

        if messages[0]["role"] == "system":
            formatted_prompt += f"<|im_start|>system\n{messages[0]['content']}<|im_end|>\n"

        last_query_index = len(messages) - 1
        for offset, message in enumerate(reversed(messages)):
            idx = len(messages) - 1 - offset
            if (
                message["role"] == "user"
                and type(message["content"]) == str
                and not (
                    message["content"].startswith("<tool_response>")
                    and message["content"].endswith("</tool_response>")
                )
            ):
                last_query_index = idx
                break

        for idx, message in enumerate(messages):
            role = message["role"]
            content = message["content"]

            if role == "user" or (role == "system" and idx != 0):
                formatted_prompt += f"<|im_start|>{role}\n{content}<|im_end|>\n"

            elif role == "assistant":
                reasoning_content = ""
                if "reasoning_content" in message and message["reasoning_content"]:
                    reasoning_content = message["reasoning_content"]

                elif "</think>" in content:
                    parts = content.split("</think>")
                    reasoning_content = (
                        parts[0].rstrip("\n").split("<think>")[-1].lstrip("\n")
                    )
                    content = parts[-1].lstrip("\n")

                if idx > last_query_index:
                    if idx == len(messages) - 1 or reasoning_content:
                        formatted_prompt += (
                            f"<|im_start|>{role}\n<think>\n"
                            + reasoning_content.strip("\n")
                            + f"\n</think>\n\n"
                            + content.lstrip("\n")
                        )
                    else:
                        formatted_prompt += f"<|im_start|>{role}\n{content}"
                else:
                    formatted_prompt += f"<|im_start|>{role}\n{content}"

                formatted_prompt += "<|im_end|>\n"

            elif role == "tool":
                prev_role = messages[idx - 1]["role"] if idx > 0 else None
                next_role = messages[idx + 1]["role"] if idx < len(messages) - 1 else None

                if idx == 0 or prev_role != "tool":
                    formatted_prompt += "<|im_start|>user"

                formatted_prompt += f"\n<tool_response>\n{content}\n</tool_response>"

                if idx == len(messages) - 1 or next_role != "tool":
                    formatted_prompt += "<|im_end|>\n"

        formatted_prompt += "<|im_start|>assistant\n"
        return formatted_prompt

    def _parse_query_response_prompting(self, api_response) -> dict:
        """
        解析Qwen模型的响应
        """
        model_response = api_response.choices[0].text

        reasoning_content = ""
        cleaned_response = model_response
        
        # 提取思考内容
        if "</think>" in model_response:
            parts = model_response.split("</think>")
            reasoning_content = parts[0].rstrip("\n").split("<think>")[-1].lstrip("\n")
            cleaned_response = parts[-1].lstrip("\n")

        result = {
            "model_responses": cleaned_response,
            "input_token": api_response.usage.prompt_tokens,
            "output_token": api_response.usage.completion_tokens,
        }
        
        if reasoning_content:
            result["reasoning_content"] = reasoning_content
            
        return result 

    def inference(self, messages):
        """
        推理方法，兼容Runner调用
        """
        # 直接调用父类的推理方法，或者实现自己的推理逻辑
        # 这里假设父类有推理方法，如果没有需要自己实现
        try:
            # 如果父类有inference方法
            return super().inference(messages)
        except:
            # 如果父类没有inference方法，使用自己的实现
            formatted_prompt = self._format_prompt(messages)
            
            # 构造请求数据
            data = {
                "model": self.model_name,
                "prompt": formatted_prompt,
                "temperature": self.temperature,
                "max_tokens": 2048,
                "stop": ["<|im_end|>"]
            }
            
            import time
            import requests
            
            start_time = time.time()
            
            try:
                # 发送请求到本地vllm服务
                response = requests.post(
                    f"{self.base_url}/v1/completions",
                    json=data,
                    headers={"Content-Type": "application/json"}
                )
                response.raise_for_status()
                
                api_response_data = response.json()
                
                # 创建类似openai响应的对象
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