import os
import json
import csv
from typing import List, Dict, Any
from eval.utils import compute_f1score_func, compute_f1score_params, check_config
from eval.utils_check import eval_extract_file_content, eval_extract_task_content, check_func_call, check_execute_result, classify_result
from executerPool import ExecuterPool
from constants.executer_config import EXECUTER_CONFIG_MAPPING

def compute_acc(task_list: List[Dict[str, Any]]) -> Dict[str, List[int]]:
    """
    计算准确率函数
    
    Args:
        task_list: 任务列表
        
    Returns:
        Dict: 包含acc_config、acc_task、acc_final、func_f1score和param_f1score的评估结果
    """
    acc_length = len(task_list)
    
    # 初始化参数，初始化为0，长度为acc_length
    acc_config = [0] * acc_length
    acc_task = [0] * acc_length
    acc_final = [0] * acc_length
    func_f1score = [0.0] * acc_length  
    param_f1score = [0.0] * acc_length  
    
    for index, task_item in enumerate(task_list):
        flag_task = True
        flag_config = True
        
        # 从task_item中提取任务数据
        task_data = eval_extract_task_content(task_item)
        
        # 初始化当前任务的F1分数累计值
        task_func_f1_sum = 0.0
        task_param_f1_sum = 0.0
        task_count = len(task_data)
        
        for task in task_data:
            # 先计算f1-score
            try:
                func_f1 = compute_f1score_func(task.get('model_response', []), task.get('ground_truth', []))
                param_f1 = compute_f1score_params(task.get('model_response', []), task.get('ground_truth', []))
                task_func_f1_sum += func_f1
                task_param_f1_sum += param_f1
            except Exception as e:
                # 如果计算F1分数出错，跳过这个任务
                pass
            
            # 评估任务完成性
            try:
                # 首先调用check_func_call检查
                func_check_result = check_func_call(
                    task.get('ground_truth', []), 
                    task.get('model_response', [])
                )
                
                if func_check_result.get('valid', False):
                    # 如果函数调用检查通过，则初始化handler
                    involved_class = task['involved_class']
                    initial_config = task['initial_config']
                    
                    # 获取对应的handler配置
                    if involved_class in EXECUTER_CONFIG_MAPPING:
                        handler_config = EXECUTER_CONFIG_MAPPING[involved_class]
                        
                        # 创建两个handler实例
                        gt_handler = handler_config.executer_handler(task['ground_truth'], initial_config)
                        mr_handler = handler_config.executer_handler(task['model_response'], initial_config)
                        
                        # 执行ground_truth和model_response得到结果
                        gt_results = gt_handler._execute_funcs(task['ground_truth'])
                        mr_results = mr_handler._execute_funcs(task['model_response'])
                        
                        # 将结果转换为JSON格式进行比较
                        from eval.utils import transform_func_to_json
                        gt_json = transform_func_to_json(task['ground_truth'])
                        mr_json = transform_func_to_json(task['model_response'])
                        
                        # 调用check_execute_result检查执行结果
                        execute_check_result = check_execute_result(gt_json, mr_json)
                        
                        if not execute_check_result.get('valid', False):
                            flag_task = False
                    else:
                        flag_task = False
                else:
                    flag_task = False
                    
            except Exception as e:
                flag_task = False
            
            # 评估配置完成度
            try:
                # 取出involved_class和initial_config
                involved_class = task['involved_class']
                initial_config = task['initial_config']
                
                if involved_class in EXECUTER_CONFIG_MAPPING:
                    handler_config = EXECUTER_CONFIG_MAPPING[involved_class]
                    
                    # 创建两个handler实例
                    gt_handler = handler_config.executer_handler(task['ground_truth'], initial_config)
                    mr_handler = handler_config.executer_handler(task['model_response'], initial_config)
                    
                    # 执行函数调用
                    gt_handler._execute_funcs(task['ground_truth'])
                    mr_handler._execute_funcs(task['model_response'])
                    
                    # 取出两个handler的class_instance进行比较
                    gt_class_instance = gt_handler.class_instance
                    mr_class_instance = mr_handler.class_instance
                    
                    # 检查class_instance是否相等
                    if gt_class_instance != mr_class_instance:
                        flag_config = False
                else:
                    flag_config = False
                
            except Exception as e:
                flag_config = False
        
        # 计算当前任务的平均F1分数
        if task_count > 0:
            func_f1score[index] = task_func_f1_sum / task_count
            param_f1score[index] = task_param_f1_sum / task_count
        
        # 只有task的每一个任务都通过评估，才修改对应的参数
        if flag_task:
            acc_task[index] = 1
        if flag_config:
            acc_config[index] = 1
        
        # 只有在acc_config和acc_task都为1的情况下，acc_final才为1
        if acc_config[index] == 1 and acc_task[index] == 1:
            acc_final[index] = 1
    
    return {
        'acc_config': acc_config,
        'acc_task': acc_task,
        'acc_final': acc_final,
        'func_f1score': func_f1score,  
        'param_f1score': param_f1score  
    }

