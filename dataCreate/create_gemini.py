# To run this code you need to install the following dependencies:
# pip install google-genai

import base64
import os
import json
import ast
from datetime import datetime
from tqdm import tqdm
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time
import random
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入所有 prompt 模块
from defualt_prompt import USER_MESSAGE_PROMPT
from fileprompt import FILE_SYSTEM_SYSTEM_PROMPT
from travleprompt import TRAVEL_SYSTEM_PROMPT
from mathpromot import MATH_SYSTEM_PROMPT
from messageprompt import MESSAGE_SYSTEM_PROMPT
from postingprompt import POSTING_SYSTEM_PROMPT

# 安全导入可能缺失的 prompt
try:
    from ticketprompt import TICKET_SYSTEM_PROMPT
except ImportError:
    TICKET_SYSTEM_PROMPT = '''
You are an expert in creating data with functions.
Your goal is to create data based on the initial config and functions.You MUST try your best to create more data in one turn.
'''

try:
    from tradingprompt import TRADING_SYSTEM_PROMPT
except ImportError:
    TRADING_SYSTEM_PROMPT = '''
You are an expert in creating data with functions.
Your goal is to create data based on the initial config and functions.You MUST try your best to create more data in one turn.
'''

try:
    from vehicleprompt import VEHICLE_SYSTEM_PROMPT  
except ImportError:
    VEHICLE_SYSTEM_PROMPT = '''
You are an expert in creating data with functions.
Your goal is to create data based on the initial config and functions.You MUST try your best to create more data in one turn.
'''

def format_load(raw_data, start_character: str = '', end_character: str = ''):
    """格式化原始数据为可评估的格式。

    Args:
        raw_data: 原始数据，可能是字符串或字典。
        start_character (str, optional): 起始字符。默认为''，如果使用，字符串将从第一个start_character开始切片。
        end_character (str, optional): 结束字符。默认为''，如果使用，字符串将切片到最后一个end_character。

    Returns:
        str: 格式化后的数据。
    """
    if type(raw_data) != str:
        # 数据已经被评估过
        return raw_data
    
    # 处理 <start_of_data> 和 <end_of_data> 标记
    if "<start_of_data>" in raw_data and "<end_of_data>" in raw_data:
        start_idx = raw_data.find("<start_of_data>") + len("<start_of_data>")
        end_idx = raw_data.find("<end_of_data>")
        raw_data = raw_data[start_idx:end_idx].strip()
    
    # 处理markdown代码块
    if "```json" in raw_data:
        raw_data = raw_data[raw_data.find("```json") + len("```json"):]
        raw_data = raw_data.strip("`")
    
    # 处理自定义起始和结束字符
    if start_character != '':
        raw_data = raw_data[raw_data.find(start_character):]
    if end_character != '':
        raw_data = raw_data[:raw_data.rfind(end_character) + len(end_character)]
    
    # 清理数据：移除多余的空白字符和换行
    raw_data = raw_data.strip()
    
    # 尝试修复JSON格式问题
    # 1. 检查是否以 [ 开始但没有以 ] 结束
    if raw_data.startswith('[') and not raw_data.rstrip().endswith(']'):
        # 查找最后一个完整的对象
        brace_count = 0
        last_complete_pos = -1
        for i, char in enumerate(raw_data):
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    last_complete_pos = i
        
        if last_complete_pos > 0:
            raw_data = raw_data[:last_complete_pos + 1] + ']'
    
    # 2. 处理多个JSON对象连接的情况（用逗号分隔但没有外层数组）
    if raw_data.count('{') > 1 and not raw_data.startswith('['):
        # 尝试将多个JSON对象包装成数组
        if '},{' in raw_data:
            raw_data = '[' + raw_data + ']'
    
    successful_parse = False
    data = None
    
    # 尝试不同的解析方法
    try:
        data = ast.literal_eval(raw_data)
        successful_parse = True
    except Exception as e:
        pass
    
    if not successful_parse:
        try:
            data = json.loads(raw_data)
            successful_parse = True
        except Exception as e:
            pass
    
    if not successful_parse:
        try:
            # 替换单引号为双引号
            fixed_data = raw_data.replace("\'", "\"")
            data = json.loads(fixed_data)
            successful_parse = True
        except Exception as e:
            pass
    
    if not successful_parse:
        # 尝试手动修复常见的JSON问题
        try:
            # 修复可能的尾随逗号问题
            fixed_data = raw_data.replace(',}', '}').replace(',]', ']')
            data = json.loads(fixed_data)
            successful_parse = True
        except Exception as e:
            pass
    
    if not successful_parse:
        print(f"JSON解析失败，数据长度: {len(raw_data)}")
        raise Exception("Cannot parse raw data")
    
    return data

