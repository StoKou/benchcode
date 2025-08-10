import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taskScheduler import TaskScheduler

def test_task_scheduler():
    """
    测试TaskScheduler功能
    """
    print("=== 开始测试TaskScheduler ===")
    
    # 创建TaskScheduler实例
    scheduler = TaskScheduler()
    
    # 测试数据示例1 - GorillaFileSystem
    data_example_filesystem1 = {
        "id": "file_0",
        "question": "Create a new folder named 'Archives'",
        "ground_truth": [
            "mkdir(dir_name='Archives')",
            "mv(source='notes.txt', destination='Archives')"
        ],
        "initial_config": {
            "GorillaFileSystem": {
                "root": {
                    "workspace": {
                        "type": "directory",
                        "contents": {
                            "notes.txt": {
                                "type": "file",
                                "content": "Line 1\nLine 2"
                            }
                        }
                    }
                }
            }
        },
        "involved_classes": ["GorillaFileSystem"],
        "final_config": {}
    }
    
    # 测试数据示例2 - GorillaFileSystem
    data_example_filesystem2 = {
        "id": "file_1", 
        "question": "List all files in current directory",
        "ground_truth": ["ls()"],
        "initial_config": {
            "GorillaFileSystem": {
                "root": {
                    "workspace": {
                        "type": "directory",
                        "contents": {}
                    }
                }
            }
        },
        "involved_classes": ["GorillaFileSystem"],
        "final_config": {}
    }
    
    # 测试数据示例3 - MessageAPI
    data_example_message = {
        "id": "msg_0",
        "question": "Send a message to John",
        "ground_truth": ["send_message(recipient='John', content='Hello')"],
        "initial_config": {"MessageAPI": {}},
        "involved_classes": ["MessageAPI"],
        "final_config": {}
    }
    
    # 测试数据示例4 - TwitterAPI
    data_example_twitter = {
        "id": "tweet_0",
        "question": "Post a tweet",
        "ground_truth": ["post_tweet(content='Hello Twitter!')"],
        "initial_config": {"TwitterAPI": {}},
        "involved_classes": ["TwitterAPI"],
        "final_config": {}
    }
    
    # 测试数据示例5 - MathAPI
    data_example_math = {
        "id": "math_0",
        "question": "Calculate the square root of 16",
        "ground_truth": ["sqrt(16)"],
        "initial_config": {"MathAPI": {}},
        "involved_classes": ["MathAPI"],
        "final_config": {}
    }
    
    # 测试数据示例6 - Data Structure & Collection Management
    data_example_dsacm = {
        "id": "dsacm_0",
        "question": "Create a list and add elements",
        "ground_truth": ["create_list()", "add_element(list_id, element)"],
        "initial_config": {},
        "involved_classes": ["Data Structure & Collection Management"],
        "final_config": {}
    }
    
    # 测试数据示例7 - String Manipulation
    data_example_string = {
        "id": "string_0",
        "question": "Convert string to uppercase",
        "ground_truth": ["to_upper(text='hello world')"],
        "initial_config": {},
        "involved_classes": ["String Manipulation"],
        "final_config": {}
    }
    
    # 测试数据示例8 - Numeric & Mathematical Operations
    data_example_namo = {
        "id": "namo_0",
        "question": "Calculate factorial of 5",
        "ground_truth": ["factorial(5)"],
        "initial_config": {},
        "involved_classes": ["Numeric & Mathematical Operations"],
        "final_config": {}
    }
    
    print("\n1. 测试添加不同类型的任务...")
    
    # 添加GorillaFileSystem任务
    try:
        scheduler.add_task("filesystem_tasks", data_example_filesystem1)
        scheduler.add_task("filesystem_tasks", data_example_filesystem2)
        print("✓ 成功添加文件系统任务")
    except Exception as e:
        print(f"✗ 添加文件系统任务失败: {e}")
    
    # 添加MessageAPI任务
    try:
        scheduler.add_task("message_tasks", data_example_message)
        print("✓ 成功添加消息API任务")
    except Exception as e:
        print(f"✗ 添加消息API任务失败: {e}")
    
    # 添加TwitterAPI任务
    try:
        scheduler.add_task("twitter_tasks", data_example_twitter)
        print("✓ 成功添加Twitter API任务")
    except Exception as e:
        print(f"✗ 添加Twitter API任务失败: {e}")
    
    # 添加MathAPI任务
    try:
        scheduler.add_task("math_tasks", data_example_math)
        print("✓ 成功添加数学API任务")
    except Exception as e:
        print(f"✗ 添加数学API任务失败: {e}")
    
    # 添加DSACM任务
    try:
        scheduler.add_task("dsacm_tasks", data_example_dsacm)
        print("✓ 成功添加数据结构管理任务")
    except Exception as e:
        print(f"✗ 添加数据结构管理任务失败: {e}")
    
    # 添加String Manipulation任务
    try:
        scheduler.add_task("string_tasks", data_example_string)
        print("✓ 成功添加字符串操作任务")
    except Exception as e:
        print(f"✗ 添加字符串操作任务失败: {e}")
    
    # 添加Numeric & Mathematical Operations任务
    try:
        scheduler.add_task("namo_tasks", data_example_namo)
        print("✓ 成功添加数值数学运算任务")
    except Exception as e:
        print(f"✗ 添加数值数学运算任务失败: {e}")
    
    print("\n2. 测试获取所有任务信息...")
    scheduler.get_info()
    
    print("\n3. 测试获取不同类型的任务...")
    
    # 获取文件系统任务
    try:
        task1 = scheduler.get_task("filesystem_tasks", 0)
        task2 = scheduler.get_task("filesystem_tasks", 1)
        print(f"✓ 成功获取文件系统任务: {task1['id']}, {task2['id']}")
    except Exception as e:
        print(f"✗ 获取文件系统任务失败: {e}")
    
    # 获取消息API任务
    try:
        msg_task = scheduler.get_task("message_tasks", 0)
        print(f"✓ 成功获取消息API任务: {msg_task['id']}")
    except Exception as e:
        print(f"✗ 获取消息API任务失败: {e}")
    
    # 获取Twitter API任务
    try:
        twitter_task = scheduler.get_task("twitter_tasks", 0)
        print(f"✓ 成功获取Twitter API任务: {twitter_task['id']}")
    except Exception as e:
        print(f"✗ 获取Twitter API任务失败: {e}")
    
    # 获取数学API任务
    try:
        math_task = scheduler.get_task("math_tasks", 0)
        print(f"✓ 成功获取数学API任务: {math_task['id']}")
    except Exception as e:
        print(f"✗ 获取数学API任务失败: {e}")
    
    # 获取数据结构管理任务
    try:
        dsacm_task = scheduler.get_task("dsacm_tasks", 0)
        print(f"✓ 成功获取数据结构管理任务: {dsacm_task['id']}")
    except Exception as e:
        print(f"✗ 获取数据结构管理任务失败: {e}")
    
    # 获取字符串操作任务
    try:
        string_task = scheduler.get_task("string_tasks", 0)
        print(f"✓ 成功获取字符串操作任务: {string_task['id']}")
    except Exception as e:
        print(f"✗ 获取字符串操作任务失败: {e}")
    
    # 获取数值数学运算任务
    try:
        namo_task = scheduler.get_task("namo_tasks", 0)
        print(f"✓ 成功获取数值数学运算任务: {namo_task['id']}")
    except Exception as e:
        print(f"✗ 获取数值数学运算任务失败: {e}")
    
    print("\n4. 测试添加更多任务到已有调度器...")
    
    # 向已存在的调度器添加更多任务
    data_example_math2 = {
        "id": "math_1",
        "question": "Calculate sine of 30 degrees",
        "ground_truth": ["sin(30)"],
        "initial_config": {"MathAPI": {}},
        "involved_classes": ["MathAPI"],
        "final_config": {}
    }
    
    try:
        scheduler.add_task("math_tasks", data_example_math2)
        print("✓ 成功向已有数学任务调度器添加新任务")
    except Exception as e:
        print(f"✗ 向已有调度器添加任务失败: {e}")
    
    print("\n5. 测试错误情况...")
    
    # 测试获取不存在的任务ID
    try:
        scheduler.get_task("nonexistent", 0)
        print("✗ 应该抛出异常但没有")
    except ValueError as e:
        print(f"✓ 正确处理不存在的ID: {e}")
    
    # 测试获取超出范围的索引
    try:
        scheduler.get_task("math_tasks", 10)
        print("✗ 应该抛出异常但没有")
    except IndexError as e:
        print(f"✓ 正确处理超出范围的索引: {e}")
    
    # 测试添加不同class_type到相同ID
    data_example_conflict = {
        "id": "conflict_test",
        "question": "Test different class",
        "ground_truth": [],
        "initial_config": {},
        "involved_classes": ["MessageAPI"],
        "final_config": {}
    }
    
    try:
        scheduler.add_task("math_tasks", data_example_conflict)  # 尝试向math_tasks添加MessageAPI类型
        print("✗ 应该抛出异常但没有")
    except ValueError as e:
        print(f"✓ 正确处理不同class_type冲突: {e}")
    
    # 测试不支持的调度器类型
    data_example_unsupported = {
        "id": "unsupported_test",
        "question": "Test unsupported class",
        "ground_truth": [],
        "initial_config": {},
        "involved_classes": ["UnsupportedClass"],
        "final_config": {}
    }
    
    try:
        scheduler.add_task("unsupported_tasks", data_example_unsupported)
        print("✗ 应该抛出异常但没有")
    except ValueError as e:
        print(f"✓ 正确处理不支持的调度器类型: {e}")
    
    # 测试involved_classes长度不为1的情况
    data_example_multiple_classes = {
        "id": "multiple_test",
        "question": "Test multiple classes",
        "ground_truth": [],
        "initial_config": {},
        "involved_classes": ["GorillaFileSystem", "MessageAPI"],
        "final_config": {}
    }
    
    try:
        scheduler.add_task("multiple_tasks", data_example_multiple_classes)
        print("✗ 应该抛出异常但没有")
    except AssertionError as e:
        print(f"✓ 正确处理多个involved_classes: {e}")
    
    print("\n6. 最终状态检查...")
    scheduler.get_info()
    
    print("\n=== 测试完成 ===")

