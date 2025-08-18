import json
import csv
from pathlib import Path
import sys

from constants.executer_config import EXECUTER_CONFIG_MAPPING, ExecuterConfig
from constants.category_mapping import MULTI_TURN_FUNC_DOC_FILE_MAPPING

class Evaluator:
    def __init__(self, data_path: str, tools_pah: str, tools_doc_path: str):
        self.module = None
        self.data_path = Path(data_path)
        self.tools_path = Path(tools_pah)
        self.tools_doc_path = Path(tools_doc_path)
        self.tagged_classes = set()
        # 快速查找所需参数
        self.tool_required_params = {}
        # 存放评估的必要信息
        self.eval_components = []
        # 存放评估结果
        self.eval_results = []

    def init_components(self):
        with open(self.data_path / 'result_valid.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        for d in data['items']:
            component = {'id': d['id'], 'task_list': []}
            raw_data = d['valid']['raw_data']
            valid_data = d['valid']['valid_data']['current_model_response_extract']
            if valid_data:
                for rd in raw_data:
                    id = rd['id']
                    initial_config = rd['initial_config']
                    gold = rd['ground_truth']
                    for item in valid_data:
                        if id in item.keys():
                            pred = item.get(id)
                    involved_classes = rd['involved_classes']
                    for involved_class in involved_classes:
                        if involved_class not in self.tagged_classes:
                            with open(self.tools_doc_path / MULTI_TURN_FUNC_DOC_FILE_MAPPING[involved_class]) as f:
                                doc = [json.loads(line) for line in f]
                            for item in doc:
                                if item['parameters'].get('required', None):
                                    self.tool_required_params[item['name']] = item['parameters']['required']
                                else:
                                    self.tool_required_params[item['name']] = [key for key in item['parameters'].keys()]
                            self.tagged_classes.add(involved_class)
                    element = {
                        'prediction': pred,
                        'ground_truth': gold,
                        'initial_config': initial_config,
                        'involved_classes': involved_classes,
                    }
                    component['task_list'].append(element)
            self.eval_components.append(component)

    def eval(self) -> tuple[float, float, float, float]:
        self.init_components()

        for idx, components in enumerate(self.eval_components):
            tasks = components['task_list']
            if not tasks:
                self.eval_results.append({
                    'index': idx,
                    'func_F1': 0,
                    'param_F1': 0,
                    'task_completion': 0,
                    'config_acc': 0
                })
                continue

            func_F1_sum = 0
            param_F1_sum = 0
            task_completion_sum = 0
            config_acc_sum = 0
            task_num = len(tasks)
            for task in tasks:
                class_name = task['involved_classes'][0]
                handler = EXECUTER_CONFIG_MAPPING[class_name]

                _, _, func_F1 = self.calculate_func_f1(task['ground_truth'], task['prediction'])
                _, _, param_F1 = self.calculate_param_f1(task['ground_truth'], task['prediction'])
                initial_config = task['initial_config'].get(class_name, task['initial_config'])
                task_completion, config_acc = self.calculate_task_completion(task['ground_truth'],
                                                                             task['prediction'],
                                                                             initial_config,
                                                                             handler)
                func_F1_sum += func_F1
                param_F1_sum += param_F1
                task_completion_sum += task_completion
                config_acc_sum += config_acc

            self.eval_results.append({
                'index': idx,
                'func_F1': round(func_F1_sum / task_num, 4),
                'param_F1': round(param_F1_sum / task_num, 4),
                'task_completion': round(task_completion_sum / task_num, 4),
                'config_acc': round(config_acc_sum / task_num, 4)
            })

        self.write_result_to_csv()

    def write_result_to_csv(self):
        detail_path = self.data_path / 'eval_detail.csv'
        result_path = self.data_path / 'eval_result.csv'
        # 打开文件以写入模式
        with open(detail_path, mode='w', newline='', encoding='utf-8') as file:
            # 创建 CSV 字典写入器
            writer = csv.DictWriter(file, fieldnames=['index', 'func_F1', 'param_F1', 'task_completion', 'config_acc'])
            # 写入列名
            writer.writeheader()

            # 写入字典中的每一行数据
            writer.writerows(self.eval_results)

        total_func_F1 = 0
        total_param_F1 = 0
        total_task_completion = 0
        total_config_acc = 0
        length = len(self.eval_results)
        for items in self.eval_results:
            total_func_F1 += items['func_F1']
            total_param_F1 += items['param_F1']
            total_task_completion += items['task_completion']
            total_config_acc += items['config_acc']

        with open(result_path, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=['func_F1', 'param_F1', 'task_completion', 'config_acc'])
            writer.writeheader()

            # 写入字典中的每一行数据
            writer.writerow({
                'func_F1': round(total_func_F1 / length, 4), 'param_F1': round(total_param_F1 / length, 4),
                'task_completion': round(total_task_completion / length, 4),
                'config_acc': round(total_config_acc / length, 4)
            })

        print(f"详细评估结果已写入 {detail_path}")
        print(f"最终评估结果已写入 {result_path}")


    def response_coverage(self, pred_responses: list, gold_responses: list) -> float:
        """
        检查 gold 响应序列是否为 pred 响应序列的子序列，返回gold中被覆盖的比例
        """
        pred_idx = 0
        covered = 0
        for gold_resp in gold_responses:
            while pred_idx < len(pred_responses):
                if pred_responses[pred_idx] == gold_resp:
                    covered += 1
                    pred_idx += 1
                    break
                pred_idx += 1
            else:
                # gold_resp没在pred剩下部分出现
                continue
        return covered / max(len(gold_responses), 1)

    def calculate_task_completion(self,
                                  gold_call_list: list[str],
                                  pred_call_list: list[str],
                                  initial_config: dict,
                                  handler: ExecuterConfig
                                  ) -> tuple[float, bool]:
        """
        :param pred_call_list: 预测调用路径 ['method1(a=..,b=..)', 'method2(a=..,b=..)']
        :param gold_call_list: 标准调用路径
        :param initial_config: 初始状态
        :param handler: 执行器
        :return: 完成度分数 (0~1)
        """
        pred_instance = handler.executer_handler(pred_call_list, initial_config)
        gold_instance = handler.executer_handler(gold_call_list, initial_config)
        pred_responses = pred_instance._execute_funcs(pred_call_list)
        try:
            gold_responses = gold_instance._execute_funcs(gold_call_list)
        except Exception as e:
            print('Error when execute pred: {}'.format(e))
            return 0, False
        # 用checker判断工具回复的完成度
        task_completion = self.response_coverage(pred_responses, gold_responses)
        config_acc = pred_instance.class_instance == gold_instance.class_instance
        return task_completion, config_acc

    def calculate_param_f1(self, gold, pred, api_descriptions=None):
        # 提取函数调用的函数名和参数
        def parse_function_call(call_str):
            # 获取函数名
            func_name = call_str.split('(', 1)[0]

            # 获取括号内的内容
            params_str = call_str.split('(', 1)[1].rsplit(')', 1)[0]
            params = {}

            # 处理参数，考虑引号内可能有逗号等特殊情况
            inside_quotes = False
            current_param = ""

            for char in params_str:
                if char == '"' or char == "'":
                    inside_quotes = not inside_quotes
                    current_param += char
                elif char == ',' and not inside_quotes:
                    if "=" in current_param:
                        key, value = current_param.split("=", 1)
                        params[key.strip()] = value.strip()
                    current_param = ""
                else:
                    current_param += char

            # 处理最后一个参数
            if current_param and "=" in current_param:
                key, value = current_param.split("=", 1)
                params[key.strip()] = value.strip(' \'"')

            return func_name, params

        # 解析gold和pred中的函数调用
        gold_calls = [parse_function_call(call) for call in gold]
        pred_calls = [parse_function_call(call) for call in pred]

        # 计算匹配情况
        tp = 0  # 完全匹配的调用数量
        matched_gold_indices = set()  # 记录已匹配的gold调用索引

        for pred_func, pred_params in pred_calls:
            for gold_idx, (gold_func, gold_params) in enumerate(gold_calls):
                # 如果这个gold调用已经被匹配过，跳过
                if gold_idx in matched_gold_indices:
                    continue

                if pred_func == gold_func:
                    # 获取该函数的required参数
                    required_params = self.tool_required_params.get(pred_func, [])

                    # 如果有API描述且有required参数列表，只检查required参数
                    if api_descriptions and required_params:
                        params_match = all(
                            key in pred_params and key in gold_params and pred_params[key] == gold_params[key]
                            for key in required_params
                        )
                    else:
                        # 否则检查所有参数是否完全匹配
                        params_match = pred_params == gold_params

                    if params_match:
                        tp += 1
                        matched_gold_indices.add(gold_idx)  # 标记这个gold调用已被匹配
                        break  # 找到匹配后跳出内层循环

        # 计算精确率、召回率和F1
        precision = tp / len(pred_calls) if pred_calls else 0
        recall = tp / len(gold_calls) if gold_calls else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

        return precision, recall, f1

    def calculate_func_f1(self, gold: list, pred: list) -> tuple[float, float, float]:
        # 提取函数名
        def extract_function_name(call_str):
            return call_str.split('(')[0]

        # 获取两个列表中的函数名
        gold_funcs = set(extract_function_name(call) for call in gold)
        pred_funcs = set(extract_function_name(call) for call in pred)

        # 计算交集
        common_funcs = gold_funcs.intersection(pred_funcs)

        # 计算精确率、召回率和F1
        precision = len(common_funcs) / len(pred_funcs) if pred_funcs else 0
        recall = len(common_funcs) / len(gold_funcs) if gold_funcs else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

        return precision, recall, f1


def eval():
    tool_path = "../executer/local"
    data_path = "../results/0815result_ds_all/20250815_071119/deepseek-chat"
    tools_doc_path = "../constants/func_doc"
    evaluator = Evaluator(data_path, tool_path, tools_doc_path)
    evaluator.eval()


if __name__ == '__main__':
    eval()