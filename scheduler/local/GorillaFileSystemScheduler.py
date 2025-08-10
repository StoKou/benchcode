from scheduler.base_scheduler import BaseScheduler
from typing import Any

class GorillaFileSystemScheduler(BaseScheduler):
    """
    文件系统调度器，继承自BaseScheduler
    """
    
    def __init__(self):
        """
        初始化文件系统调度器
        """
        super().__init__()
    
    def add_task(self, data_example: Any):
        """
        在DataExamples中添加Dataexample
        
        Args:
            data_example: 数据示例对象
        """
        self.data_examples.append(data_example)
    
    def get_task(self, index: int):
        """
        根据index返回对应的Dataexample
        
        Args:
            index: 任务索引
            
        Returns:
            对应索引的数据示例对象
        """
        if 0 <= index < len(self.data_examples):
            return self.data_examples[index]
        else:
            raise IndexError(f"索引 {index} 超出范围，当前任务数量: {len(self.data_examples)}")
