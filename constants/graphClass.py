from dataclasses import dataclass, field
from typing import List, Optional, Dict


# 返回图节点格式的数据类
@dataclass
class ReturnGraphNode:
    """返回图节点格式的数据类"""
    id_mark: str
    func_mark: str

@dataclass
class ReturnGraphList:
    """返回图列表格式的数据类"""
    nodes: List[ReturnGraphNode] = field(default_factory=list)

# 图函数节点格式的数据类
@dataclass
class GraphFuncNode:
    """图函数节点格式的数据类"""
    func_mark: str
    time: int
    over_status: bool

# 图任务节点格式的数据类
@dataclass
class GraphTaskNode:
    """图任务节点格式的数据类"""
    id_mark: str
    nodes: List[GraphFuncNode] = field(default_factory=list)
    
    def add_graph_func_node(self, func_mark: str, time: int, over_status: bool):
        """添加GraphFuncNode功能"""
        node = GraphFuncNode(func_mark=func_mark, time=time, over_status=over_status)
        self.nodes.append(node)
    
    def modify_func_time(self, func_mark: str, new_time: int):
        """修改GraphFuncNode的time功能"""
        for node in self.nodes:
            if node.func_mark == func_mark:
                node.time = new_time
                break
    
    def modify_func_over_status(self, func_mark: str, new_status: bool):
        """修改GraphFuncNode的over_status功能"""
        for node in self.nodes:
            if node.func_mark == func_mark:
                node.over_status = new_status
                break
    
    def check_task_status(self) -> bool:
        """按顺序遍历GraphNode节点，over_status全部为True返回True，否则返回False"""
        for node in self.nodes:
            if not node.over_status:
                return False
        return True
    
    def get_func_time(self, func_mark: str) -> Optional[int]:
        """检索找到然后返回时间"""
        for node in self.nodes:
            if node.func_mark == func_mark:
                return node.time
        return None
    
    def get_func_over_status(self, func_mark: str) -> Optional[bool]:
        """检索找到返回状态"""
        for node in self.nodes:
            if node.func_mark == func_mark:
                return node.over_status
        return None

