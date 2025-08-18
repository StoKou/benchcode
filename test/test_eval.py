import re
from typing import List, Tuple, Set
import os
import sys
import ast
import json
from typing import List, Dict, Any, Optional

# 添加父目录到路径以便导入utils模块
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from eval.utils import extract_func, compute_f1score_func, extract_params, compute_f1score_params, check_config
from eval.utils_check import check_execute_result
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def test_functions():
    # 测试数据
    list1 = [
        "get_user_stats(username=\"AI_enthusiast\")",
        "get_user_tweets(username=\"AI_enthusiast\")",
        "get_tweet(tweet_id=18)",
        "comment(tweet_id=18, comment_content=\"A very important point to consider.\")"
    ]
    
    list2 = [
        "get_user_stats(username='AI_enthusiast')",
        "get_user_tweets(username='AI_enthusiast')",
        "comment(tweet_id=18, comment_content='A very important point to consider.')"
    ]
    
    print("=== 测试 extract_func ===")
    funcs1 = extract_func(list1)
    funcs2 = extract_func(list2)
    print(f"list1 函数名: {funcs1}")
    print(f"list2 函数名: {funcs2}")
    
    print("\n=== 测试 compute_f1score_func ===")
    f1_func = compute_f1score_func(list1, list2)
    print(f"函数F1分数: {f1_func:.4f}")
    
    print("\n=== 测试 extract_params ===")
    params1 = extract_params(list1)
    params2 = extract_params(list2)
    print(f"list1 参数三元组: {params1}")
    print(f"list2 参数三元组: {params2}")
    
    print("\n=== 测试 compute_f1score_params ===")
    f1_params = compute_f1score_params(list1, list2)
    print(f"参数F1分数: {f1_params:.4f}")

def test_config_comparison():
    """测试配置比较功能"""
    config1 = {
        "TwitterAPI": {
            "username": "socialStar",
            "password": "superSecret!",
            "authenticated": False,
            "api_version": "v2.1",
            "theme": "dark",
            "following_list": [
                "elonmusk",
                "nasa"
            ],
            "tweets": {
                "0": {
                    "id": 0,
                    "username": "techguru",
                    "content": "Just got the new gadget, it's amazing!",
                    "tags": [
                        "#tech"
                    ],
                    "mentions": []
                },
                "1": {
                    "id": 1,
                    "username": "foodieFan",
                    "content": "Best pasta I've ever had.",
                    "tags": [
                        "#food"
                    ],
                    "mentions": []
                }
            },
            "tweet_counter": 2
        }
    }
    
    config2 = {
        "TwitterAPI": {
            "username": "data_wiz",
            "password": "password123",
            "authenticated": False,
            "following_list": [
                "elonmusk",
                "nasa"
            ],
            "api_details": {
                "version": "2.0",
                "rate_limit": 100
            },
            "tweet_counter": 0
        }
    }
    
    # 测试相同配置
    config3 = config1.copy()
    
    print("\n=== 测试 check_config ===")
    result1 = check_config(config1, config2)
    result2 = check_config(config1, config3)
    print(f"config1 与 config2 比较: {result1}")
    print(f"config1 与 config3 比较: {result2}")

def test_complex_params():
    """测试复杂参数的提取功能"""
    print("\n=== 测试复杂参数 ===")
    
    # 包含字符串和列表参数的测试用例
    test_calls = [
        'send_message(comment="Hello, world", priority=1)',
        'update_data(key=[1, 2, 3], status="active")',
        'process_request(comment="Hello, world", key=[1, 2, 3])',
        'create_item(name="test", values=[1, 2, 3])',
        'log_info(message="Hello, world", level=2)'
    ]
    
    print("测试函数调用:")
    for call in test_calls:
        print(f"  {call}")
    
    print("\n=== extract_func 结果 ===")
    func_names = extract_func(test_calls)
    print(f"提取的函数名: {func_names}")
    
    print("\n=== extract_params 结果 ===")
    params = extract_params(test_calls)
    print("提取的参数三元组:")
    for param in params:
        func_name, param_name, param_value = param
        print(f"  函数: {func_name}, 参数: {param_name}, 值: {param_value}")
    
    # 测试包含您指定参数的特定函数调用
    specific_test = ['my_function(comment="Hello, world", key=[1, 2, 3])']
    print(f"\n=== 特定测试用例 ===")
    print(f"测试调用: {specific_test[0]}")
    
    specific_funcs = extract_func(specific_test)
    specific_params = extract_params(specific_test)
    
    print(f"函数名: {specific_funcs}")
    print("参数:")
    for param in specific_params:
        func_name, param_name, param_value = param
        print(f"  {param_name} = {param_value}")

