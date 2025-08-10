# -*- coding: utf-8 -*-
# 测试nestful随机函数执行器
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executerPool import ExecuterPool


def test_DCACM_random():
    """测试数据结构和集合管理中的随机函数一致性"""
    
    # 测试函数调用列表 - 多次调用随机函数
    ground_truth = [
        # group_random_subsets 多次调用测试
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        
        # simulate_coin_toss 多次调用测试
        "simulate_coin_toss(5)",
        "simulate_coin_toss(5)",
        "simulate_coin_toss(5)",
        "simulate_coin_toss(5)",
        "simulate_coin_toss(5)",
        
        # coin_toss_experiment 多次调用测试
        "coin_toss_experiment(8)",
        "coin_toss_experiment(8)",
        "coin_toss_experiment(8)",
        "coin_toss_experiment(8)",
        "coin_toss_experiment(8)",
        
        # generate_char 多次调用测试 - 无参数，从内置字符列表生成
        "generate_char()",
        "generate_char()",
        "generate_char()",
        "generate_char()",
        "generate_char()",
        
        # 不同参数的随机函数测试
        "group_random_subsets([1, 2, 3, 4, 5, 6, 7, 8], 3)",
        "simulate_coin_toss(10)",
        "coin_toss_experiment(12)",
        "generate_char()",
        
        # 边界情况测试
        "group_random_subsets([], 1)",
        "group_random_subsets([1], 0)",
        "simulate_coin_toss(0)",
        "simulate_coin_toss(1)",
        "coin_toss_experiment(0)",
        "generate_char()"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_dcacm_random_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Data Structure & Collection Management",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    print("随机函数多次调用结果对比:")
    print("="*60)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    # 检查随机函数的一致性
    print("\n一致性检查:")
    print("-"*60)
    
    # 检查 group_random_subsets 一致性
    group_results = results[0:5]
    all_same = all(r == group_results[0] for r in group_results)
    print(f"group_random_subsets 一致性: {all_same}")
    if group_results[0] and not all_same:
        print(f"  首次结果: {group_results[0]}")
        print(f"  其他结果: {group_results[1:]}")
    
    # 检查 simulate_coin_toss 一致性
    coin_results = results[5:10]
    all_same = all(r == coin_results[0] for r in coin_results)
    print(f"simulate_coin_toss 一致性: {all_same}")
    if coin_results[0] and not all_same:
        print(f"  首次结果: {coin_results[0]}")
        print(f"  其他结果: {coin_results[1:]}")
    
    # 检查 coin_toss_experiment 一致性
    experiment_results = results[10:15]
    all_same = all(r == experiment_results[0] for r in experiment_results)
    print(f"coin_toss_experiment 一致性: {all_same}")
    if experiment_results[0] and not all_same:
        print(f"  首次结果: {experiment_results[0]}")
        print(f"  其他结果: {experiment_results[1:]}")
    
    # 检查 generate_char 一致性
    char_results = results[15:20]
    all_same = all(r == char_results[0] for r in char_results)
    print(f"generate_char 一致性: {all_same}")
    if char_results[0] and not all_same:
        print(f"  首次结果: {char_results[0]}")
        print(f"  其他结果: {char_results[1:]}")
    
    # 统计结果
    print("\n统计信息:")
    print("-"*60)
    consistent_functions = sum([
        all(r == group_results[0] for r in group_results),
        all(r == coin_results[0] for r in coin_results),
        all(r == experiment_results[0] for r in experiment_results),
        all(r == char_results[0] for r in char_results)
    ])
    print(f"一致的随机函数数量: {consistent_functions}/4")
    
    pool.remove_executer(executer_id)


def test_GAC_random():
    """测试生成和创建模块中的随机函数一致性"""
    
    # 测试函数调用列表 - 多次调用随机函数
    ground_truth = [
        # generate_random_index 多次调用测试
        "generate_random_index([1, 2, 3, 4, 5])",
        "generate_random_index([1, 2, 3, 4, 5])",
        "generate_random_index([1, 2, 3, 4, 5])",
        "generate_random_index([1, 2, 3, 4, 5])",
        "generate_random_index([1, 2, 3, 4, 5])",
        
        # generate_pair_of_numbers 多次调用测试
        "generate_pair_of_numbers()",
        "generate_pair_of_numbers()",
        "generate_pair_of_numbers()",
        "generate_pair_of_numbers()",
        "generate_pair_of_numbers()",
        
        # generate_random_phrase 多次调用测试
        "generate_random_phrase()",
        "generate_random_phrase()",
        "generate_random_phrase()",
        "generate_random_phrase()",
        "generate_random_phrase()",
        
        # generate_random_integer 多次调用测试
        "generate_random_integer(100)",
        "generate_random_integer(100)",
        "generate_random_integer(100)",
        "generate_random_integer(100)",
        "generate_random_integer(100)",
        
        # generate_colors 多次调用测试
        "generate_colors(5)",
        "generate_colors(5)",
        "generate_colors(5)",
        "generate_colors(5)",
        "generate_colors(5)",
        
        # generate_captcha 多次调用测试
        "generate_captcha()",
        "generate_captcha()",
        "generate_captcha()",
        "generate_captcha()",
        "generate_captcha()",
        
        # generate_passwords 多次调用测试
        "generate_passwords(8, 3)",
        "generate_passwords(8, 3)",
        "generate_passwords(8, 3)",
        "generate_passwords(8, 3)",
        "generate_passwords(8, 3)",
        
        # generate_random_features 多次调用测试
        "generate_random_features({'color': ['red', 'blue', 'green'], 'size': ['small', 'medium', 'large']})",
        "generate_random_features({'color': ['red', 'blue', 'green'], 'size': ['small', 'medium', 'large']})",
        "generate_random_features({'color': ['red', 'blue', 'green'], 'size': ['small', 'medium', 'large']})",
        "generate_random_features({'color': ['red', 'blue', 'green'], 'size': ['small', 'medium', 'large']})",
        "generate_random_features({'color': ['red', 'blue', 'green'], 'size': ['small', 'medium', 'large']})",
        
        # generate_six_digit_id 多次调用测试
        "generate_six_digit_id()",
        "generate_six_digit_id()",
        "generate_six_digit_id()",
        "generate_six_digit_id()",
        "generate_six_digit_id()"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_gac_random_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Generation & Creation",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    print("随机函数多次调用结果对比:")
    print("="*60)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    # 检查随机函数的一致性
    print("\n一致性检查:")
    print("-"*60)
    
    # 检查各个函数组的一致性
    function_groups = [
        ("generate_random_index", results[0:5]),
        ("generate_pair_of_numbers", results[5:10]),
        ("generate_random_phrase", results[10:15]),
        ("generate_random_integer", results[15:20]),
        ("generate_colors", results[20:25]),
        ("generate_captcha", results[25:30]),
        ("generate_passwords", results[30:35]),
        ("generate_random_features", results[35:40]),
        ("generate_six_digit_id", results[40:45])
    ]
    
    consistent_count = 0
    for func_name, func_results in function_groups:
        all_same = all(r == func_results[0] for r in func_results)
        print(f"{func_name} 一致性: {all_same}")
        if func_results[0] and not all_same:
            print(f"  首次结果: {func_results[0]}")
            print(f"  其他结果: {func_results[1:]}")
        if all_same:
            consistent_count += 1
    
    # 统计结果
    print("\n统计信息:")
    print("-"*60)
    print(f"一致的随机函数数量: {consistent_count}/{len(function_groups)}")
    
    pool.remove_executer(executer_id)


def test_NAMO_random():
    """测试数值和数学运算模块中的随机函数一致性"""
    
    # 测试函数调用列表 - 多次调用随机函数
    ground_truth = [
        # random_floats 多次调用测试 - 相同参数
        "random_floats(5, 0.0, 1.0)",
        "random_floats(5, 0.0, 1.0)",
        "random_floats(5, 0.0, 1.0)",
        "random_floats(5, 0.0, 1.0)",
        "random_floats(5, 0.0, 1.0)",
        
        # random_floats 多次调用测试 - 不同参数1
        "random_floats(3, 1.0, 10.0)",
        "random_floats(3, 1.0, 10.0)",
        "random_floats(3, 1.0, 10.0)",
        "random_floats(3, 1.0, 10.0)",
        "random_floats(3, 1.0, 10.0)",
        
        # random_floats 多次调用测试 - 不同参数2
        "random_floats(4, -5.0, 5.0)",
        "random_floats(4, -5.0, 5.0)",
        "random_floats(4, -5.0, 5.0)",
        "random_floats(4, -5.0, 5.0)",
        "random_floats(4, -5.0, 5.0)",
        
        # 边界情况测试
        "random_floats(1, 0.0, 1.0)",
        "random_floats(1, 0.0, 1.0)",
        "random_floats(2, 100.0, 200.0)",
        "random_floats(2, 100.0, 200.0)",
        "random_floats(0, 0.0, 1.0)"  # 边界情况：生成0个随机数
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_namo_random_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Numeric & Mathematical Operations",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    print("随机函数多次调用结果对比:")
    print("="*60)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    # 检查随机函数的一致性
    print("\n一致性检查:")
    print("-"*60)
    
    # 检查各个函数组的一致性
    function_groups = [
        ("random_floats(5, 0.0, 1.0)", results[0:5]),
        ("random_floats(3, 1.0, 10.0)", results[5:10]),
        ("random_floats(4, -5.0, 5.0)", results[10:15]),
        ("random_floats(1, 0.0, 1.0)", results[15:17]),
        ("random_floats(2, 100.0, 200.0)", results[17:19])
    ]
    
    consistent_count = 0
    for func_name, func_results in function_groups:
        all_same = all(r == func_results[0] for r in func_results)
        print(f"{func_name} 一致性: {all_same}")
        if func_results[0] and not all_same:
            print(f"  首次结果: {func_results[0]}")
            print(f"  其他结果: {func_results[1:]}")
        if all_same:
            consistent_count += 1
    
    # 检查边界情况
    print(f"\n边界情况检查:")
    print(f"random_floats(0, 0.0, 1.0) 结果: {results[-1]}")
    
    # 统计结果
    print("\n统计信息:")
    print("-"*60)
    print(f"一致的随机函数数量: {consistent_count}/{len(function_groups)}")
    
    pool.remove_executer(executer_id)


def test_SM_random():
    """测试字符串操作模块中的随机函数一致性"""
    
    # 测试函数调用列表 - 多次调用随机函数
    ground_truth = [
        # generate_random_unique_string 多次调用测试
        "generate_random_unique_string()",
        "generate_random_unique_string()",
        "generate_random_unique_string()",
        "generate_random_unique_string()",
        "generate_random_unique_string()",
        
        # generate_random_string_of_length 多次调用测试 - 相同长度
        "generate_random_string_of_length(8)",
        "generate_random_string_of_length(8)",
        "generate_random_string_of_length(8)",
        "generate_random_string_of_length(8)",
        "generate_random_string_of_length(8)",
        
        # generate_random_string_of_length 多次调用测试 - 不同长度
        "generate_random_string_of_length(5)",
        "generate_random_string_of_length(5)",
        "generate_random_string_of_length(10)",
        "generate_random_string_of_length(10)",
        "generate_random_string_of_length(12)",
        
        # random_string 多次调用测试 - 默认字符集
        "random_string(6)",
        "random_string(6)",
        "random_string(6)",
        "random_string(6)",
        "random_string(6)",
        
        # random_string 多次调用测试 - 自定义字符集
        "random_string(4, 'abcde')",
        "random_string(4, 'abcde')",
        "random_string(4, 'abcde')",
        "random_string(4, 'abcde')",
        "random_string(4, 'abcde')",
        
        # random_alphanumeric_string 多次调用测试
        "random_alphanumeric_string(7)",
        "random_alphanumeric_string(7)",
        "random_alphanumeric_string(7)",
        "random_alphanumeric_string(7)",
        "random_alphanumeric_string(7)",
        
        # 边界情况测试
        "generate_random_string_of_length(1)",
        "generate_random_string_of_length(1)",
        "random_string(0)",
        "random_alphanumeric_string(0)"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_sm_random_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="String Manipulation",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    print("随机函数多次调用结果对比:")
    print("="*60)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    # 检查随机函数的一致性
    print("\n一致性检查:")
    print("-"*60)
    
    # 检查各个函数组的一致性
    function_groups = [
        ("generate_random_unique_string", results[0:5]),
        ("generate_random_string_of_length(8)", results[5:10]),
        ("generate_random_string_of_length(5)", results[10:12]),
        ("generate_random_string_of_length(10)", results[12:14]),
        ("random_string(6)", results[15:20]),
        ("random_string(4, 'abcde')", results[20:25]),
        ("random_alphanumeric_string(7)", results[25:30]),
        ("generate_random_string_of_length(1)", results[30:32])
    ]
    
    consistent_count = 0
    for func_name, func_results in function_groups:
        all_same = all(r == func_results[0] for r in func_results)
        print(f"{func_name} 一致性: {all_same}")
        if func_results[0] and not all_same:
            print(f"  首次结果: {func_results[0]}")
            print(f"  其他结果: {func_results[1:]}")
        if all_same:
            consistent_count += 1
    
    # 检查边界情况
    print(f"\n边界情况检查:")
    print(f"random_string(0) 结果: '{results[-2]}'")
    print(f"random_alphanumeric_string(0) 结果: '{results[-1]}'")
    
    # 统计结果
    print("\n统计信息:")
    print("-"*60)
    print(f"一致的随机函数数量: {consistent_count}/{len(function_groups)}")
    
    pool.remove_executer(executer_id)


def test_TAFC_random():
    """测试类型和格式转换模块中的随机函数一致性"""
    
    # 测试函数调用列表 - 多次调用随机函数
    ground_truth = [
        # construct_service_name 多次调用测试
        "construct_service_name('web-cluster', 'user-service')",
        "construct_service_name('web-cluster', 'user-service')",
        "construct_service_name('web-cluster', 'user-service')",
        "construct_service_name('web-cluster', 'user-service')",
        "construct_service_name('web-cluster', 'user-service')",
        
        # construct_service_name 不同参数测试
        "construct_service_name('api-cluster', 'auth-service')",
        "construct_service_name('api-cluster', 'auth-service')",
        "construct_service_name('api-cluster', 'auth-service')",
        "construct_service_name('api-cluster', 'auth-service')",
        "construct_service_name('api-cluster', 'auth-service')",
        
        # generate_char 多次调用测试
        "generate_char()",
        "generate_char()",
        "generate_char()",
        "generate_char()",
        "generate_char()",
        
        # die_roll 多次调用测试
        "die_roll()",
        "die_roll()",
        "die_roll()",
        "die_roll()",
        "die_roll()",
        
        # 更多参数组合测试
        "construct_service_name('db-cluster', 'mysql')",
        "construct_service_name('cache-cluster', 'redis')",
        "construct_service_name('', 'test')",
        "generate_char()",
        "die_roll()"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_tafc_random_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Type & Format Conversion",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    print("随机函数多次调用结果对比:")
    print("="*60)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    # 检查随机函数的一致性
    print("\n一致性检查:")
    print("-"*60)
    
    # 检查各个函数组的一致性
    function_groups = [
        ("construct_service_name('web-cluster', 'user-service')", results[0:5]),
        ("construct_service_name('api-cluster', 'auth-service')", results[5:10]),
        ("generate_char()", results[10:15]),
        ("die_roll()", results[15:20])
    ]
    
    consistent_count = 0
    for func_name, func_results in function_groups:
        all_same = all(r == func_results[0] for r in func_results)
        print(f"{func_name} 一致性: {all_same}")
        if func_results[0] and not all_same:
            print(f"  首次结果: {func_results[0]}")
            print(f"  其他结果: {func_results[1:]}")
        if all_same:
            consistent_count += 1
    
    # 检查不同参数的结果
    print(f"\n不同参数结果验证:")
    print(f"construct_service_name('db-cluster', 'mysql'): {results[20]}")
    print(f"construct_service_name('cache-cluster', 'redis'): {results[21]}")
    print(f"construct_service_name('', 'test'): {results[22]}")
    print(f"额外的 generate_char(): {results[23]}")
    print(f"额外的 die_roll(): {results[24]}")
    
    # 统计结果
    print("\n统计信息:")
    print("-"*60)
    print(f"一致的随机函数数量: {consistent_count}/{len(function_groups)}")
    
    pool.remove_executer(executer_id)


if __name__ == "__main__":
    print("开始执行随机函数一致性测试...")
    test_DCACM_random()
    print("\n" + "="*60)
    print("开始执行生成和创建模块随机函数一致性测试...")
    test_GAC_random()
    print("\n" + "="*60)
    print("开始执行数值和数学运算模块随机函数一致性测试...")
    test_NAMO_random()
    print("\n" + "="*60)
    print("开始执行字符串操作模块随机函数一致性测试...")
    test_SM_random()
    print("\n" + "="*60)
    print("开始执行类型和格式转换模块随机函数一致性测试...")
    test_TAFC_random()
    print("\n测试完成!")
