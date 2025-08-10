
from scheduler.base_scheduler import BaseScheduler
from typing import Any

class VehicleControlAPIScheduler(BaseScheduler):
    """
    车辆控制API调度器，继承自BaseScheduler
    """
    
    def __init__(self):
        super().__init__()
    
    def add_task(self, data_example: Any):
        self.data_examples.append(data_example)
    
    def get_task(self, index: int):
        if 0 <= index < len(self.data_examples):
            return self.data_examples[index]
        else:
            raise IndexError(f"索引 {index} 超出范围，当前任务数量: {len(self.data_examples)}")