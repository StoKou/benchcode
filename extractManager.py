from dataclasses import dataclass
from typing import Optional, Any, Dict, List
import re
import time
from constants.baseClass import ExecuteFunc, ExecuteFuncs, ToolResponse, ToolResponses, ToolResponseStatus
import json
import random
import time

class ExtractManager:
    def __init__(self):
        """初始化ExecuteFuncs、ToolResponses和计数器"""
        self.execute_funcs = ExecuteFuncs(functions=[])
        self.tool_responses = ToolResponses(responses=[])
        self.id_counter = 0
        self.func_counter = 0
    
    def id2mark(self, id: str) -> Optional[str]:
        """输入id,查询ExecuteFuncs的每一个元素，找到返回对应的id_mark"""
        try:
            for func in self.execute_funcs.functions:
                if func.id == id:
                    return func.id_mark
            return None
        except Exception:
            return None
    
    def mark2id(self, id_mark: str) -> Optional[str]:
        """输入id_mark，查找ExecuteFuncs，返回id"""
        try:
            for func in self.execute_funcs.functions:
                if func.id_mark == id_mark:
                    return func.id
            return None
        except Exception:
            return None
    
    def mark2func(self, func_mark: str) -> Optional[str]:
        """输入func_mark，查找ExecuteFuncs，返回func"""
        try:
            for func in self.execute_funcs.functions:
                if func.func_mark == func_mark:
                    return func.func
            return None
        except Exception:
            return None
    
    def func2mark(self, func: str) -> Optional[str]:
        """输入func，查找ExecuteFuncs，返回func_mark"""
        try:
            for func_obj in self.execute_funcs.functions:
                if func_obj.func == func:
                    return func_obj.func_mark
            return None
        except Exception:
            return None
    
    def get_id_mark(self, id: str) -> str:
        """输入id,使用当前时间+id_counter作为id_mark，然后加一"""
        try:
            current_time = str(int(time.time()))
            id_mark = f"{current_time}{self.id_counter}"
            self.id_counter += 1
            return id_mark
        except Exception:
            return None
    
    def get_func_mark(self, func: str) -> str:
        """输入func,使用当前时间+随机数+func_counter作为func_mark,然后加一"""
        try:
            current_time = str(int(time.time()))
            random_num = str(random.randint(100000, 999999))
            func_mark = f"{current_time}{random_num}{self.func_counter}"
            self.func_counter += 1
            return func_mark
        except Exception:
            return None
    
    def input_extract(self, input_data: str) -> Optional[ExecuteFuncs]:
        """提取任务内容并创建ExecuteFuncs"""
        try:
            # 解析JSON格式的输入
            import json
            
            # 尝试解析JSON
            try:
                data = json.loads(input_data.strip())
            except json.JSONDecodeError:
                return None
            
            # 验证必要字段
            if not all(key in data for key in ['id', 'func_name', 'params']):
                return None
            
            # 提取基本信息
            id = data['id']
            func_name = data['func_name']
            params = data['params']
            
            # 构建函数调用格式 func_name(params_name1=params_value1, params_name2=params_value2...)
            param_strings = []
            for param_name, param_value in params.items():
                if isinstance(param_value, str):
                    param_strings.append(f'{param_name}="{param_value}"')
                else:
                    param_strings.append(f'{param_name}={param_value}')
            
            func = f"{func_name}({', '.join(param_strings)})"
            
            # 生成id_mark和func_mark
            id_mark = self.get_id_mark(id)
            func_mark = self.get_func_mark(func)
            
            # 创建ExecuteFunc对象
            execute_func = ExecuteFunc(
                id=id,
                id_mark=id_mark,
                func=func,
                func_mark=func_mark
            )
            
            # 创建ExecuteFuncs对象
            execute_funcs = ExecuteFuncs(functions=[execute_func])
            
            # 添加到主ExecuteFuncs中
            self.execute_funcs.functions.append(execute_func)
            
            return execute_funcs
            
        except Exception as e:
            print(f"Error in input_extract: {e}")
            return None

    def output_format(self, tool_response: ToolResponse) -> Optional[Dict]:
        """根据ToolResponse的status返回不同格式的json"""
        try:
            if tool_response.status == ToolResponseStatus.WAIT:
                # status=0 (WAIT)
                return {
                    'role': 'tool',
                    'content': tool_response.response
                }
            elif tool_response.status == ToolResponseStatus.FINISHED:
                # status=1 (FINISHED)
                return {
                    'role': 'tool',
                    'tool call content': tool_response.func,
                    'response': tool_response.response
                }
            else:
                return None
                
        except Exception as e:
            print(f"Error in output_format: {e}")
            return None

