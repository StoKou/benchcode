import json
import re
import os
import sys
from typing import List, Dict, Any

# 添加父目录到路径中以导入executerPool
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from executerPool import ExecuterPool

def _try_execute_with_different_formats(pool, executer_id, func_call_str):
    """
    尝试用不同的参数格式执行函数调用
    
    Args:
        pool: 执行器池
        executer_id: 执行器ID
        func_call_str: 函数调用字符串
        
    Returns:
        (result, success): 执行结果和是否成功的标志
    """
    # 首先尝试原始格式
    execution_results = pool.execute_func(executer_id, [func_call_str])
    if execution_results:
        result = execution_results[0]
        # 如果结果不包含错误，直接返回
        if not (isinstance(result, str) and "Error during execution:" in result):
            return result, True
    
    # 如果原始格式失败，尝试处理参数格式
    import re
    
    # 匹配函数调用中的参数
    func_pattern = r'(\w+)\((.*)\)'
    match = re.match(func_pattern, func_call_str.strip())
    
    if not match:
        return execution_results[0] if execution_results else "Error: Unable to parse function call", False
    
    func_name = match.group(1)
    args_str = match.group(2)
    
    # 尝试修复引号问题
    try:
        # 处理类似 lst='['1', '2', '3']' 这样的语法错误
        # 将嵌套的引号转换为正确格式
        
        # 方法1：尝试去掉外层引号，保留内部结构
        # 匹配 key='[...]' 或 key='{...}' 等模式
        fixed_args = args_str
        
        # 处理列表格式：lst='[...]' -> lst=[...]
        list_pattern = r"(\w+)\s*=\s*'(\[.*?\])'"
        fixed_args = re.sub(list_pattern, r'\1=\2', fixed_args)
        
        # 处理字典格式：dict='{...}' -> dict={...}
        dict_pattern = r"(\w+)\s*=\s*'(\{.*?\})'"
        fixed_args = re.sub(dict_pattern, r'\1=\2', fixed_args)
        
        # 处理元组格式：tuple='(...)' -> tuple=(...)
        tuple_pattern = r"(\w+)\s*=\s*'(\(.*?\))'"
        fixed_args = re.sub(tuple_pattern, r'\1=\2', fixed_args)
        
        fixed_call = f"{func_name}({fixed_args})"
        
        # 尝试执行修复后的调用
        execution_results = pool.execute_func(executer_id, [fixed_call])
        if execution_results:
            result = execution_results[0]
            if not (isinstance(result, str) and "Error during execution:" in result):
                return result, True
        
        # 方法2：如果还是失败，尝试将所有参数都加上引号
        quote_pattern = r"(\w+)\s*=\s*([^,\)]+)"
        def add_quotes_if_needed(match_obj):
            key = match_obj.group(1)
            value = match_obj.group(2).strip()
            # 如果值没有被引号包围，加上引号
            if not ((value.startswith("'") and value.endswith("'")) or 
                   (value.startswith('"') and value.endswith('"'))):
                return f"{key}='{value}'"
            return f"{key}={value}"
        
        quoted_args = re.sub(quote_pattern, add_quotes_if_needed, args_str)
        quoted_call = f"{func_name}({quoted_args})"
        
        execution_results = pool.execute_func(executer_id, [quoted_call])
        if execution_results:
            result = execution_results[0]
            if not (isinstance(result, str) and "Error during execution:" in result):
                return result, True
    
    except Exception as e:
        pass
    
    # 如果所有尝试都失败，返回原始错误
    original_result = execution_results[0] if execution_results else f"Error: All execution attempts failed"
    return original_result, False