def test_subsequence_functions():
    """测试子序列检查功能"""
    print("\n=== 测试子序列检查功能 ===")
    
    from eval.utils_check import is_subsequence, is_subsequence_unordered
    
    # 测试数据 - 直接使用JSON格式
    full_sequence = [
        {"func_name": "login", "params": {"username": "user1"}},
        {"func_name": "get_data", "params": {"id": 123}},
        {"func_name": "process_data", "params": {"data": "test"}},
        {"func_name": "save_result", "params": {"path": "/tmp/result"}},
        {"func_name": "logout", "params": {}}
    ]
    
    # 有序子序列测试
    ordered_subset = [
        {"func_name": "login", "params": {"username": "user1"}},
        {"func_name": "process_data", "params": {"data": "test"}},
        {"func_name": "logout", "params": {}}
    ]
    
    # 无序子集测试
    unordered_subset = [
        {"func_name": "logout", "params": {}},
        {"func_name": "login", "params": {"username": "user1"}},
        {"func_name": "save_result", "params": {"path": "/tmp/result"}}
    ]
    
    # 不匹配的子集测试
    non_matching_subset = [
        {"func_name": "login", "params": {"username": "user2"}},  # 不同参数
        {"func_name": "delete_data", "params": {"id": 123}}       # 不存在的函数
    ]
    
    print("完整序列:")
    for func in full_sequence:
        print(f"  {func}")
    
    print(f"\n有序子序列测试:")
    for func in ordered_subset:
        print(f"  {func}")
    result1 = is_subsequence(ordered_subset, full_sequence)
    print(f"结果: {result1}")
    
    print(f"\n无序子集测试:")
    for func in unordered_subset:
        print(f"  {func}")
    result2 = is_subsequence_unordered(unordered_subset, full_sequence)
    print(f"结果: {result2}")
    
    print(f"\n不匹配子集测试:")
    for func in non_matching_subset:
        print(f"  {func}")
    result3 = is_subsequence_unordered(non_matching_subset, full_sequence)
    print(f"结果: {result3}")

