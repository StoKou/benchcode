import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executerPool import ExecuterPool


def test_dsacm_with_executer_pool():
    """测试DSACM功能通过ExecuterPool"""
    
    print("=== 测试DSACM功能通过ExecuterPool ===")
    
    # 创建执行器池
    pool = ExecuterPool()
    
    # 基于DSACM数据的测试用例
    test_cases = [
        {
            "id": "dsacm_test_1",
            "description": "找第3大元素然后转换类型",
            "func_calls": [
                "find_kth_largest(nums=[5, 4, 3, 2, 1], k=3)",
                "convert_to_float_or_string(input_string='3')"
            ],
            "expected_result": "3"
        },
        {
            "id": "dsacm_test_2", 
            "description": "浮点数列表转整数列表并计数",
            "func_calls": [
                "to_integer_list(float_list=[1.1, 2.2, 3.3, 4.4])",
                "count_elements_in_object(obj=[1, 2, 3, 4])"
            ],
            "expected_result": "4"
        },
        {
            "id": "dsacm_test_3",
            "description": "扁平化嵌套列表",
            "func_calls": [
                "flatten_nested_list(nested_list=[1, [2, 3], [4, [5, 6]]])"
            ],
            "expected_result": "[1, 2, 3, 4, 5, 6]"
        },
        {
            "id": "dsacm_test_4",
            "description": "列表求和或平均值",
            "func_calls": [
                "sum_or_average(numbers=[1.0, 2.0, 3.0, 4.0])"
            ],
            "expected_result": "2.5"
        },
        {
            "id": "dsacm_test_5",
            "description": "字符串列表拼接",
            "func_calls": [
                "concatenate_with_commas(my_list=['apple', 'banana', 'cherry'])"
            ],
            "expected_result": "apple,banana,cherry"
        }
    ]
    
    # 初始配置（空配置）
    initial_config = {}
    
    print(f"准备执行 {len(test_cases)} 个测试用例...\n")
    
    for i, test_case in enumerate(test_cases):
        print(f"--- 测试用例 {i+1}: {test_case['description']} ---")
        
        try:
            # 添加执行器到池中
            pool.add_executer(
                id=test_case["id"],
                executer_name="Data Structure & Collection Management",
                initial_config=initial_config
            )
            print(f"✓ 成功创建执行器: {test_case['id']}")
            
            # 执行函数调用
            print(f"执行函数调用: {test_case['func_calls']}")
            results = pool.execute_func(test_case["id"], test_case["func_calls"])
            
            print("执行结果:")
            for j, (func_call, result) in enumerate(zip(test_case["func_calls"], results)):
                print(f"  {j+1}. {func_call} -> {result}")
            
            # 导出配置检查最后结果
            config = pool.export_config(test_case["id"])
            print(f"导出的配置: {json.dumps(config, ensure_ascii=False, indent=2)}")
            
            # 验证最后一个结果是否正确存储
            if "result" in config:
                last_result = config["result"]
                print(f"存储的最后结果: {last_result}")
                
                # 简单的结果验证
                if test_case["expected_result"] in str(last_result):
                    print("✓ 结果验证通过")
                else:
                    print(f"✗ 结果验证失败，期望包含: {test_case['expected_result']}, 实际: {last_result}")
            else:
                print("✗ 配置中未找到result字段")
                
        except Exception as e:
            print(f"✗ 测试用例执行失败: {e}")
        
        print()
    
    # 测试导出所有配置
    print("=== 导出所有执行器配置 ===")
    try:
        all_configs = pool.export_all_configs()
        print("所有执行器配置:")
        for exec_id, config in all_configs.items():
            print(f"\n执行器 {exec_id}:")
            print(json.dumps(config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"✗ 导出所有配置失败: {e}")
    
    # 清理：移除所有执行器
    print("\n=== 清理执行器 ===")
    for test_case in test_cases:
        if pool.remove_executer(test_case["id"]):
            print(f"✓ 成功移除执行器: {test_case['id']}")
        else:
            print(f"✗ 移除执行器失败: {test_case['id']}")
    
    print(f"清理后的执行器列表: {pool.list_executers()}")


def test_single_dsacm_operation():
    """测试单个DSACM操作"""
    
    print("\n=== 测试单个DSACM操作 ===")
    
    pool = ExecuterPool()
    
    try:
        # 创建一个执行器
        pool.add_executer(
            id="single_test",
            executer_name="Data Structure & Collection Management", 
            initial_config={}
        )
        
        # 执行单个函数调用
        func_calls = ["find_kth_largest(nums=[3, 2, 1, 5, 6, 4], k=2)"]
        results = pool.execute_func("single_test", func_calls)
        
        print(f"函数调用: {func_calls[0]}")
        print(f"执行结果: {results[0]}")
        
        # 检查配置
        config = pool.export_config("single_test")
        print(f"配置: {json.dumps(config, ensure_ascii=False, indent=2)}")
        
        # 清理
        pool.remove_executer("single_test")
        
    except Exception as e:
        print(f"✗ 单个操作测试失败: {e}")


if __name__ == "__main__":
    # 运行测试
    test_dsacm_with_executer_pool()
    test_single_dsacm_operation()
    
    print("\n=== 测试完成 ===")
