import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executerPool import ExecuterPool


def test_GorillaFileSystem():
    """测试GorillaFileSystem功能"""
    
    print("=== 测试GorillaFileSystem功能 ===")
    
    # 使用提供的初始配置
    initial_config = {
        "root": {
            "scientific_data": {
                "type": "directory",
                "contents": {
                    "experiment_log.txt": {
                        "type": "file",
                        "content": "Observation 1: Normal Observation 2: Anomaly detected Observation 3: Normal Observation 4: Anomaly detected "
                    },
                    "previous_study_log.txt": {
                        "type": "file",
                        "content": "Observation A: Normal Observation B: Normal Observation C: Anomaly detected"
                    }
                }
            }
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "sort(file_name='experiment_log.txt')",
        "echo(content='Observation 1: Normal\\nObservation 2: Anomaly detected\\nObservation 3: Normal\\nObservation 4: Anomaly detected', file_name='sorted_log.txt')",
        "wc(file_name='sorted_log.txt', mode='l')"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_fs_001"
    
    print("1. 通过ExecuterPool初始化GorillaFileSystem执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="GorillaFileSystem",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始文件系统状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终文件系统状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        scientific_data = final_config.get('root', {}).get('scientific_data', {}).get('contents', {})
        
        # 检查是否创建了sorted_log.txt文件
        if 'sorted_log.txt' in scientific_data:
            print("   ✓ sorted_log.txt文件创建成功")
            sorted_content = scientific_data['sorted_log.txt'].get('content', '')
            print(f"   sorted_log.txt内容: {sorted_content}")
        else:
            print("   ✗ sorted_log.txt文件未创建")
        
        # 检查原始文件是否还存在
        if 'experiment_log.txt' in scientific_data:
            print("   ✓ 原始experiment_log.txt文件保持存在")
            original_content = scientific_data['experiment_log.txt'].get('content', '')
            print(f"   experiment_log.txt内容: {original_content}")
        else:
            print("   ✗ 原始experiment_log.txt文件丢失")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试导出所有配置功能...")
    try:
        all_configs = pool.export_all_configs()
        print("   所有执行器配置:")
        for exec_id, config_info in all_configs.items():
            print(f"   执行器 {exec_id}:")
            if "error" in config_info.get("final_config", {}):
                print(f"   错误: {config_info['final_config']['error']}")
            else:
                print(f"   配置 ID: {config_info['id']}")
                # 只显示配置的一部分以避免输出过长
                config_str = json.dumps(config_info["final_config"], ensure_ascii=False, indent=2)
                if len(config_str) > 500:
                    print(f"   配置内容: {config_str[:500]}...")
                else:
                    print(f"   配置内容: {config_str}")
                    
    except Exception as e:
        print(f"   ✗ 导出所有配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== 测试完成 ===")


def test_MessageAPI():
    """测试MessageAPI功能"""
    
    print("=== 测试MessageAPI功能 ===")
    
    # 使用提供的初始配置
    initial_config = {
        "generated_ids": [],
        "user_count": 4,
        "user_map": {
            "Alice": "USR001",
            "Bob": "USR002",
            "Catherine": "USR003",
            "Daniel": "USR004"
        },
        "inbox": [
            {
                "USR003": "I'll be out of office next week."
            }
        ],
        "message_count": 1,
        "current_user": "USR001"
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "get_user_id(user='Bob')",
        "add_contact(user_name='Grace')",
        "send_message(receiver_id='USR005',message='Please get in touch with Bob, his user ID is USR002')"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_msg_001"
    
    print("1. 通过ExecuterPool初始化MessageAPI执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="MessageAPI",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始MessageAPI状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终MessageAPI状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        user_map = final_config.get('user_map', {})
        inbox = final_config.get('inbox', [])
        
        # 检查是否成功添加了Grace用户
        if 'Grace' in user_map:
            grace_id = user_map['Grace']
            print(f"   ✓ 成功添加用户Grace，用户ID: {grace_id}")
        else:
            print("   ✗ 未成功添加用户Grace")
        
        # 检查是否成功发送了消息
        grace_messages = [msg for msg in inbox if 'USR005' in msg]
        if grace_messages:
            print(f"   ✓ 成功发送消息给Grace: {grace_messages[-1]['USR005']}")
        else:
            print("   ✗ 未成功发送消息给Grace")
        
        # 检查消息数量是否正确增加
        message_count = final_config.get('message_count', 0)
        print(f"   消息总数: {message_count}")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他MessageAPI功能...")
    try:
        # 测试查看已发送消息
        additional_tests = [
            "view_messages_sent()",
            "search_messages(keyword='Bob')",
            "get_message_stats()"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== MessageAPI测试完成 ===")


def test_PostingAPI():
    """测试PostingAPI功能"""
    
    print("=== 测试PostingAPI功能 ===")
    
    # 使用提供的数据样例初始配置
    initial_config = {
        "TwitterAPI": {
            "username": "data_wiz",
            "password": "password123",
            "authenticated": True,
            "tweets": {
                "0": {
                    "id": 0,
                    "username": "data_wiz",
                    "content": "Just launched a new data visualization project! Check it out.",
                    "tags": ["#DataViz", "#BigData"],
                    "mentions": ["@analytics_guru"]
                }
            },
            "comments": {},
            "retweets": {},
            "following_list": ["tech_feed", "data_daily"],
            "tweet_counter": 1
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "follow_user(username_to_follow='analytics_guru')",
        "get_user_stats(username='analytics_guru')",
        "unfollow_user(username_to_unfollow='tech_feed')",
        "list_all_following()"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_posting_001"
    
    print("1. 通过ExecuterPool初始化PostingAPI执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="PostingAPI",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始PostingAPI状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终PostingAPI状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        following_list = final_config.get('following_list', [])
        
        # 检查是否成功关注了analytics_guru
        if 'analytics_guru' in following_list:
            print("   ✓ 成功关注analytics_guru")
        else:
            print("   ✗ 未成功关注analytics_guru")
        
        # 检查是否成功取消关注tech_feed
        if 'tech_feed' not in following_list:
            print("   ✓ 成功取消关注tech_feed")
        else:
            print("   ✗ 未成功取消关注tech_feed")
        
        # 检查data_daily是否还在关注列表中
        if 'data_daily' in following_list:
            print("   ✓ data_daily仍在关注列表中")
        else:
            print("   ✗ data_daily从关注列表中丢失")
        
        print(f"   当前关注列表: {following_list}")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他PostingAPI功能...")
    try:
        # 测试发推文和搜索功能
        additional_tests = [
            "post_tweet(content='测试推文', tags=['#测试'], mentions=['@friend'])",
            "search_tweets(keyword='data')",
            "get_tweet(tweet_id=0)"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== PostingAPI测试完成 ===")


def test_TicketAPI():
    """测试TicketAPI功能"""
    
    print("=== 测试TicketAPI功能 ===")
    
    # 使用提供的数据样例初始配置
    initial_config = {
        "TicketAPI": {
            "ticket_queue": [
                {
                    "id": 9,
                    "subject": "UI Glitch",
                    "created_by": "JaneDoe",
                    "status": "Open",
                    "description": "Button is misplaced on the dashboard.",
                    "created_at": "2023-09-28"
                }
            ],
            "ticket_counter": 10,
            "current_user": "John",
            "system_status": "All systems operational."
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "create_ticket(title='API Connection Error', description='The primary trading API is unresponsive', priority=5)",
        "get_ticket(ticket_id=10)",
        "close_ticket(ticket_id=10)"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_ticket_001"
    
    print("1. 通过ExecuterPool初始化TicketAPI执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="TicketAPI",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始TicketAPI状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终TicketAPI状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        ticket_queue = final_config.get('ticket_queue', [])
        ticket_counter = final_config.get('ticket_counter', 0)
        
        # 检查是否成功创建了新的工单
        new_ticket = None
        for ticket in ticket_queue:
            if ticket.get('id') == 10:
                new_ticket = ticket
                break
        
        if new_ticket:
            print("   ✓ 成功创建工单ID 10")
            print(f"   工单标题: {new_ticket.get('title', 'N/A')}")
            print(f"   工单状态: {new_ticket.get('status', 'N/A')}")
            print(f"   工单优先级: {new_ticket.get('priority', 'N/A')}")
            
            # 检查工单是否已关闭
            if new_ticket.get('status') == 'Closed':
                print("   ✓ 工单已成功关闭")
            else:
                print("   ✗ 工单未关闭")
        else:
            print("   ✗ 未找到工单ID 10")
        
        # 检查工单计数器是否正确递增
        if ticket_counter == 11:
            print("   ✓ 工单计数器正确递增到11")
        else:
            print(f"   ✗ 工单计数器异常: {ticket_counter}")
        
        # 检查原有工单是否还存在
        original_ticket = None
        for ticket in ticket_queue:
            if ticket.get('id') == 9:
                original_ticket = ticket
                break
        
        if original_ticket:
            print("   ✓ 原有工单ID 9仍然存在")
        else:
            print("   ✗ 原有工单ID 9丢失")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他TicketAPI功能...")
    try:
        # 测试其他工单管理功能
        additional_tests = [
            "get_user_tickets()",
            "create_ticket(title='测试工单', description='这是一个测试工单', priority=3)",
            "edit_ticket(ticket_id=11, updates={'status': 'In Progress'})",
            "resolve_ticket(ticket_id=11, resolution='问题已解决')"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== TicketAPI测试完成 ===")


def test_TradingBot():
    """测试TradingBot功能"""
    
    print("=== 测试TradingBot功能 ===")
    
    # 使用提供的数据样例初始配置
    initial_config = {
        "TradingBot": {
            "orders": {
                "12345": {
                    "symbol": "AAPL",
                    "price": 210.65,
                    "num_shares": 10,
                    "status": "Completed"
                }
            },
            "account_info": {
                "account_id": 12345,
                "balance": 10000.0,
                "binding_card": 1974202140965533
            },
            "authenticated": True,
            "market_status": "Open",
            "order_counter": 12446,
            "stocks": {
                "TSLA": {
                    "price": 667.92,
                    "percent_change": -0.12,
                    "volume": 1.654,
                    "MA(5)": 671.15,
                    "MA(20)": 668.2
                }
            },
            "watch_list": [],
            "transaction_history": []
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "place_order(order_type='Sell', symbol='TSLA', price=670.0, amount=15)",
        "get_order_details(order_id=12446)"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_trading_001"
    
    print("1. 通过ExecuterPool初始化TradingBot执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="TradingBot",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始TradingBot状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终TradingBot状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        orders = final_config.get('orders', {})
        order_counter = final_config.get('order_counter', 0)
        
        # 检查是否成功创建了新的订单
        new_order = None
        for order_id, order in orders.items():
            if order.get('id') == 12446:
                new_order = order
                break
        
        if new_order:
            print("   ✓ 成功创建订单ID 12446")
            print(f"   订单类型: {new_order.get('order_type', 'N/A')}")
            print(f"   股票代码: {new_order.get('symbol', 'N/A')}")
            print(f"   订单价格: {new_order.get('price', 'N/A')}")
            print(f"   订单数量: {new_order.get('amount', 'N/A')}")
            print(f"   订单状态: {new_order.get('status', 'N/A')}")
            
            # 验证订单详情
            if (new_order.get('order_type') == 'Sell' and 
                new_order.get('symbol') == 'TSLA' and 
                new_order.get('price') == 670.0 and 
                new_order.get('amount') == 15):
                print("   ✓ 订单详情正确")
            else:
                print("   ✗ 订单详情不匹配")
        else:
            print("   ✗ 未找到订单ID 12446")
        
        # 检查订单计数器是否正确递增
        if order_counter == 12447:
            print("   ✓ 订单计数器正确递增到12447")
        else:
            print(f"   ✗ 订单计数器异常: {order_counter}")
        
        # 检查原有订单是否还存在
        original_order = None
        for order_id, order in orders.items():
            if str(order_id) == "12345":
                original_order = order
                break
        
        if original_order:
            print("   ✓ 原有订单ID 12345仍然存在")
        else:
            print("   ✗ 原有订单ID 12345丢失")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他TradingBot功能...")
    try:
        # 测试其他交易功能
        additional_tests = [
            "get_account_info()",
            "get_stock_info(symbol='TSLA')",
            "add_to_watchlist(stock='TSLA')",
            "get_watchlist()",
            "fund_account(amount=1000.0)"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== TradingBot测试完成 ===")


def test_TravelAPI():
    """测试TravelAPI功能"""
    
    print("=== 测试TravelAPI功能 ===")
    
    # 使用提供的数据样例初始配置
    initial_config = {
        "TravelAPI": {
            "credit_card_list": {
                "main_card": {
                    "card_number": "378282246310005",
                    "expiry_date": "10/28",
                    "cvv": "4102",
                    "cardholder_name": "Lucas Sinclair",
                    "balance": 4500.0
                },
                "backup_card": {
                    "card_number": "4111222233335555",
                    "expiry_date": "01/29",
                    "cvv": "555",
                    "cardholder_name": "Lucas Sinclair",
                    "balance": 5000.0
                }
            },
            "booking_record": {},
            "access_token": "pqr789",
            "token_type": "Bearer",
            "token_expires_in": 1800,
            "token_scope": "read_write",
            "user_first_name": "Lucas",
            "user_last_name": "Sinclair",
            "budget_limit": 2000.0
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "book_flight(access_token='pqr789', card_id='main_card', travel_date='2024-12-25', travel_from='SFO', travel_to='CIA', travel_class='economy')",
        "get_credit_card_balance(access_token='pqr789', card_id='main_card')"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_travel_001"
    
    print("1. 通过ExecuterPool初始化TravelAPI执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="TravelAPI",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始TravelAPI状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终TravelAPI状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        credit_card_list = final_config.get('credit_card_list', {})
        booking_record = final_config.get('booking_record', {})
        
        # 检查main_card的余额是否减少
        main_card = credit_card_list.get('main_card', {})
        main_card_balance = main_card.get('balance', 0)
        initial_balance = 4500.0
        
        if main_card_balance < initial_balance:
            cost_deducted = initial_balance - main_card_balance
            print(f"   ✓ 主卡余额已减少: {initial_balance} -> {main_card_balance} (扣除: {cost_deducted})")
        else:
            print(f"   ✗ 主卡余额未减少: {main_card_balance}")
        
        # 检查是否创建了航班预订记录
        if booking_record:
            booking_ids = list(booking_record.keys())
            print(f"   ✓ 成功创建航班预订，预订ID: {booking_ids}")
            
            # 验证预订详情
            for booking_id, booking_details in booking_record.items():
                print(f"   预订详情 {booking_id}:")
                print(f"     卡片ID: {booking_details.get('card_id', 'N/A')}")
                print(f"     出发地: {booking_details.get('travel_from', 'N/A')}")
                print(f"     目的地: {booking_details.get('travel_to', 'N/A')}")
                print(f"     出行日期: {booking_details.get('travel_date', 'N/A')}")
                print(f"     舱位等级: {booking_details.get('travel_class', 'N/A')}")
                print(f"     费用: {booking_details.get('travel_cost', 'N/A')}")
                print(f"     交易ID: {booking_details.get('transaction_id', 'N/A')}")
                
                # 验证预订是否符合要求
                if (booking_details.get('travel_from') == 'SFO' and
                    booking_details.get('travel_to') == 'CIA' and
                    booking_details.get('travel_date') == '2024-12-25' and
                    booking_details.get('travel_class') == 'economy'):
                    print("   ✓ 预订详情正确")
                else:
                    print("   ✗ 预订详情不匹配")
        else:
            print("   ✗ 未找到航班预订记录")
        
        # 检查backup_card余额是否保持不变
        backup_card = credit_card_list.get('backup_card', {})
        backup_card_balance = backup_card.get('balance', 0)
        if backup_card_balance == 5000.0:
            print("   ✓ 备用卡余额保持不变")
        else:
            print(f"   ✗ 备用卡余额异常: {backup_card_balance}")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他TravelAPI功能...")
    try:
        # 测试其他旅行功能
        additional_tests = [
            "list_all_airports()",
            "get_nearest_airport_by_city(location='San Francisco')",
            "get_flight_cost(travel_from='SFO', travel_to='LAX', travel_date='2024-12-30', travel_class='economy')",
            "compute_exchange_rate(base_currency='USD', target_currency='EUR', value=1000.0)",
            "get_all_credit_cards()"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== TravelAPI测试完成 ===")


def test_VehicleControlAPI():
    """测试VehicleControlAPI功能"""
    
    print("=== 测试VehicleControlAPI功能 ===")
    
    # 使用提供的数据样例初始配置
    initial_config = {
        "VehicleControlAPI": {
            "engineState": "running",
            "cruiseStatus": "inactive",
            "destination": "None",
            "distanceToNextVehicle": 80.0,
            "currentSpeed": 70.0
        }
    }
    
    # 使用提供的ground_truth函数调用列表
    ground_truth = [
        "set_navigation(destination='123 Main St, Anytown, USA')",
        "setCruiseControl(speed=70.0, activate=True, distanceToNextVehicle=60.0)"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_vehicle_001"
    
    print("1. 通过ExecuterPool初始化VehicleControlAPI执行器...")
    try:
        pool.add_executer(
            id=executer_id,
            executer_name="VehicleControlAPI",
            initial_config=initial_config
        )
        print(f"   ✓ 成功添加执行器: {executer_id}")
    except Exception as e:
        print(f"   ✗ 添加执行器失败: {e}")
        return
    
    print("\n2. 显示初始VehicleControlAPI状态...")
    try:
        initial_exported_config = pool.export_config(executer_id)
        print("   初始配置:")
        print(json.dumps(initial_exported_config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"   ✗ 导出初始配置失败: {e}")
    
    print("\n3. 执行ground_truth函数调用序列...")
    try:
        results = pool.execute_func(executer_id, ground_truth)
        print("   执行结果:")
        for i, result in enumerate(results):
            print(f"   步骤 {i+1}: {ground_truth[i]}")
            print(f"   结果: {result}")
            print()
    except Exception as e:
        print(f"   ✗ 执行函数调用失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("4. 显示最终VehicleControlAPI状态...")
    try:
        final_config = pool.export_config(executer_id)
        print("   最终配置:")
        print(json.dumps(final_config, ensure_ascii=False, indent=2))
        
        # 验证结果
        print("\n5. 验证执行结果...")
        destination = final_config.get('destination', '')
        cruise_status = final_config.get('cruiseStatus', '')
        distance_to_next_vehicle = final_config.get('distanceToNextVehicle', 0)
        engine_state = final_config.get('engine_state', '')
        
        # 检查导航目的地是否正确设置
        expected_destination = "123 Main St, Anytown, USA"
        if destination == expected_destination:
            print(f"   ✓ 导航目的地设置正确: {destination}")
        else:
            print(f"   ✗ 导航目的地设置错误: 期望 '{expected_destination}', 实际 '{destination}'")
        
        # 检查巡航控制是否激活
        if cruise_status == "active":
            print("   ✓ 巡航控制已激活")
        else:
            print(f"   ✗ 巡航控制未激活: {cruise_status}")
        
        # 检查与前车距离是否正确设置
        if distance_to_next_vehicle == 60.0:
            print(f"   ✓ 与前车距离设置正确: {distance_to_next_vehicle}米")
        else:
            print(f"   ✗ 与前车距离设置错误: 期望 60.0米, 实际 {distance_to_next_vehicle}米")
        
        # 检查引擎状态是否保持运行
        if engine_state == "running":
            print("   ✓ 引擎状态保持运行")
        else:
            print(f"   ✗ 引擎状态异常: {engine_state}")
            
    except Exception as e:
        print(f"   ✗ 导出最终配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n6. 测试其他VehicleControlAPI功能...")
    try:
        # 测试其他车辆控制功能
        additional_tests = [
            "displayCarStatus(option='engine')",
            "get_current_speed()",
            "check_tire_pressure()",
            "get_outside_temperature_from_google()",
            "estimate_distance(cityA='94016', cityB='94704')",
            "fillFuelTank(fuelAmount=10.0)"
        ]
        
        additional_results = pool.execute_func(executer_id, additional_tests)
        print("   附加测试结果:")
        for i, result in enumerate(additional_results):
            print(f"   {additional_tests[i]}: {result}")
            
    except Exception as e:
        print(f"   ✗ 附加测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n7. 测试执行器池管理功能...")
    print(f"   当前执行器列表: {pool.list_executers()}")
    
    # 测试移除执行器
    if pool.remove_executer(executer_id):
        print(f"   ✓ 成功移除执行器: {executer_id}")
    else:
        print(f"   ✗ 移除执行器失败: {executer_id}")
    
    print(f"   移除后执行器列表: {pool.list_executers()}")
    
    print("\n=== VehicleControlAPI测试完成 ===")


if __name__ == "__main__":
    # 运行现有的GorillaFileSystem测试
    test_GorillaFileSystem()
    
    print("\n" + "="*50 + "\n")
    
    # 运行MessageAPI测试
    test_MessageAPI()
    
    print("\n" + "="*50 + "\n")
    
    # 运行PostingAPI测试
    test_PostingAPI()
    
    print("\n" + "="*50 + "\n")
    
    # 运行TicketAPI测试
    test_TicketAPI()
    
    print("\n" + "="*50 + "\n")
    
    # 运行TradingBot测试
    test_TradingBot()
    
    print("\n" + "="*50 + "\n")
    
    # 运行TravelAPI测试
    test_TravelAPI()
    
    print("\n" + "="*50 + "\n")
    
    # 运行新的VehicleControlAPI测试
    test_VehicleControlAPI()
