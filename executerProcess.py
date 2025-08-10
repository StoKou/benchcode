from dataclasses import dataclass, field
from typing import Optional, List
from constants.baseClass import ExecuteFunc, ToolResponse, ToolResponses, ToolResponseStatus
from constants.graphClass import GraphCollector, ReturnGraphList, ReturnGraphNode


class executerProcess:
    def __init__(self, min_time: int = 1, max_time: int = 2):
        """初始化executerProcess"""
        self.min_time = min_time
        self.max_time = max_time
        self.graph_collector = GraphCollector(min_time=min_time, max_time=max_time)
    
    def process_ExecuteFunc(self, execute_func: ExecuteFunc) -> ToolResponses:
        """处理ExecuteFunc，返回ToolResponses"""
        try:
            tool_responses = ToolResponses(responses=[])
            
            # 先调用update_tasks
            update_results = self.graph_collector.update_tasks()
            
            if update_results and update_results.nodes:
                # 把返回结果填充到ToolResponse
                for node in update_results.nodes:
                    finished_response = ToolResponse(
                        id="",  # 从update_tasks返回的节点没有id信息
                        id_mark=node.id_mark,
                        func="",  # 从update_tasks返回的节点没有func信息
                        func_mark=node.func_mark,
                        status=ToolResponseStatus.FINISHED,
                        response=""
                    )
                    tool_responses.responses.append(finished_response)
            
            # 再调用add_graph_task_or_func
            self.graph_collector.add_graph_task_or_func(execute_func.id_mark, execute_func.func_mark)
            
            # 调用get_func_time查看时间
            func_time = self.graph_collector.get_func_time(execute_func.func_mark)
            
            if func_time is not None:
                # 创建ToolResponse
                if func_time == 0:
                    # 时间为0，状态为FINISHED
                    tool_response = ToolResponse(
                        id=execute_func.id,
                        id_mark=execute_func.id_mark,
                        func=execute_func.func,
                        func_mark=execute_func.func_mark,
                        status=ToolResponseStatus.FINISHED,
                        response=""
                    )
                else:
                    # 时间>0，状态为WAIT
                    tool_response = ToolResponse(
                        id=execute_func.id,
                        id_mark=execute_func.id_mark,
                        func=execute_func.func,
                        func_mark=execute_func.func_mark,
                        status=ToolResponseStatus.WAIT,
                        response=""
                    )
                
                tool_responses.responses.append(tool_response)
            
            return tool_responses
            
        except Exception as e:
            print(f"Error in process_ExecuteFunc: {e}")
            # 返回空的ToolResponses
            return ToolResponses(responses=[])