def test_check_execute_result():
    """测试执行结果检查功能"""
    print("\n=== 测试 check_execute_result ===")
    
    from eval.utils_check import check_execute_result
    
    # 测试案例1：完全匹配的有序子序列
    print("测试案例1 - 完全匹配的有序子序列:")
    ground_truth_1 = [
        {"func_name": "connect", "params": {"server": "db1"}},
        {"func_name": "query", "params": {"sql": "SELECT * FROM users"}},
        {"func_name": "disconnect", "params": {}}
    ]
    
    model_response_1 = [
        {"func_name": "init", "params": {"config": "default"}},
        {"func_name": "connect", "params": {"server": "db1"}},
        {"func_name": "authenticate", "params": {"token": "abc123"}},
        {"func_name": "query", "params": {"sql": "SELECT * FROM users"}},
        {"func_name": "process_results", "params": {}},
        {"func_name": "disconnect", "params": {}},
        {"func_name": "cleanup", "params": {}}
    ]
    
    print("ground_truth:", ground_truth_1)
    print("model_response:", model_response_1)
    result1 = check_execute_result(ground_truth_1, model_response_1)
    print(f"结果: {result1}")
    print(f"期望: valid=True, coverage=1.0")
    
    # 测试案例2：部分匹配的情况
    print(f"\n测试案例2 - 部分匹配:")
    ground_truth_2 = [
        {"func_name": "login", "params": {"username": "user1"}},
        {"func_name": "get_data", "params": {"id": 123}},
        {"func_name": "process_data", "params": {"data": "test"}},
        {"func_name": "logout", "params": {}}
    ]
    
    model_response_2 = [
        {"func_name": "login", "params": {"username": "user1"}},
        {"func_name": "get_data", "params": {"id": 123}},
        {"func_name": "save_data", "params": {"path": "/tmp"}},  # 不匹配
        {"func_name": "cleanup", "params": {}}
    ]
    
    print("ground_truth:", ground_truth_2)
    print("model_response:", model_response_2)
    result2 = check_execute_result(ground_truth_2, model_response_2)
    print(f"结果: {result2}")
    print(f"期望: valid=False, coverage=0.5")
    
    # 测试案例3：完全不匹配
    print(f"\n测试案例3 - 完全不匹配:")
    ground_truth_3 = [
        {"func_name": "function_a", "params": {"param1": "value1"}},
        {"func_name": "function_b", "params": {"param2": "value2"}}
    ]
    
    model_response_3 = [
        {"func_name": "function_x", "params": {"param1": "value1"}},
        {"func_name": "function_y", "params": {"param2": "value2"}}
    ]
    
    print("ground_truth:", ground_truth_3)
    print("model_response:", model_response_3)
    result3 = check_execute_result(ground_truth_3, model_response_3)
    print(f"结果: {result3}")
    print(f"期望: valid=False, coverage=0.0")
    
    # 测试案例4：空 ground_truth
    print(f"\n测试案例4 - 空 ground_truth:")
    ground_truth_4 = []
    model_response_4 = [
        {"func_name": "some_function", "params": {"param": "value"}}
    ]
    
    print("ground_truth:", ground_truth_4)
    print("model_response:", model_response_4)
    result4 = check_execute_result(ground_truth_4, model_response_4)
    print(f"结果: {result4}")
    print(f"期望: valid=True, coverage=1.0 (空ground_truth)")
    
    # 测试案例5：空 model_response
    print(f"\n测试案例5 - 空 model_response:")
    ground_truth_5 = [
        {"func_name": "required_function", "params": {"param": "value"}}
    ]
    model_response_5 = []
    
    print("ground_truth:", ground_truth_5)
    print("model_response:", model_response_5)
    result5 = check_execute_result(ground_truth_5, model_response_5)
    print(f"结果: {result5}")
    print(f"期望: valid=False, coverage=0.0")
    
    # 测试案例6：顺序错误但包含所有元素
    print(f"\n测试案例6 - 顺序错误但包含所有元素:")
    ground_truth_6 = [
        {"func_name": "step1", "params": {"param": "a"}},
        {"func_name": "step2", "params": {"param": "b"}},
        {"func_name": "step3", "params": {"param": "c"}}
    ]
    
    model_response_6 = [
        {"func_name": "step2", "params": {"param": "b"}},
        {"func_name": "step1", "params": {"param": "a"}},
        {"func_name": "step3", "params": {"param": "c"}}
    ]
    
    print("ground_truth:", ground_truth_6)
    print("model_response:", model_response_6)
    result6 = check_execute_result(ground_truth_6, model_response_6)
    print(f"结果: {result6}")
    print(f"期望: valid=False (顺序不对), coverage < 1.0")
    
    # 测试案例7：重复元素
    print(f"\n测试案例7 - 重复元素:")
    ground_truth_7 = [
        {"func_name": "process", "params": {"data": "item1"}},
        {"func_name": "process", "params": {"data": "item1"}},
        {"func_name": "finalize", "params": {}}
    ]
    
    model_response_7 = [
        {"func_name": "process", "params": {"data": "item1"}},
        {"func_name": "other_step", "params": {}},
        {"func_name": "process", "params": {"data": "item1"}},
        {"func_name": "finalize", "params": {}}
    ]
    
    print("ground_truth:", ground_truth_7)
    print("model_response:", model_response_7)
    result7 = check_execute_result(ground_truth_7, model_response_7)
    print(f"结果: {result7}")
    print(f"期望: valid=True, coverage=1.0")
    
    # 测试案例8：参数不同但函数名相同
    print(f"\n测试案例8 - 参数不同但函数名相同:")
    ground_truth_8 = [
        {"func_name": "get_user", "params": {"id": 123}},
        {"func_name": "get_user", "params": {"id": 456}}
    ]
    
    model_response_8 = [
        {"func_name": "get_user", "params": {"id": 123}},
        {"func_name": "get_user", "params": {"id": 789}}  # 不同的参数
    ]
    
    print("ground_truth:", ground_truth_8)
    print("model_response:", model_response_8)
    result8 = check_execute_result(ground_truth_8, model_response_8)
    print(f"结果: {result8}")
    print(f"期望: valid=False, coverage=0.5")
    
    # 测试案例9：复杂嵌套参数
    print(f"\n测试案例9 - 复杂嵌套参数:")
    ground_truth_9 = [
        {"func_name": "complex_func", "params": {"data": {"nested": {"value": 42}}, "list": [1, 2, 3]}}
    ]
    
    model_response_9 = [
        {"func_name": "other_func", "params": {}},
        {"func_name": "complex_func", "params": {"data": {"nested": {"value": 42}}, "list": [1, 2, 3]}},
        {"func_name": "cleanup", "params": {}}
    ]
    
    print("ground_truth:", ground_truth_9)
    print("model_response:", model_response_9)
    result9 = check_execute_result(ground_truth_9, model_response_9)
    print(f"结果: {result9}")
    print(f"期望: valid=True, coverage=1.0")
    
    # 测试案例10：异常处理测试
    print(f"\n测试案例10 - 异常处理测试:")
    try:
        # 传入无效数据类型
        result10 = check_execute_result("invalid_input", model_response_1)
        print(f"结果: {result10}")
        print(f"期望: 包含error字段")
    except Exception as e:
        print(f"捕获异常: {e}")
    
    # 汇总测试结果
    print(f"\n=== 测试汇总 ===")
    test_results = [result1, result2, result3, result4, result5, result6, result7, result8, result9]
    valid_count = sum(1 for r in test_results if r.get('valid', False))
    print(f"总共测试案例: {len(test_results)}")
    print(f"返回valid=True的案例: {valid_count}")
    print(f"返回valid=False的案例: {len(test_results) - valid_count}")
    
    # 验证返回格式的一致性
    print(f"\n=== 验证返回格式 ===")
    required_fields = ['valid']
    optional_fields = ['matched_count', 'total_count', 'coverage', 'matched_items', 'unmatched_items', 'reason', 'error']
    
    for i, result in enumerate(test_results, 1):
        print(f"案例{i}:")
        print(f"  包含必需字段: {all(field in result for field in required_fields)}")
        print(f"  字段列表: {list(result.keys())}")
        if 'coverage' in result:
            print(f"  覆盖率: {result['coverage']:.2f}")

