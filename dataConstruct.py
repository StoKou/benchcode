import json
import os
from taskScheduler import TaskScheduler
from constants.scheduler_config import CLASS_TO_ENUM_MAPPING
from itertools import combinations
# 读取是按照constant/baseClass.py中的DataExample格式读取的
class DataConstruction:
    def __init__(self, input_folder_path: str, parallel_num: int = 1, is_cross: bool = False):
        """
        初始化DataConstruction类
        
        Args:
            input_folder_path: 输入文件夹路径
            parallel_num: 并行数量，默认为1
            is_cross: 是否交叉处理，默认为False
        """
        self.input_folder_path = input_folder_path
        self.parallel_num = parallel_num
        self.is_cross = is_cross
        self.task_scheduler = TaskScheduler()

        # 初始化文件内容
        self.__init_file_content(input_folder_path)
    
    def __init_file_content(self, folder_path: str):
        """
        从指定文件夹路径下读取所有json文件，处理每个文件中的数据并添加到TaskScheduler
        
        Args:
            folder_path: 文件夹路径
        """
        try:
            # 获取文件夹下所有json文件
            json_files = [f for f in os.listdir(folder_path) if f.endswith('.json')]
            
            for json_file in json_files:
                file_path = os.path.join(folder_path, json_file)
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    data_list = json.load(f)
                    
                    for data in data_list:
                        # 确保数据包含DataExample的所有字段，缺失的字段用默认值填充
                        # 同时保留原始数据中的其他字段
                        complete_data = data.copy()  # 保留原始数据的所有字段
                        
                        # 确保必需的字段存在，如果不存在则添加默认值
                        complete_data.setdefault('id', '')
                        complete_data.setdefault('question', [])
                        complete_data.setdefault('involved_classes', [])
                        complete_data.setdefault('ground_truth', [])
                        complete_data.setdefault('initial_config', {})
                        complete_data.setdefault('final_config', {})
                        
                        # 取出involved_classes并断言长度为1
                        involved_classes = complete_data['involved_classes']
                        assert len(involved_classes) == 1, f"involved_classes长度必须为1，当前长度: {len(involved_classes)}"
                        
                        class_type = involved_classes[0]
                        
                        # 调用CLASSTOID获得id
                        if class_type not in CLASS_TO_ENUM_MAPPING:
                            raise ValueError(f"不支持的类别类型: {class_type}")
                        
                        class_id = CLASS_TO_ENUM_MAPPING[class_type].value
                        
                        # 调用add_task添加完整的数据
                        self.task_scheduler.add_task(str(class_id), complete_data)
            
            # 最后调用get_info打印相关信息
            self.task_scheduler.get_info()
            
        except Exception as e:
            print(f"Error reading folder {folder_path}: {e}")

    def transfer_question(self, data_list: list) -> dict:
        """
        转换问题格式
        
        Args:
            data_list: 包含json数据的列表
            
        Returns:
            dict: 重新构造的json对象
        """
        if len(data_list) == 1:
            # len(list)==1的情况
            data = data_list[0]
            id_val = data.get('id', '')
            question_val = data.get('question', [])
            
            # 构造question字符串
            reconstructed_question = f"{{id:{id_val},question:{question_val}}}"
            
            return {
                'id': id_val,
                'question': reconstructed_question,
                'raw_data': data_list
            }
        else:
            # len(list)>1的情况
            ids = []
            questions = []
            
            for data in data_list:
                id_val = data.get('id', '')
                question_val = data.get('question', [])
                ids.append(id_val)
                questions.append(f"{{id:{id_val},question:{question_val}}}")
            
            # 构造新的id
            new_id = '#'.join(ids)
            # 拼接所有question
            reconstructed_question = ''.join(questions)
            
            return {
                'id': new_id,
                'question': reconstructed_question,
                'raw_data': data_list
            }
    
    def create_query_local(self, task_nums: int) -> list:
        """
        创建本地查询
        
        Args:
            task_nums: 任务数量，-1表示处理所有任务
            
        Returns:
            list: 处理后的数据列表
        """
        result_list = []
        
        for task_item in self.task_scheduler.task_items:
            task_id = task_item.id
            total_length = self.task_scheduler.get_task_len(task_id)
            
            if task_nums == -1:
                task_length = total_length // self.parallel_num
            else:
                task_length = min(total_length // self.parallel_num, task_nums)
            
            print(f"当前ID: {task_id}, 任务长度: {task_length}")
            
            if self.parallel_num == 1:
                # 逐个处理数据
                for i in range(task_length):
                    data = self.task_scheduler.get_task(task_id, i)
                    json_result = self.transfer_question([data])
                    result_list.append(json_result)
            elif self.parallel_num > 1:
                # 每parallel_num个数据组成一组
                for i in range(0, task_length, self.parallel_num):
                    batch_data = []
                    for j in range(self.parallel_num):
                        if i + j < task_length:
                            data = self.task_scheduler.get_task(task_id, i + j)
                            batch_data.append(data)
                    
                    if batch_data:
                        json_result = self.transfer_question(batch_data)
                        result_list.append(json_result)
        
        return result_list
    
    def create_query_cross(self, task_nums: int) -> list:
        """
        创建交叉查询
        
        Args:
            task_nums: 任务数量，-1表示处理所有任务
            
        Returns:
            list: 处理后的数据列表
        """
        result_list = []
        
        if task_nums == -1:
            ids = self.task_scheduler.get_ids()
            assert len(ids) >= self.parallel_num, f"可用ID数量({len(ids)})少于parallel_num({self.parallel_num})"
            
            # 获取ID的排列组合
            id_combinations = list(combinations(ids, self.parallel_num))
            
            for id_combo in id_combinations:
                id_list = list(id_combo)
                
                # 获取所有ID中最小的长度
                min_length = min(self.task_scheduler.get_task_len(task_id) for task_id in id_list)
                task_length = min_length
                
                print(f"当前ID组合: {id_list}, 任务长度: {task_length}")
                
                # 循环遍历任务长度次数
                for i in range(task_length):
                    batch_data = []
                    for task_id in id_list:
                        data = self.task_scheduler.get_task(task_id, i)
                        batch_data.append(data)
                    
                    json_result = self.transfer_question(batch_data)
                    result_list.append(json_result)
        else:
            ids = self.task_scheduler.get_ids()
            assert len(ids) >= self.parallel_num, f"可用ID数量({len(ids)})少于parallel_num({self.parallel_num})"
            
            # 获取ID的排列组合
            id_combinations = list(combinations(ids, self.parallel_num))
            
            for id_combo in id_combinations:
                id_list = list(id_combo)
                
                # 获取所有ID中最小的长度
                min_length = min(self.task_scheduler.get_task_len(task_id) for task_id in id_list)
                # 当task_nums != -1时，task_length要和task_nums比较取更小值
                task_length = min(min_length, task_nums)
                
                print(f"当前ID组合: {id_list}, 任务长度: {task_length}")
                
                # 循环遍历任务长度次数
                for i in range(task_length):
                    batch_data = []
                    for task_id in id_list:
                        data = self.task_scheduler.get_task(task_id, i)
                        batch_data.append(data)
                    
                    json_result = self.transfer_question(batch_data)
                    result_list.append(json_result)
        
        return result_list
    
    def create_query(self, task_nums: int = -1) -> list:
        """
        创建查询
        
        Args:
            task_nums: 任务数量，默认为-1（处理所有任务）
            
        Returns:
            list: 处理后的数据列表
        """
        if self.parallel_num == 1 and not self.is_cross:
            return self.create_query_local(task_nums)
        elif self.parallel_num > 1 and not self.is_cross:
            return self.create_query_local(task_nums)
        elif self.parallel_num > 1 and self.is_cross:
            return self.create_query_cross(task_nums)
        else:
            raise ValueError("不支持的参数组合")
    
    def save_file(self, task_nums: int = -1, output_path: str = None):
        """
        保存文件到指定路径
        
        Args:
            task_nums: 任务数量，默认为-1（处理所有任务）
            output_path: 输出文件路径，如果为None则保存到input文件夹下
        """
        query_data = self.create_query(task_nums)
        
        # 如果没有指定输出路径，则保存到input文件夹路径下
        if output_path is None:
            output_path = os.path.join(self.input_folder_path, 'query_test.json')
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(query_data, f, ensure_ascii=False, indent=2)
        
        print(f"已保存 {len(query_data)} 条数据到 {output_path}")

# 使用示例
if __name__ == "__main__":
    # 创建DataConstruction实例
    data_constructor = DataConstruction(
        input_folder_path='/home/sk/code02/data/data01',
        parallel_num=2,
        is_cross=True
    )
    data_constructor.save_file(output_path='/home/sk/code02/data/query_test.json')