def test_executer_process():
    """测试executerProcess - 按照指定的交互顺序"""
    print("=" * 80)
    print("executerProcess 测试开始")
    print("=" * 80)
    
    # 创建executerProcess实例，时间范围(3,5)
    executer = executerProcess(min_time=3, max_time=5)
    print(f"创建executerProcess实例: min_time={executer.min_time}, max_time={executer.max_time}")
    print()
    
    # 定义任务和函数
    task_A = "task_A_17497975633"
    task_B = "task_B_17497975634"
    task_C = "task_C_17497975635"
    
    # 定义函数
    task_A_func1 = ExecuteFunc(
        id="A_func1",
        id_mark=task_A,
        func='cd(folder="ProjectA")',
        func_mark="A_func1_mark"
    )
    
    task_B_func1 = ExecuteFunc(
        id="B_func1",
        id_mark=task_B,
        func='cd(folder="ProjectB")',
        func_mark="B_func1_mark"
    )
    
    task_C_func1 = ExecuteFunc(
        id="C_func1",
        id_mark=task_C,
        func='cd(folder="ProjectC")',
        func_mark="C_func1_mark"
    )
    
    task_A_func2 = ExecuteFunc(
        id="A_func2",
        id_mark=task_A,
        func='ls()',
        func_mark="A_func2_mark"
    )
    
    def print_graph_status():
        """打印当前图状态"""
        print("当前图状态:")
        times = executer.graph_collector.get_tasks_time()
        status = executer.graph_collector.get_tasks_over_status()
        for task, funcs in times.items():
            print(f"  任务 {task}:")
            for func, time in funcs.items():
                func_status = status[task][func]
                status_str = "已完成" if func_status else "进行中"
                print(f"    函数 {func}: 时间={time} ({status_str})")
        print()
    
    def process_and_update(execute_func, step_name):
        """处理函数并更新"""
        print(f"--- {step_name} ---")
        print(f"处理函数: {execute_func.func} (id_mark: {execute_func.id_mark}, func_mark: {execute_func.func_mark})")
        
        # 先进行交互
        result = executer.process_ExecuteFunc(execute_func)
        print(f"交互结果: {len(result.responses)}个响应")
        if result.responses:
            for i, response in enumerate(result.responses):
                print(f"  响应{i+1}: id={response.id}, id_mark={response.id_mark}, func_mark={response.func_mark}, status={response.status.name}")
        
        print_graph_status()
        
        # 再进行update
        print("执行update_tasks:")
        update_results = executer.graph_collector.update_tasks()
        if update_results and update_results.nodes:
            print(f"update结果: {len(update_results.nodes)}个函数完成")
            for node in update_results.nodes:
                print(f"  完成函数: id_mark={node.id_mark}, func_mark={node.func_mark}")
        else:
            print("update结果: 无函数完成")
        
        print_graph_status()
        print("-" * 60)
        print()
    
    # 按照指定顺序执行
    print("=" * 60)
    print("开始按顺序执行")
    print("=" * 60)
    
    # 1. 任务A的func1
    process_and_update(task_A_func1, "步骤1: 任务A的func1")
    
    # 2. 任务B的func1
    process_and_update(task_B_func1, "步骤2: 任务B的func1")
    
    # 3. 任务C的func1
    process_and_update(task_C_func1, "步骤3: 任务C的func1")
    
    # 4. 任务A的func1 (重复)
    process_and_update(task_A_func1, "步骤4: 任务A的func1 (重复)")
    
    # 5. 任务A的func2
    process_and_update(task_A_func2, "步骤5: 任务A的func2")
    
    # 继续update直到所有任务完成
    print("=" * 60)
    print("继续update直到所有任务完成")
    print("=" * 60)
    
    update_count = 0
    while not executer.graph_collector.check_tasks():
        update_count += 1
        print(f"--- 额外update {update_count} ---")
        
        update_results = executer.graph_collector.update_tasks()
        if update_results and update_results.nodes:
            print(f"update结果: {len(update_results.nodes)}个函数完成")
            for node in update_results.nodes:
                print(f"  完成函数: id_mark={node.id_mark}, func_mark={node.func_mark}")
        else:
            print("update结果: 无函数完成")
        
        print_graph_status()
        
        # 防止无限循环
        if update_count > 20:
            print("警告: update次数超过20次，停止测试")
            break
    
    # 最终状态
    print("=" * 60)
    print("最终状态")
    print("=" * 60)
    
    final_times = executer.graph_collector.get_tasks_time()
    final_status = executer.graph_collector.get_tasks_over_status()
    
    print("最终图状态:")
    for task, funcs in final_times.items():
        print(f"  任务 {task}:")
        for func, time in funcs.items():
            func_status = final_status[task][func]
            status_str = "已完成" if func_status else "进行中"
            print(f"    函数 {func}: 时间={time} ({status_str})")
    
    print("\n任务完成情况:")
    for task in [task_A, task_B, task_C]:
        task_complete = executer.graph_collector.check_one_task(task)
        print(f"  {task}: {'已完成' if task_complete else '进行中'}")
    
    all_complete = executer.graph_collector.check_tasks()
    print(f"\n所有任务是否完成: {all_complete}")
    
    print("=" * 80)
    print("executerProcess 测试结束")
    print("=" * 80)


if __name__ == "__main__":
    test_executer_process()
