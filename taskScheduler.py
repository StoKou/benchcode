from typing import List, Any
from dataclasses import dataclass
from constants.scheduler_config import SCHEDULER_CONFIG_MAPPING

@dataclass
class TaskItem:
    """
    任务项数据类
    """
    id: str
    class_type: str
    scheduler: Any

class TaskScheduler:
    """
    任务调度器主类
    """
    
    def __init__(self):
        """
        初始化TaskScheduler
        """
        self.task_items: List[TaskItem] = []
    
    def add_task(self, id: str, data_example: Any):
        """
        添加任务
        
        Args:
            id: 任务ID
            data_example: 数据示例对象
        """
        # 取出involved_classes并断言长度为1
        involved_classes = data_example.get("involved_classes", [])
        assert len(involved_classes) == 1, f"involved_classes长度必须为1，当前长度: {len(involved_classes)}"
        
        class_type = involved_classes[0]
        
        # 判断id是否存在
        existing_task_item = None
        for task_item in self.task_items:
            if task_item.id == id:
                existing_task_item = task_item
                break
        
        if existing_task_item:
            # id存在，判断class_type是否相同
            if existing_task_item.class_type == class_type:
                # 相同就调用scheduler.add_task添加内容
                existing_task_item.scheduler.add_task(data_example)
            else:
                raise ValueError(f"任务ID {id} 已存在但class_type不匹配。已有: {existing_task_item.class_type}, 新的: {class_type}")
        else:
            # id不存在，创建新的taskItem
            if class_type not in SCHEDULER_CONFIG_MAPPING:
                raise ValueError(f"不支持的调度器类型: {class_type}")
            
            scheduler_class = SCHEDULER_CONFIG_MAPPING[class_type]
            scheduler = scheduler_class()
            
            # 创建新的TaskItem
            new_task_item = TaskItem(
                id=id,
                class_type=class_type,
                scheduler=scheduler
            )
            
            # 添加任务到调度器
            new_task_item.scheduler.add_task(data_example)
            
            # 添加到任务列表
            self.task_items.append(new_task_item)
    
    def get_info(self):
        """
        输出当前taskItem的种类个数、种类类型、每一个类的任务数量
        """
        if not self.task_items:
            print("当前没有任务项")
            return
        
        print(f"任务项种类个数: {len(self.task_items)}")
        print("任务项详情:")
        for i, task_item in enumerate(self.task_items, 1):
            task_count = len(task_item.scheduler.data_examples)
            print(f"  {i}. ID: {task_item.id}, 类型: {task_item.class_type}, 任务数量: {task_count}")
    
    def get_task(self, id: str, index: int):
        """
        获取任务
        
        Args:
            id: 任务ID
            index: 任务索引
            
        Returns:
            数据示例对象
        """
        # 查找对应的TaskItem
        for task_item in self.task_items:
            if task_item.id == id:
                return task_item.scheduler.get_task(index)
        
        raise ValueError(f"未找到ID为 {id} 的任务项")

    def get_task_len(self, id: str) -> int:
        """
        获取指定任务项的数据示例数量
        
        Args:
            id: 任务ID
            
        Returns:
            int: 数据示例的数量
        """
        # 查找对应的TaskItem
        for task_item in self.task_items:
            if task_item.id == id:
                return len(task_item.scheduler.data_examples)
        
        raise ValueError(f"未找到ID为 {id} 的任务项")

    def get_ids(self) -> List[str]:
        """
        获取所有任务项的ID列表
        
        Returns:
            List[str]: 包含所有任务ID的列表
        """
        return [task_item.id for task_item in self.task_items]