# 测试代码
def test_extract_manager():
    # 创建ExtractManager实例
    manager = ExtractManager()
    
    # 测试输入数据 - 使用带转义字符的JSON格式，与result_simple.json中的格式完全相同
    test_inputs = [
        "{\"id\": \"file_0\", \"func_name\": \"cd\", \"params\": {\"folder\": \"scientific_data\"}}",
        "{\"id\": \"file_0\", \"func_name\": \"mkdir\", \"params\": {\"dir_name\": \"scientific_data\"}}",
        "{\"id\": \"file_0\", \"func_name\": \"sort\", \"params\": {\"file_name\": \"experiment_log.txt\"}}",
        "{\"id\": \"file_0\", \"func_name\": \"mv\", \"params\": {\"source\": \"experiment_log.txt\", \"destination\": \"sorted_log.txt\"}}",
        "{\"id\": \"file_0\", \"func_name\": \"wc\", \"params\": {\"file_name\": \"sorted_log.txt\", \"mode\": \"l\"}}",
        "{\"id\": \"file_0\", \"func_name\": \"ls\", \"params\": {\"a\": true}}"
    ]
    
    print("=== 测试 input_extract 方法 ===")
    
    # 处理所有输入
    for i, test_input in enumerate(test_inputs, 1):
        print(f"\n--- 处理第 {i} 个输入 ---")
        print(f"输入数据: {test_input}")
        
        result = manager.input_extract(test_input)
        if result and isinstance(result, ExecuteFuncs):
            print(f"解析成功，包含 {len(result.functions)} 个函数")
            
            for j, func in enumerate(result.functions, 1):
                print(f"  函数 {j}:")
                print(f"    id: {func.id}")
                print(f"    id_mark: {func.id_mark}")
                print(f"    func: {func.func}")
                print(f"    func_mark: {func.func_mark}")
        else:
            print("解析失败，返回 None")
    
    print(f"\n当前ExecuteFuncs总共包含 {len(manager.execute_funcs.functions)} 个函数")
    
    # 测试查询方法
    print("\n=== 测试查询方法 ===")
    if manager.execute_funcs.functions:
        for i, func in enumerate(manager.execute_funcs.functions, 1):
            print(f"\n测试查询第 {i} 个函数:")
            print(f"  id: {func.id}")
            print(f"  id_mark: {func.id_mark}")
            print(f"  func: {func.func}")
            print(f"  func_mark: {func.func_mark}")
            
            # 测试各种查询方法
            id_mark = manager.id2mark(func.id)
            print(f"  id2mark结果: {id_mark}")
            
            id_result = manager.mark2id(func.id_mark)
            print(f"  mark2id结果: {id_result}")
            
            func_result = manager.mark2func(func.func_mark)
            print(f"  mark2func结果: {func_result}")
            
            func_mark_result = manager.func2mark(func.func)
            print(f"  func2mark结果: {func_mark_result}")
    
    # 测试output_format方法 - 基于创建的ExecuteFunc创建ToolResponse
    print("\n=== 测试 output_format 方法 ===")
    
    if manager.execute_funcs.functions:
        for i, func in enumerate(manager.execute_funcs.functions, 1):
            print(f"\n--- 测试第 {i} 个函数的ToolResponse ---")
            
            # 创建WAIT状态的ToolResponse
            print(f"\n** WAIT状态测试 **")
            wait_response = ToolResponse(
                id=func.id,
                id_mark=func.id_mark,
                func=func.func,
                func_mark=func.func_mark,
                status=ToolResponseStatus.WAIT,
                response=f"正在执行 {func.func}..."
            )
            
            wait_output = manager.output_format(wait_response)
            print(f"WAIT状态输出: {json.dumps(wait_output, ensure_ascii=False, indent=2)}")
            
            # 创建FINISHED状态的ToolResponse
            print(f"\n** FINISHED状态测试 **")
            finished_response = ToolResponse(
                id=func.id,
                id_mark=func.id_mark,
                func=func.func,
                func_mark=func.func_mark,
                status=ToolResponseStatus.FINISHED,
                response=f"成功执行 {func.func}"
            )
            
            finished_output = manager.output_format(finished_response)
            print(f"FINISHED状态输出: {json.dumps(finished_output, ensure_ascii=False, indent=2)}")
            
            # 将ToolResponse添加到manager的tool_responses中
            manager.tool_responses.responses.extend([wait_response, finished_response])
    
    print(f"\n=== 测试总结 ===")
    print(f"总共创建了 {len(manager.execute_funcs.functions)} 个ExecuteFunc")
    print(f"总共创建了 {len(manager.tool_responses.responses)} 个ToolResponse")
    
    # 展示所有创建的函数
    print(f"\n所有创建的函数:")
    for i, func in enumerate(manager.execute_funcs.functions, 1):
        print(f"  {i}. {func.func} (id: {func.id}, id_mark: {func.id_mark})")

# 运行测试
if __name__ == "__main__":
    test_extract_manager()