def process_nestful_data(input_json_file: str, output_json_file: str = None):
    """
    处理嵌套的函数调用数据，替换ground_truth中的变量引用
    
    Args:
        input_json_file: 输入的JSON文件路径
        output_json_file: 输出的JSON文件路径，如果为None则自动生成
    """
    # 如果没有指定输出文件名，则自动生成
    if output_json_file is None:
        base_name = os.path.splitext(input_json_file)[0]
        output_json_file = f"{base_name}_processed.json"
    
    # 读取输入JSON文件
    with open(input_json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 创建执行器池
    pool = ExecuterPool()
    
    # 处理每一个内容
    processed_data = []
    total_items = len(data)
    total_errors = 0
    error_details = []
    syntax_errors = 0  # 统计语法错误
    
    for item in data:
        try:
            # 创建当前项目的副本
            processed_item = item.copy()
            
            # 获取involved_classes
            involved_classes = item.get('involved_classes', [])
            if not involved_classes:
                processed_data.append(processed_item)
                continue
            
            # 使用第一个involved_class创建执行器
            class_name = involved_classes[0]
            executer_id = f"executer_{item['id']}"
            
            # 为不同的类名添加默认初始配置
            initial_config = _get_default_config_for_class(class_name)
            
            # 添加执行器到池中
            pool.add_executer(
                id=executer_id,
                executer_name=class_name,
                initial_config=initial_config
            )
            
            # 获取ground_truth
            ground_truth = item.get('ground_truth', [])
            if not ground_truth:
                processed_data.append(processed_item)
                continue
            
            # 创建results结果列表用于存储执行结果
            results = []
            # 创建新的ground_truth列表用于存储替换后的函数调用
            new_ground_truth = []
            item_has_error = False
            
            # 对ground_truth进行遍历
            for i, func_call in enumerate(ground_truth):
                try:
                    # 如果是第一个函数调用，直接执行并记录结果
                    if i == 0:
                        result, success = _try_execute_with_different_formats(pool, executer_id, func_call)
                        
                        # 只有修复后仍然失败才计入错误
                        if not success:
                            if not item_has_error:
                                total_errors += 1
                                error_details.append(f"Item {item['id']}: {result}")
                                item_has_error = True
                        
                        results.append(result)
                        # 第一个函数调用不变
                        new_ground_truth.append(func_call)
                    
                    else:
                        # 对后续函数调用进行变量替换
                        processed_func_call = _process_variable_substitution(func_call, results)
                        
                        # 检查替换后的函数调用是否有语法问题
                        if "''" in processed_func_call or '""' in processed_func_call:
                            syntax_errors += 1
                            if not item_has_error:
                                total_errors += 1
                                error_details.append(f"Item {item['id']}: Syntax error in {processed_func_call}")
                                item_has_error = True
                        
                        # 将替换后的函数调用添加到新的ground_truth中
                        new_ground_truth.append(processed_func_call)
                        
                        # 使用改进的执行方法，尝试不同格式
                        result, success = _try_execute_with_different_formats(pool, executer_id, processed_func_call)
                        
                        # 只有修复后仍然失败才计入错误
                        if not success:
                            if not item_has_error:
                                total_errors += 1
                                error_details.append(f"Item {item['id']}: {result}")
                                item_has_error = True
                        
                        results.append(result)
                        
                except Exception as e:
                    # 如果处理失败，保持原函数调用不变
                    new_ground_truth.append(func_call)
                    error_msg = f"Error during execution: {str(e)}"
                    results.append(error_msg)
                    if not item_has_error:
                        total_errors += 1
                        error_details.append(f"Item {item['id']}: {error_msg}")
                        item_has_error = True
            
            # 更新ground_truth为替换后的版本
            processed_item['ground_truth'] = new_ground_truth
            
        except Exception as e:
            total_errors += 1
            error_details.append(f"Item {item['id']}: Processing failed - {str(e)}")
        
        processed_data.append(processed_item)
    
    # 写入输出JSON文件
    with open(output_json_file, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    
    # 打印统计信息
    print(f"处理完成!")
    print(f"总共处理项目: {total_items}")
    print(f"包含错误的项目: {total_errors}")
    print(f"语法错误项目: {syntax_errors}")
    print(f"错误率: {total_errors/total_items*100:.2f}%")
    print(f"结果已保存到: {output_json_file}")
    
    if error_details:
        print(f"\n错误详情:")
        for detail in error_details[:20]:  # 显示前20个错误
            print(f"  {detail}")
        if len(error_details) > 20:
            print(f"  ... 还有 {len(error_details) - 20} 个错误")

def _process_variable_substitution(func_call: str, results: List[Any]) -> str:
    """
    处理函数调用中的变量替换，只处理 '$varN.output_M$' 格式
    
    Args:
        func_call: 原始函数调用字符串
        results: 之前执行的结果列表
        
    Returns:
        str: 处理后的函数调用字符串
    """
    # 匹配 '$varN.output_M$' 格式，包括外层的单引号
    pattern = r"'(\$var(\d+)\.output_\d+\$)'"
    
    def replace_variable(match):
        var_num = int(match.group(2))  # 提取变量编号
        result_index = var_num - 1     # 转换为结果列表索引 (var1 -> index 0)
        
        if 0 <= result_index < len(results):
            result_value = results[result_index]
            
            # 根据结果类型决定是否加引号
            if isinstance(result_value, list):
                # 如果是列表，直接返回字符串表示，不加引号
                return str(result_value)
            else:
                # 否则加单引号
                return f"'{result_value}'"
        else:
            # 如果索引超出范围，保持原样
            return match.group(0)
    
    # 执行替换
    processed_call = re.sub(pattern, replace_variable, func_call)
    return processed_call

def _is_already_quoted(value_str: str) -> bool:
    """
    检查字符串是否已经被引号包围
    
    Args:
        value_str: 要检查的字符串
        
    Returns:
        bool: 是否已经有引号
    """
    value_str = value_str.strip()
    return ((value_str.startswith("'") and value_str.endswith("'")) or 
            (value_str.startswith('"') and value_str.endswith('"')))

def _is_numeric_string(value_str: str) -> bool:
    """
    检查字符串是否表示数字
    
    Args:
        value_str: 要检查的字符串
        
    Returns:
        bool: 是否为数字字符串
    """
    try:
        float(value_str)
        return True
    except ValueError:
        return False

def _is_parseable_data_structure(result_str: str) -> bool:
    """
    判断字符串是否表示数据结构（列表、字典、元组等）
    
    Args:
        result_str: 结果字符串
        
    Returns:
        bool: 是否为数据结构
    """
    result_str = result_str.strip()
    
    # 检查是否以数据结构的标志开头
    data_structure_starts = ['[', '{', '(']
    data_structure_ends = [']', '}', ')']
    
    for start, end in zip(data_structure_starts, data_structure_ends):
        if result_str.startswith(start) and result_str.endswith(end):
            return True
    
    # 检查是否为数字
    try:
        float(result_str)
        return True
    except ValueError:
        pass
    
    # 检查是否为布尔值
    if result_str.lower() in ['true', 'false']:
        return True
    
    # 检查是否为None
    if result_str.lower() == 'none':
        return True
    
    return False

def _parse_result_value(result_str: str):
    """
    尝试将字符串结果解析为原始数据类型
    
    Args:
        result_str: 结果字符串
        
    Returns:
        解析后的值
    """
    # 去除首尾空白
    result_str = result_str.strip()
    
    try:
        # 尝试使用 eval 安全地解析 Python 字面量
        # 这可以处理数字、列表、字典、元组、布尔值等
        import ast
        return ast.literal_eval(result_str)
    except (ValueError, SyntaxError):
        # 如果解析失败，返回原字符串
        return result_str

def _get_default_config_for_class(class_name: str) -> Dict[str, Any]:
    """
    为不同的类提供默认配置
    
    Args:
        class_name: 类名
        
    Returns:
        Dict[str, Any]: 默认配置
    """
    if class_name == "GorillaFileSystem":
        return {
            "root": {
                "home": {
                    "type": "directory",
                    "contents": {
                        "user": {
                            "type": "directory",
                            "contents": {}
                        }
                    }
                }
            }
        }
    elif class_name == "Data Structure & Collection Management":
        return {}  # DSACM 通常不需要特殊配置
    elif class_name == "Type & Format Conversion":
        return {}  # TAFC 通常不需要特殊配置
    elif class_name == "String Manipulation":
        return {}  # SM 通常不需要特殊配置
    elif class_name == "Generation & Creation":
        return {}  # GAC 通常不需要特殊配置
    elif class_name == "Numeric & Mathematical Operations":
        return {}  # NAMO 通常不需要特殊配置
    else:
        # 其他类型使用空配置
        return {}

if __name__ == "__main__":
    input_file = "/home/sk/code02/data/category/Type & Format Conversion.json"
    process_nestful_data(input_file)