def test_additional_scheduler_types():
    """
    测试额外的调度器类型
    """
    print("\n=== 测试额外调度器类型 ===")
    
    scheduler = TaskScheduler()
    
    # 测试所有剩余的调度器类型
    test_cases = [
        {
            "id": "ticket_tasks",
            "data": {
                "id": "ticket_0",
                "question": "Book a flight ticket",
                "ground_truth": ["book_ticket(type='flight', destination='Tokyo')"],
                "involved_classes": ["TicketAPI"],
                "initial_config": {},
                "final_config": {}
            }
        },
        {
            "id": "trading_tasks", 
            "data": {
                "id": "trade_0",
                "question": "Buy 100 shares of AAPL",
                "ground_truth": ["buy_stock(symbol='AAPL', quantity=100)"],
                "involved_classes": ["TradingBot"],
                "initial_config": {},
                "final_config": {}
            }
        },
        {
            "id": "travel_tasks",
            "data": {
                "id": "travel_0", 
                "question": "Book a hotel room",
                "ground_truth": ["book_hotel(city='Paris', nights=3)"],
                "involved_classes": ["TravelAPI"],
                "initial_config": {},
                "final_config": {}
            }
        },
        {
            "id": "vehicle_tasks",
            "data": {
                "id": "vehicle_0",
                "question": "Start the car engine",
                "ground_truth": ["start_engine()"],
                "involved_classes": ["VehicleControlAPI"], 
                "initial_config": {},
                "final_config": {}
            }
        },
        {
            "id": "conversion_tasks",
            "data": {
                "id": "convert_0",
                "question": "Convert JSON to XML",
                "ground_truth": ["json_to_xml(data)"],
                "involved_classes": ["Type & Format Conversion"],
                "initial_config": {},
                "final_config": {}
            }
        },
        {
            "id": "generation_tasks",
            "data": {
                "id": "gen_0",
                "question": "Generate a random password",
                "ground_truth": ["generate_password(length=12)"],
                "involved_classes": ["Generation & Creation"],
                "initial_config": {},
                "final_config": {}
            }
        }
    ]
    
    for test_case in test_cases:
        try:
            scheduler.add_task(test_case["id"], test_case["data"])
            print(f"✓ 成功添加 {test_case['data']['involved_classes'][0]} 任务")
        except Exception as e:
            print(f"✗ 添加 {test_case['data']['involved_classes'][0]} 任务失败: {e}")
    
    print("\n额外调度器类型测试结果:")
    scheduler.get_info()
    
    print("\n=== 额外调度器类型测试完成 ===")

if __name__ == "__main__":
    test_task_scheduler()
    test_additional_scheduler_types()
