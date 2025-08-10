from typing import List, Any

class BaseScheduler:
    """
    基础调度器类
    """
    
    def __init__(self):
        """
        初始化DataExamples列表
        """
        self.data_examples: List[Any] = []
    
    def add_task(self, data_example: Any):
        """
        添加任务
        
        Args:
            data_example: 数据示例对象
        """
        pass
    
    def change_task(self, index: int, data_example: Any):
        """
        修改任务（可选实现）
        
        Args:
            index: 任务索引
            data_example: 新的数据示例对象
        """
        pass
    
    def get_task(self, index: int):
        """
        获取任务
        
        Args:
            index: 任务索引
            
        Returns:
            对应索引的数据示例对象
        """
        pass