def check_valid(d, function_names):
    """检查数据是否有效"""
    ground_truth = d['ground_truth']
    if not isinstance(ground_truth, list):
        ground_truth = ast.literal_eval(ground_truth)
    for path in ground_truth:
        path: str
        if path.split('(')[0] not in function_names:
            return False
    return True

def generate_slice(origin):
    """生成数据切片"""
    return {
        'id': origin['id'],
        'question': origin['question'],
        'initial_config': origin['initial_config'],
        'ground_truth': origin['ground_truth']
    }

def get_gemini_client():
    """获取 Gemini 客户端"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("未设置 GEMINI_API_KEY 环境变量")
    
    client = genai.Client(api_key=api_key)
    return client

def read_file_content():
    """从文件读取内容作为用户消息"""
    # 读取当前文件的内容作为参考
    current_file_path = __file__
    try:
        with open(current_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        print(f"读取文件内容失败: {e}")
        return "默认内容"

def process_single_data(client, data_slice, system_prompt, index, use_user_message_prompt=True):
    """处理单条数据的函数，用于多线程调用"""
    try:
        # 根据参数决定是否使用 USER_MESSAGE_PROMPT
        if use_user_message_prompt:
            try:
                user_message = USER_MESSAGE_PROMPT.format(data=[data_slice])
            except (KeyError, ValueError) as format_error:
                print(f"格式化用户消息时出错: {format_error}")
                # 尝试直接将数据转换为JSON字符串
                data_json = json.dumps([data_slice], ensure_ascii=False, indent=2)
                user_message = USER_MESSAGE_PROMPT.replace('{data}', data_json)
        else:
            # 直接使用数据切片作为用户消息
            user_message = "You MUST change config to make it different from initial config.You MUST try your best to create more data in one turn."

        model = "gemini-2.5-pro"
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_message),
                ],
            ),
        ]
        
        generate_content_config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_budget=-1,
            ),
            response_mime_type="text/plain",
            system_instruction=[
                types.Part.from_text(text=system_prompt),
            ],
        )

        # 生成内容
        response_content = ""
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            config=generate_content_config,
        ):
            response_content += chunk.text

        # 提取并格式化结果
        result = format_load(response_content)
        
        return {
            'success': True,
            'index': index,
            'data': result,
            'thread_id': threading.current_thread().ident,
            'original_data': data_slice
        }
        
    except Exception as e:
        print(f"处理请求 {index} 时出错: {str(e)}")
        return {
            'success': False,
            'index': index,
            'error': str(e),
            'thread_id': threading.current_thread().ident,
            'original_data': data_slice
        }

def main():
    """主函数"""
    print("开始使用 Gemini 模型处理数据...")
    
    # ========== 超参数设置 ==========
    MAX_REQUESTS = 1       # 最大请求次数限制
    MAX_WORKERS = 1        # 最大线程数
    DATA_TYPE = 'math'  # 数据类型选择
    USE_USER_MESSAGE_PROMPT = False  # 是否使用 USER_MESSAGE_PROMPT
    # ==============================
    
    # 数据路径配置
    DATA_PATHS = {
        'filesystem': '/home/sk/benchv3/data_valid/file_data_gemini_0728_1_formatted.json',
        'travelsystem': '/mnt/c/Users/A/codes/myprj/agentbench/code02/data/travel/travel_data_gemini_merge.json',
        'math': '/home/sk/benchv3/data_ziao_0_98/MathAPI_data.json',
        'message': '/mnt/c/Users/A/codes/myprj/agentbench/benchv3/data_ziao_0_98/MessageAPI_data.json',
        'posting': '/mnt/c/Users/A/codes/myprj/agentbench/benchv3/data_ziao_0_98/TwitterAPI_data.json',
        'ticket': '/mnt/c/Users/A/codes/myprj/agentbench/benchv3/data_ziao_0_98/TicketAPI_data.json',
        'trading': '/mnt/c/Users/A/codes/myprj/agentbench/benchv3/data_ziao_0_98/TradingBot_data.json',
        'vehicle': '/mnt/c/Users/A/codes/myprj/agentbench/benchv3/data_ziao_0_98/VehicleControlAPI_data.json'
    }
    
    # 数据类型配置映射
    DATA_TYPE_CONFIGS = {
        'filesystem': {
            'system_prompt': FILE_SYSTEM_SYSTEM_PROMPT,
            'function_names': ['cat', 'cd', 'cp', 'diff', 'du', 'echo', 'find', 'grep', 'ls', 
                             'mkdir', 'mv', 'pwd', 'rm', 'rmdir', 'sort', 'tail', 'touch', 'wc']
        },
        'travelsystem': {
            'system_prompt': TRAVEL_SYSTEM_PROMPT,
            'function_names': ['authenticate_travel', 'book_flight', 'cancel_booking', 'get_flight_cost', 'get_nearest_airport_by_city', 
                             'get_all_credit_cards', 'register_credit_card', 'get_credit_card_balance', 'verify_traveler_information',
                             'purchase_insurance', 'retrieve_invoice', 'set_budget_limit', 'compute_exchange_rate', 
                             'contact_customer_support', 'get_budget_fiscal_year', 'travel_get_login_status', 'list_all_airports']
        },
        'math': {
            'system_prompt': MATH_SYSTEM_PROMPT,
            'function_names': ['absolute_value', 'add', 'divide', 'imperial_si_conversion', 'logarithm', 'max_value', 
                             'mean', 'min_value', 'multiply', 'percentage', 'power', 'round_number', 
                             'si_unit_conversion', 'square_root', 'standard_deviation', 'subtract', 'sum_values']
        },
        'message': {
            'system_prompt': MESSAGE_SYSTEM_PROMPT,
            'function_names': ['add_contact', 'delete_message', 'get_message_stats', 'get_user_id', 'list_users', 
                             'message_get_login_status', 'message_login', 'search_messages', 'send_message', 'view_messages_sent']
        },
        'posting': {
            'system_prompt': POSTING_SYSTEM_PROMPT,
            'function_names': ['authenticate_twitter', 'comment', 'follow_user', 'get_tweet', 'get_tweet_comments', 
                             'get_user_stats', 'get_user_tweets', 'list_all_following', 'mention', 'post_tweet', 
                             'posting_get_login_status', 'retweet', 'search_tweets', 'unfollow_user']
        },
        'ticket': {
            'system_prompt': TICKET_SYSTEM_PROMPT,
            'function_names': ['close_ticket', 'create_ticket', 'edit_ticket', 'get_ticket', 'get_user_tickets', 
                             'logout', 'resolve_ticket', 'ticket_get_login_status', 'ticket_login']
        },
        'trading': {
            'system_prompt': TRADING_SYSTEM_PROMPT,
            'function_names': ['add_to_watchlist', 'cancel_order', 'filter_stocks_by_price', 'fund_account', 'get_account_info', 
                             'get_available_stocks', 'get_current_time', 'get_order_details', 'get_order_history', 'get_stock_info', 
                             'get_symbol_by_name', 'get_transaction_history', 'get_watchlist', 'make_transaction', 'notify_price_change', 
                             'place_order', 'remove_stock_from_watchlist', 'trading_get_login_status', 'trading_login', 'trading_logout', 
                             'update_market_status', 'update_stock_price']
        },
        'vehicle': {
            'system_prompt': VEHICLE_SYSTEM_PROMPT,
            'function_names': ['activateParkingBrake', 'adjustClimateControl', 'check_tire_pressure', 'displayCarStatus', 'display_log', 
                             'estimate_distance', 'estimate_drive_feasibility_by_mileage', 'fillFuelTank', 'find_nearest_tire_shop', 
                             'gallon_to_liter', 'get_current_speed', 'get_outside_temperature_from_google', 'get_outside_temperature_from_weather_com', 
                             'get_zipcode_based_on_city', 'liter_to_gallon', 'lockDoors', 'pressBrakePedal', 'releaseBrakePedal', 
                             'setCruiseControl', 'setHeadlights', 'set_navigation', 'startEngine']
        }
    }
    
    # 加载环境变量
    load_dotenv()
    
    model_name = 'gemini-2.5-pro'
    output = []
    
    # 验证数据类型
    if DATA_TYPE not in DATA_TYPE_CONFIGS:
        available_types = ', '.join(DATA_TYPE_CONFIGS.keys())
        raise ValueError(f"不支持的数据类型: {DATA_TYPE}。可选类型: {available_types}")
    
    # 获取当前数据类型的配置
    config = DATA_TYPE_CONFIGS[DATA_TYPE]
    system_prompt = config['system_prompt']
    function_names = config['function_names']
    data_path = DATA_PATHS[DATA_TYPE]
    
    print(f"✓ 使用数据类型: {DATA_TYPE}")
    print(f"✓ 使用函数名称: {len(function_names)} 个函数")
    print(f"✓ 使用 USER_MESSAGE_PROMPT: {USE_USER_MESSAGE_PROMPT}")

    # 读取数据
    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            random.shuffle(data)  # 对数据进行打乱
        print(f"✓ 成功读取 {len(data)} 条数据记录")
    except Exception as e:
        print(f"读取数据文件失败: {e}")
        return

    # 获取 Gemini 客户端
    try:
        client = get_gemini_client()
        print(f"✓ 成功初始化 Gemini 客户端")
    except Exception as e:
        print(f"初始化 Gemini 客户端失败: {e}")
        return

    # 打印超参数设置
    print(f"\n=== 超参数设置 ===")
    print(f"最大请求次数: {MAX_REQUESTS}")
    print(f"最大线程数: {MAX_WORKERS}")
    print(f"数据类型: {DATA_TYPE}")
    print(f"使用 USER_MESSAGE_PROMPT: {USE_USER_MESSAGE_PROMPT}")
    print(f"==================")

    # 预处理数据，准备有效的数据切片
    valid_data_slices = []
    valid_count = 0
    checked_count = 0
    
    print("正在预处理数据...")
    for d in tqdm(data, desc='数据预处理'):
        checked_count += 1
        
        # 检查数据有效性
        try:
            if check_valid(d, function_names):
                valid_count += 1
                data_slice = generate_slice(d)
                valid_data_slices.append(data_slice)
                
                # 达到最大请求次数限制就停止收集
                if len(valid_data_slices) >= MAX_REQUESTS:
                    break
        except Exception as e:
            print(f"⚠️ 检查数据有效性时出错: {e}")
            continue

    print(f"预处理完成，准备处理 {len(valid_data_slices)} 条有效数据")

    # 使用线程池进行并发处理
    results = []
    failed_requests = []
    
    print(f"\n开始多线程处理，使用 {MAX_WORKERS} 个线程...")
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # 提交所有任务
        future_to_index = {
            executor.submit(process_single_data, client, data_slice, system_prompt, i, USE_USER_MESSAGE_PROMPT): i 
            for i, data_slice in enumerate(valid_data_slices)
        }
        
        # 收集结果
        for future in tqdm(as_completed(future_to_index), total=len(future_to_index), desc='处理进度'):
            try:
                result = future.result()
                if result['success']:
                    results.append(result)
                    if isinstance(result['data'], list):
                        output.extend(result['data'])
                    else:
                        output.append(result['data'])
                    print(f"✓ 请求 {result['index']} 处理成功 (线程 {result['thread_id']})")
                else:
                    failed_requests.append(result)
                    print(f"✗ 请求 {result['index']} 处理失败: {result['error']} (线程 {result['thread_id']})")
            except Exception as e:
                print(f"✗ 获取结果时出错: {e}")
    
    end_time = time.time()
    total_time = end_time - start_time

    print(f"\n=== 最终统计信息 ===")
    print(f"- 总数据条数: {len(data)}")
    print(f"- 实际检查条数: {checked_count}")
    print(f"- 有效数据条数: {valid_count}")
    print(f"- 提交的请求数: {len(valid_data_slices)}")
    print(f"- 成功处理的请求数: {len(results)}")
    print(f"- 失败的请求数: {len(failed_requests)}")
    print(f"- 最终创建条数: {len(output)}")
    print(f"- 总处理时间: {total_time:.2f} 秒")
    print(f"- 平均每个请求时间: {total_time/len(valid_data_slices):.2f} 秒")
    print(f"- 有效率: {valid_count/checked_count*100:.2f}%")
    print(f"- 处理成功率: {len(results)/len(valid_data_slices)*100:.2f}%")
    print(f"===================")

    # 保存结果
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'result')
    os.makedirs(output_dir, exist_ok=True)
    
    prompt_suffix = "_with_user_prompt" if USE_USER_MESSAGE_PROMPT else "_no_user_prompt"
    output_file = os.path.join(output_dir, f'{model_name}_{DATA_TYPE}{prompt_suffix}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"\n✅ 结果已保存到: {output_file}")
    except Exception as e:
        print(f"保存结果失败: {e}")
    
    # 如果有失败的请求，也保存失败信息
    if failed_requests:
        failed_file = os.path.join(output_dir, f'{model_name}_{DATA_TYPE}_failed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        try:
            with open(failed_file, 'w', encoding='utf-8') as f:
                json.dump(failed_requests, f, ensure_ascii=False, indent=2)
            print(f"📋 失败请求信息已保存到: {failed_file}")
        except Exception as e:
            print(f"保存失败信息时出错: {e}")

if __name__ == "__main__":
    main()