def eval_process(file_path: str) -> List[Dict[str, Any]]:
    """
    评估过程主函数
    
    Args:
        file_path: 结果文件路径
        
    Returns:
        List[Dict]: 包含每个分类的class和acc结果的列表
    """
    # 读取文件内容
    task_list = eval_extract_file_content(file_path)
    
    # 对结果进行分类
    classified_results = classify_result(task_list)
    
    # 对每个分类分别计算准确率
    result = []
    for classification in classified_results:
        class_name = classification['class']
        class_task_list = classification['list']
        
        # 计算当前分类的准确率
        acc_result = compute_acc(class_task_list)
        
        result.append({
            'class': class_name,
            'acc': acc_result
        })
    
    return result

def save_result(result_json: List[Dict[str, Any]], save_path: str):
    """
    保存评估结果
    
    Args:
        result_json: 评估结果列表
        save_path: 保存路径
    """
    # 保存完整结果 - 首先取出所有acc内容，拼接形成完整的list
    all_acc_data = {
        'acc_config': [],
        'acc_task': [],
        'acc_final': [],
        'func_f1score': [],
        'param_f1score': []
    }
    
    # 拼接所有分类的数据
    for result_item in result_json:
        acc_data = result_item['acc']
        for key in all_acc_data.keys():
            all_acc_data[key].extend(acc_data[key])
    
    # 保存每个指标的完整数据为CSV文件
    for key, values in all_acc_data.items():
        csv_filename = os.path.join(save_path, f"{key}.csv")
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['index', 'value'])  # 写入表头
            for index, value in enumerate(values):
                writer.writerow([index, value])
    
    # 计算指标并保存result.csv
    try:
        # 读取config.json获取模型信息
        config_path = os.path.join(save_path, 'config.json')
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        model_name = config.get('runner', {}).get('model_name', 'unknown_model')
        
        result_csv_path = os.path.join(save_path, 'result.csv')
        
        with open(result_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # 写入表头
            headers = ['model_name', 'class', 'avg_func_f1score', 'avg_param_f1score', 'acc_task', 'acc_config', 'acc_final', 'true_num', 'total_num']
            writer.writerow(headers)
            
            # 第一行：写入所有acc内容的计算结果
            def calculate_metrics(acc_data):
                total_count = len(acc_data['acc_config']) if acc_data['acc_config'] else 0
                if total_count == 0:
                    return [0.0, 0.0, 0.0, 0.0, 0.0, 0, 0]
                
                avg_func_f1 = sum(acc_data['func_f1score']) / total_count
                avg_param_f1 = sum(acc_data['param_f1score']) / total_count
                acc_task = sum(acc_data['acc_task']) / total_count
                acc_config = sum(acc_data['acc_config']) / total_count
                acc_final = sum(acc_data['acc_final']) / total_count
                
                # 计算true_num和total_num
                true_num = sum(acc_data['acc_final'])  # 完全正确的数量
                total_num = total_count  # 总数量
                
                return [avg_func_f1, avg_param_f1, acc_task, acc_config, acc_final, true_num, total_num]
            
            # 写入总体结果
            overall_metrics = calculate_metrics(all_acc_data)
            overall_row = [model_name, 'overall'] + [f"{metric:.4f}" if i < 5 else str(int(metric)) for i, metric in enumerate(overall_metrics)]
            writer.writerow(overall_row)
            
            # 写入每个分类的结果
            for result_item in result_json:
                class_name = result_item['class']
                acc_data = result_item['acc']
                
                class_metrics = calculate_metrics(acc_data)
                class_row = [model_name, class_name] + [f"{metric:.4f}" if i < 5 else str(int(metric)) for i, metric in enumerate(class_metrics)]
                writer.writerow(class_row)
                
    except Exception as e:
        pass  # 静默处理错误

def eval_all(file_path: str):
    """
    完整的评估流程
    
    Args:
        file_path: 评估文件路径
    """
    try:
        # 先调用eval_process
        result = eval_process(file_path)
        
        # 然后调用save_result
        save_result(result, file_path)
        
    except Exception as e:
        pass  # 静默处理错误

if __name__ == "__main__":
    save_path = "/home/sk/code02/results/0815result_ds_all/20250815_071119"
    eval_all(save_path)