# 图收集器格式的数据类
@dataclass
class GraphCollector:
    """图收集器格式的数据类"""
    tasks: List[GraphTaskNode] = field(default_factory=list)
    min_time: int = 1
    max_time: int = 2
    
    def _random_time(self, min_time: int, max_time: int) -> int:
        """私有函数，随机返回一个time"""
        import random
        return random.randint(min_time, max_time)
    
    def add_graph_task_or_func(self, id_mark: str, func_mark: str):
        """添加GraphTaskOrFunc功能"""
        # 查找是否存在对应的GraphTaskNode
        task_node = None
        for task in self.tasks:
            if task.id_mark == id_mark:
                task_node = task
                break
        
        # 如果id_mark不存在，创建新的GraphTaskNode
        if task_node is None:
            task_node = GraphTaskNode(id_mark=id_mark)
            self.tasks.append(task_node)
        
        # 检查func_mark是否已存在
        func_exists = any(node.func_mark == func_mark for node in task_node.nodes)
        
        # 如果func_mark不存在，添加新的GraphFuncNode
        if not func_exists:
            random_time = self._random_time(self.min_time, self.max_time)
            task_node.add_graph_func_node(func_mark=func_mark, time=random_time, over_status=False)
    
    def modify_graph_task_time(self, id_mark: str, func_mark: str, new_time: int):
        """修改GraphTaskTime"""
        for task in self.tasks:
            if task.id_mark == id_mark:
                task.modify_func_time(func_mark, new_time)
                break
    
    def modify_graph_task_over_status(self, id_mark: str, func_mark: str, new_status: bool):
        """修改GraphTaskOverStatus"""
        for task in self.tasks:
            if task.id_mark == id_mark:
                task.modify_func_over_status(func_mark, new_status)
                break
    
    def update_one_task(self, id_mark: str) -> Optional[ReturnGraphNode]:
        """更新一个任务"""
        for task in self.tasks:
            if task.id_mark == id_mark:
                for node in task.nodes:
                    if node.over_status:  # 已完成的函数跳过
                        continue
                    else:  # 未完成的函数
                        node.time -= 1
                        if node.time == 0:
                            node.over_status = True  # 时间到0时设为True表示完成
                            return ReturnGraphNode(id_mark=id_mark, func_mark=node.func_mark)
                break
        return None
    
    def update_tasks(self) -> Optional[ReturnGraphList]:
        """更新所有任务"""
        result_list = ReturnGraphList()
        
        for task in self.tasks:
            result = self.update_one_task(task.id_mark)
            if result:
                result_list.nodes.append(result)
        
        return result_list if result_list.nodes else None
    
    def check_one_task(self, id_mark: str) -> bool:
        """检查一个任务是否完成"""
        for task in self.tasks:
            if task.id_mark == id_mark:
                return task.check_task_status()
        return False
    
    def check_tasks(self) -> bool:
        """检查所有任务是否完成"""
        for task in self.tasks:
            if not task.check_task_status():
                return False
        return True
    
    def get_one_task_time(self, id_mark: str) -> Dict[str, int]:
        """获取一个任务的时间信息"""
        result = {}
        for task in self.tasks:
            if task.id_mark == id_mark:
                for node in task.nodes:
                    result[node.func_mark] = node.time
                break
        return result
    
    def get_one_task_over_status(self, id_mark: str) -> Dict[str, bool]:
        """获取一个任务的over_status信息"""
        result = {}
        for task in self.tasks:
            if task.id_mark == id_mark:
                for node in task.nodes:
                    result[node.func_mark] = node.over_status
                break
        return result
    
    def get_tasks_time(self) -> Dict[str, Dict[str, int]]:
        """获取所有任务的时间信息"""
        result = {}
        for task in self.tasks:
            result[task.id_mark] = self.get_one_task_time(task.id_mark)
        return result
    
    def get_tasks_over_status(self) -> Dict[str, Dict[str, bool]]:
        """获取所有任务的over_status信息"""
        result = {}
        for task in self.tasks:
            result[task.id_mark] = self.get_one_task_over_status(task.id_mark)
        return result
    
    def get_func_time(self, func_mark: str) -> Optional[int]:
        """根据func_mark查找所有任务的所有函数，返回对应的时间"""
        for task in self.tasks:
            for node in task.nodes:
                if node.func_mark == func_mark:
                    return node.time
        return None

