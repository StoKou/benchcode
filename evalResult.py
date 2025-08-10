import os
import json
import csv
from typing import List, Dict, Any
from eval.utils import compute_f1score_func, compute_f1score_params, check_config
from eval.utils_check import eval_extract_file_content, eval_extract_task_content, check_func_call
from executerPool import ExecuterPool

def eval_process(file_path: str) -> Dict[str, List[int]]:
    """
    评估过程主函数
    
    Args:
        file_path: 结果文件路径
        
    Returns:
        Dict: 包含acc_config、acc_task和acc_final的评估结果
    """
    # 读取文件内容和转换格式
    task_list = eval_extract_file_content(file_path)
    acc_length = len(task_list)
    
    # 初始化参数，初始化为0，长度为acc_length
    acc_config = [0] * acc_length
    acc_task = [0] * acc_length
    acc_final = [0] * acc_length  # 新增acc_final初始化
    
    for index, task_item in enumerate(task_list):
        flag_task = True
        flag_config = True
        
        # 从task_item中提取任务数据
        task_data = eval_extract_task_content(task_item)
        
        for task in task_data:
            # 评估函数调用正确性 - 使用check_func_call
            try:
                func_check_result = check_func_call(
                    task.get('ground_truth', []), 
                    task.get('model_response', [])
                )
                
                if not func_check_result.get('valid', False):
                    flag_task = False
                    
            except Exception as e:
                flag_task = False
            
            # 评估func-f1score
            # TODO: 添加func-f1score评估
            
            # 评估params-f1score  
            # TODO: 添加params-f1score评估
            
            # 评估配置环境
            try:
                # 取出involved_class和initial_config
                involved_class = task['involved_class']
                initial_config = task['initial_config']
                
                # 创建executerPool
                pool = ExecuterPool()
                
                # 创建ground_truth_executer和model_response_executer
                ground_truth_id = f"gt_{task['id']}"
                model_response_id = f"mr_{task['id']}"
                
                pool.add_executer(
                    id=ground_truth_id,
                    executer_name=involved_class,
                    initial_config=initial_config
                )
                
                pool.add_executer(
                    id=model_response_id,
                    executer_name=involved_class,
                    initial_config=initial_config
                )
                
                # 执行ground_truth和model_response
                gt_results = pool.execute_func(ground_truth_id, task['ground_truth'])
                mr_results = pool.execute_func(model_response_id, task['model_response'])
                
                # 检查配置是否一致
                try:
                    # 导出配置
                    gt_config = pool.export_config(ground_truth_id)
                    mr_config = pool.export_config(model_response_id)
                    
                    # 检查配置是否一致
                    config_check_result = check_config(mr_config, gt_config)
                    
                    if not config_check_result.get('valid', False):
                        flag_config = False
                        
                except Exception as e:
                    flag_config = False
                
            except Exception as e:
                flag_config = False
        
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
        'acc_final': acc_final  # 返回acc_final
    }

def save_result(result_json: Dict[str, List[int]], save_path: str):
    """
    保存评估结果
    
    Args:
        result_json: 评估结果JSON
        save_path: 保存路径
    """
    # 保存原始结果 - 每个指标单独保存为CSV文件
    for key, values in result_json.items():
        csv_filename = os.path.join(save_path, f"{key}.csv")
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['index', 'value'])  # 写入表头
            for index, value in enumerate(values):
                writer.writerow([index, value])
    
    # 保存统计结果
    try:
        # 读取config.json获取模型信息
        config_path = os.path.join(save_path, 'config.json')
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        model_name = config.get('runner', {}).get('model_name', 'unknown_model')
        
        # 计算每个指标的正确率
        result_csv_path = os.path.join(save_path, 'result.csv')
        
        # 检查文件是否存在，如果不存在则创建表头
        file_exists = os.path.exists(result_csv_path)
        
        with open(result_csv_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # 如果文件不存在，写入表头
            if not file_exists:
                headers = ['model_name', 'acc_config', 'acc_task', 'acc_final']
                writer.writerow(headers)
            
            # 计算正确率并写入数据
            row_data = [model_name]
            for key, values in result_json.items():
                accuracy = sum(values) / len(values) if len(values) > 0 else 0.0
                row_data.append(f"{accuracy:.4f}")
            
            writer.writerow(row_data)
            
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
    save_path = "/home/sk/code02/results/0810result/20250810_133751"
    eval_all(save_path)