def test_transform_func_to_json():
    """测试 transform_func_to_json 功能"""
    print("\n=== 测试 transform_func_to_json ===")
    
    from eval.utils import transform_func_to_json
    
    # 测试案例1：基本函数调用
    test_calls_1 = [
        'get_user_stats(username="AI_enthusiast")',
        'get_user_tweets(username="AI_enthusiast")', 
        'get_tweet(tweet_id=18)',
        'comment(tweet_id=18, comment_content="A very important point to consider.")'
    ]
    
    print("测试案例1 - 基本函数调用:")
    for call in test_calls_1:
        print(f"  {call}")
    
    result1 = transform_func_to_json(test_calls_1)
    print("转换结果:")
    for i, json_obj in enumerate(result1):
        print(f"  {i}: {json_obj}")
    
    # 测试案例2：复杂参数类型
    test_calls_2 = [
        'find_kth_largest(nums=[5, 4, 3, 2, 1], k=3)',
        'convert_to_float_or_string(input_string=3)',
        'process_data(items=[1, 2, 3], flag=True, name="test")',
        'calculate(x=10.5, y=20)'
    ]
    
    print(f"\n测试案例2 - 复杂参数类型:")
    for call in test_calls_2:
        print(f"  {call}")
    
    result2 = transform_func_to_json(test_calls_2)
    print("转换结果:")
    for i, json_obj in enumerate(result2):
        print(f"  {i}: {json_obj}")
    
    # 测试案例3：包含位置参数
    test_calls_3 = [
        'function_with_args("hello", 42, True)',
        'mixed_args("world", name="test", value=100)'
    ]
    
    print(f"\n测试案例3 - 位置参数:")
    for call in test_calls_3:
        print(f"  {call}")
    
    result3 = transform_func_to_json(test_calls_3)
    print("转换结果:")
    for i, json_obj in enumerate(result3):
        print(f"  {i}: {json_obj}")
    
    # 测试案例4：错误输入处理
    test_calls_4 = [
        'valid_function(param=1)',
        'invalid syntax here',
        'another_valid(x="test")',
        ''
    ]
    
    print(f"\n测试案例4 - 错误输入处理:")
    for call in test_calls_4:
        print(f"  '{call}'")
    
    result4 = transform_func_to_json(test_calls_4)
    print("转换结果:")
    for i, json_obj in enumerate(result4):
        print(f"  {i}: {json_obj}")
    
    # 验证转换结果的正确性
    print(f"\n=== 验证转换结果 ===")
    expected_result_1 = [
        {"func_name": "get_user_stats", "params": {"username": "AI_enthusiast"}},
        {"func_name": "get_user_tweets", "params": {"username": "AI_enthusiast"}},
        {"func_name": "get_tweet", "params": {"tweet_id": 18}},
        {"func_name": "comment", "params": {"tweet_id": 18, "comment_content": "A very important point to consider."}}
    ]
    
    print(f"期望结果与实际结果是否匹配: {result1 == expected_result_1}")
    if result1 != expected_result_1:
        print("期望结果:")
        for i, expected in enumerate(expected_result_1):
            print(f"  {i}: {expected}")
        print("实际结果:")
        for i, actual in enumerate(result1):
            print(f"  {i}: {actual}")

if __name__ == "__main__":
    test_functions()
    test_config_comparison()
    test_complex_params()
    test_subsequence_functions()  # 修改后的测试
    test_check_execute_result()   # 修改后的测试
    test_transform_func_to_json()  # 添加新的测试