def test_graph_collector():
    """测试GraphCollector类的所有功能"""
    print("=" * 60)
    print("GraphCollector 测试开始")
    print("=" * 60)
    
    # 创建GraphCollector实例
    collector = GraphCollector(min_time=3, max_time=5)  # 设置较大的时间范围便于观察
    print(f"创建GraphCollector实例: min_time={collector.min_time}, max_time={collector.max_time}")
    print()
    
    # 测试数据 - 只使用一个任务
    id_mark1 = "17497975633"
    func_mark1_1 = "17497975635989413"  # task1的第一个函数
    func_mark1_2 = "17497975635989414"  # task1的第二个函数
    func_mark1_3 = "17497975635989415"  # task1的第三个函数
    
    # 跟踪任务的函数添加状态
    task1_func_added = [False, False, False]  # [第一个函数, 第二个函数, 第三个函数]
    
    # 初始添加：添加第一个函数
    print("1. 初始添加第一个函数")
    print(f"  为任务 {id_mark1} 添加函数 {func_mark1_1}")
    collector.add_graph_task_or_func(id_mark1, func_mark1_1)
    task1_func_added[0] = True
    
    # 显示初始状态
    print("\n初始状态:")
    times = collector.get_tasks_time()
    status = collector.get_tasks_over_status()
    for task, funcs in times.items():
        print(f"  任务 {task}:")
        for func, time in funcs.items():
            func_status = status[task][func]
            status_str = "已完成" if func_status else "进行中"
            print(f"    函数 {func}: 时间={time} ({status_str})")
    print()
    
    # 循环运行update_tasks
    print("2. 循环运行update_tasks，测试在time不为0时重复添加函数")
    update_count = 0
    
    while not collector.check_tasks():
        update_count += 1
        print(f"--- 第 {update_count} 次更新 ---")
        
        # 在每次更新前，测试重复添加当前正在执行的函数
        current_times = collector.get_tasks_time()
        current_status = collector.get_tasks_over_status()
        
        print("更新前状态:")
        for task, funcs in current_times.items():
            print(f"  任务 {task}:")
            for func, time in funcs.items():
                func_status = current_status[task][func]
                status_str = "已完成" if func_status else "进行中"
                print(f"    函数 {func}: 时间={time} ({status_str})")
                
                # 如果函数正在执行中（time > 0 且 over_status = False），测试重复添加
                if not func_status and time > 0:
                    print(f"    -> 测试重复添加正在执行的函数 {func} (当前时间={time})")
                    collector.add_graph_task_or_func(id_mark1, func)
                    print("    -> 重复添加应该被忽略")
        
        # 调用update_tasks
        update_results = collector.update_tasks()
        
        # 打印返回结果
        print("\nupdate_tasks返回结果:")
        if update_results:
            print(f"  返回对象: {update_results}")
            print(f"  节点数量: {len(update_results.nodes)}")
            for j, node in enumerate(update_results.nodes):
                print(f"    节点{j+1}: id_mark='{node.id_mark}', func_mark='{node.func_mark}'")
                
                # 检查完成的函数，立即添加下一个函数
                if node.id_mark == id_mark1:
                    if node.func_mark == func_mark1_1 and not task1_func_added[1]:
                        print(f"    -> 第一个函数完成，立即添加第二个函数 {func_mark1_2}")
                        collector.add_graph_task_or_func(id_mark1, func_mark1_2)
                        task1_func_added[1] = True
                        
                    elif node.func_mark == func_mark1_2 and not task1_func_added[2]:
                        print(f"    -> 第二个函数完成，立即添加第三个函数 {func_mark1_3}")
                        collector.add_graph_task_or_func(id_mark1, func_mark1_3)
                        task1_func_added[2] = True
        else:
            print("  返回: None (无函数完成)")
        
        # 显示更新后的状态
        updated_times = collector.get_tasks_time()
        updated_status = collector.get_tasks_over_status()
        
        print("\n更新后状态:")
        for task, funcs in updated_times.items():
            print(f"  任务 {task}:")
            for func, time in funcs.items():
                func_status = updated_status[task][func]
                status_str = "已完成" if func_status else "进行中"
                print(f"    函数 {func}: 时间={time} ({status_str})")
        
        print(f"\n任务完成情况:")
        task_complete = collector.check_one_task(id_mark1)
        print(f"  任务 {id_mark1}: {'已完成' if task_complete else '进行中'}")
        
        all_complete = collector.check_tasks()
        print(f"\n所有任务是否完成: {all_complete}")
        
        # 显示函数添加状态
        print(f"\n函数添加状态:")
        print(f"  任务 {id_mark1}: 第一个函数={'已添加' if task1_func_added[0] else '未添加'}, 第二个函数={'已添加' if task1_func_added[1] else '未添加'}, 第三个函数={'已添加' if task1_func_added[2] else '未添加'}")
        
        print("-" * 50)
        print()
        
        # 防止无限循环（安全措施）
        if update_count > 30:
            print("警告: 更新次数超过30次，停止测试以防无限循环")
            break
    
    # 最终状态
    print("3. 最终状态")
    print(f"总共进行了 {update_count} 次更新")
    print("所有任务已完成!")
    
    final_times = collector.get_tasks_time()
    final_status = collector.get_tasks_over_status()
    
    print("\n最终任务时间状态:")
    for task, funcs in final_times.items():
        print(f"  任务 {task}:")
        for func, time in funcs.items():
            func_status = final_status[task][func]
            status_str = "已完成" if func_status else "进行中"
            print(f"    函数 {func}: 时间={time} ({status_str})")
    
    print("\n最终任务完成情况:")
    task_complete = collector.check_one_task(id_mark1)
    print(f"  任务 {id_mark1}: {'已完成' if task_complete else '进行中'}")
    
    print("\n最终函数添加状态:")
    print(f"  任务 {id_mark1}: 第一个函数={'已添加' if task1_func_added[0] else '未添加'}, 第二个函数={'已添加' if task1_func_added[1] else '未添加'}, 第三个函数={'已添加' if task1_func_added[2] else '未添加'}")
    
    print("=" * 60)
    print("GraphCollector 测试结束")
    print("=" * 60)

if __name__ == "__main__":
    test_graph_collector()
