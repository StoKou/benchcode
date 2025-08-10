import os
import json
import ast
from dotenv import load_dotenv
from datetime import datetime
from tqdm import tqdm
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time
import random

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from defualt_prompt import FILE_SYSTEM_SYSTEM_PROMPT, TRAVEL_SYSTEM_PROMPT, USER_MESSAGE_PROMPT
from constants.model_config import MODEL_CONFIG_MAPPING_OFFICIAL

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

def get_kimi_handler():
    """获取 Kimi 模型处理器"""
    api_key = os.getenv("MOONSHOT_API_KEY")
    if not api_key:
        raise ValueError("未设置 MOONSHOT_API_KEY 环境变量")
    
    # 使用 kimi-k2-0711-preview 模型
    model_name = "kimi-k2-0711-preview"
    if model_name not in MODEL_CONFIG_MAPPING_OFFICIAL:
        raise ValueError(f"模型 {model_name} 不在官方配置中")
    
    config = MODEL_CONFIG_MAPPING_OFFICIAL[model_name]
    
    handler = config.model_handler(
        model_name=config.model_name,
        base_url=config.base_url,
        api_key=api_key
    )
    
    return handler

def process_single_data(handler, data_slice, system_prompt, index):
    """处理单条数据的函数，用于多线程调用"""
    try:
        # 修复格式化问题：将data_slice包装为字符串或直接传递
        try:
            user_message = USER_MESSAGE_PROMPT.format(data=[data_slice])
        except (KeyError, ValueError) as format_error:
            print(f"格式化用户消息时出错: {format_error}")
            # 尝试直接将数据转换为JSON字符串
            data_json = json.dumps([data_slice], ensure_ascii=False, indent=2)
            user_message = USER_MESSAGE_PROMPT.replace('{data}', data_json)

        # 定义对话消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        # 使用处理器的 inference 方法
        response = handler.inference(messages)
        
        # kimi 的返回格式是 {'response': '...'}
        response_content = response['response']
        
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
    print("开始使用 Kimi 模型处理数据...")
    
    # ========== 超参数设置 ==========
    MAX_REQUESTS = 50       # 最大请求次数限制
    MAX_WORKERS = 6        # 最大线程数
    DATA_TYPE = 'filesystem'  # 数据类型: 'filesystem' 或 'travelsystem'
    # ==============================
    
    # 加载环境变量
    load_dotenv()
    
    model_name='kimi-k2-0711-preview'
    output = []
    
    # 根据数据类型选择系统提示词和函数名称
    if DATA_TYPE == 'filesystem':
        system_prompt = FILE_SYSTEM_SYSTEM_PROMPT
        function_names = ['cat', 'cd', 'cp', 'diff', 'du', 'echo', 'find', 'grep', 'ls', 
                         'mkdir', 'mv', 'pwd', 'rm', 'rmdir', 'sort', 'tail', 'touch', 'wc']
        data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'data_merge_formatted.json')
    elif DATA_TYPE == 'travelsystem':
        system_prompt = TRAVEL_SYSTEM_PROMPT
        function_names = ['authenticate_travel', 'book_flight', 'cancel_booking', 'get_flight_cost', 'get_nearest_airport_by_city', 
                         'get_all_credit_cards', 'register_credit_card', 'get_credit_card_balance', 'verify_traveler_information',
                         'purchase_insurance', 'retrieve_invoice', 'set_budget_limit', 'compute_exchange_rate', 
                         'contact_customer_support', 'get_budget_fiscal_year', 'travel_get_login_status', 'list_all_airports']
        data_path = '/mnt/c/Users/A/codes/myprj/agentbench/code02/data/refer/result_2.json'
    else:
        raise ValueError(f"不支持的数据类型: {DATA_TYPE}。请选择 'filesystem' 或 'travelsystem'")
    
    print(f"✓ 使用数据类型: {DATA_TYPE}")
    print(f"✓ 使用函数名称: {len(function_names)} 个函数")
    
    # 读取数据
    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            random.shuffle(data)  # 对数据进行打乱
        print(f"✓ 成功读取 {len(data)} 条数据记录")
    except Exception as e:
        print(f"读取数据文件失败: {e}")
        return

    # 获取 Kimi 处理器
    try:
        handler = get_kimi_handler()
        print(f"✓ 成功初始化 Kimi 模型处理器")
    except Exception as e:
        print(f"初始化 Kimi 处理器失败: {e}")
        return

    # 打印超参数设置
    print(f"\n=== 超参数设置 ===")
    print(f"最大请求次数: {MAX_REQUESTS}")
    print(f"最大线程数: {MAX_WORKERS}")
    print(f"数据类型: {DATA_TYPE}")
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
            executor.submit(process_single_data, handler, data_slice, system_prompt, i): i 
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
    
    output_file = os.path.join(output_dir, f'{model_name}_{DATA_TYPE}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    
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

if __name__ == '__main__':
    main()
