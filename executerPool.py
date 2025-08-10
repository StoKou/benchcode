from typing import List, Optional
from dataclasses import dataclass
from constants.executer_config import EXECUTER_CONFIG_MAPPING
import random
import json

@dataclass
class ExecuterPoolItem:
    """执行器池中的项目"""
    id: str
    executer_config: object
    handler_instance: object


class ExecuterPool:
    """执行器池管理类"""
    
    def __init__(self):
        """初始化执行器池"""
        self.executerPool: List[ExecuterPoolItem] = []
    
    def add_executer(self, id: str, executer_name: str, initial_config: dict):
        """
        添加执行器到池中
        
        Args:
            id: 执行器唯一标识
            executer_name: 执行器名称
            initial_config: 初始化配置
        """
        # 检查ID是否已存在
        if self._find_executer_by_id(id):
            raise ValueError(f"执行器ID '{id}' 已存在")
        
        # 从配置映射中获取执行器配置
        if executer_name not in EXECUTER_CONFIG_MAPPING:
            raise ValueError(f"未找到执行器配置: {executer_name}")
        
        executer_config = EXECUTER_CONFIG_MAPPING[executer_name]
        
        # 创建处理器实例并初始化
        handler_instance = executer_config.executer_handler(
            func_call_list=[],  # 初始化时为空列表
            initial_config=initial_config
        )
        
        # 调用初始化配置
        handler_instance._init_config()
        
        # 创建执行器池项目并添加到池中
        pool_item = ExecuterPoolItem(
            id=id,
            executer_config=executer_config,
            handler_instance=handler_instance
        )
        
        self.executerPool.append(pool_item)
    
    def execute_func(self, id: str, func_call_list: List[str]) -> List[str]:
        """
        执行函数调用
        
        Args:
            id: 执行器ID
            func_call_list: 函数调用字符串列表
            
        Returns:
            List[str]: 执行结果列表
        """
        # 在执行器池中查找对应的执行器
        pool_item = self._find_executer_by_id(id)
        if not pool_item:
            raise ValueError(f"未找到ID为 '{id}' 的执行器")
        
        # 调用handler的_execute_funcs方法执行函数
        return pool_item.handler_instance._execute_funcs(func_call_list)
    
    def _find_executer_by_id(self, id: str) -> Optional[ExecuterPoolItem]:
        """
        根据ID查找执行器
        
        Args:
            id: 执行器ID
            
        Returns:
            Optional[ExecuterPoolItem]: 找到的执行器项目，未找到则返回None
        """
        for item in self.executerPool:
            if item.id == id:
                return item
        return None
    
    def remove_executer(self, id: str) -> bool:
        """
        从池中移除执行器
        
        Args:
            id: 执行器ID
            
        Returns:
            bool: 是否成功移除
        """
        for i, item in enumerate(self.executerPool):
            if item.id == id:
                self.executerPool.pop(i)
                return True
        return False
    
    def list_executers(self) -> List[str]:
        """
        获取所有执行器ID列表
        
        Returns:
            List[str]: 执行器ID列表
        """
        return [item.id for item in self.executerPool]

    def export_config(self, id: str) -> dict:
        """
        导出指定执行器的配置
        
        Args:
            id: 执行器ID
            
        Returns:
            dict: 执行器的当前配置
            
        Raises:
            ValueError: 当找不到指定ID的执行器时抛出
        """
        # 在执行器池中查找对应的执行器
        pool_item = self._find_executer_by_id(id)
        if not pool_item:
            raise ValueError(f"未找到ID为 '{id}' 的执行器")
        
        # 调用handler的export_config方法导出配置
        return pool_item.handler_instance.export_config()

    def export_all_configs(self) -> dict:
        """
        导出所有执行器的配置
        
        Returns:
            dict: 所有执行器的配置，格式为 {id: {id: id, final_config: config}}
        """
        all_configs = {}
        for item in self.executerPool:
            try:
                config = item.handler_instance.export_config()
                all_configs[item.id] = {
                    "id": item.id,
                    "final_config": config
                }
            except Exception as e:
                all_configs[item.id] = {
                    "id": item.id,
                    "final_config": {"error": f"导出配置失败: {str(e)}"}
                }
        
        return all_configs


def test_executer_pool():
    """测试ExecuterPool的功能"""
    
    # 创建执行器池
    pool = ExecuterPool()
    
    # 测试配置 - 基于您提供的文件系统结构
    initial_config = {
        "root": {
            "alex": {
                "type": "directory",
                "contents": {
                    "workspace": {
                        "type": "directory",
                        "contents": {
                            "log.txt": {
                                "type": "file",
                                "content": "This is a log file. No errors found. Another line. Yet another line. Error: Something went wrong. Final line."
                            },
                            "archive": {
                                "type": "directory",
                                "contents": {}
                            },
                            ".hidden_file": {
                                "type": "file",
                                "content": "This is a hidden file."
                            }
                        }
                    },
                    "SuperResearch": {
                        "type": "directory",
                        "contents": {
                            "findings_report.txt": {
                                "type": "file",
                                "content": "Research findings document"
                            }
                        }
                    },
                    "WebDevProjects": {
                        "type": "directory",
                        "contents": {
                            "project1": {
                                "type": "directory",
                                "contents": {}
                            }
                        }
                    }
                }
            }
        }
    }
    
    # 随机生成几个执行器ID
    executer_ids = ["fs_001", "fs_002", "fs_003", "fs_004"]
    
    # 为每个ID添加执行器
    print("=== 添加执行器 ===")
    for exec_id in executer_ids:
        try:
            pool.add_executer(
                id=exec_id,
                executer_name="GorillaFileSystem",
                initial_config=initial_config
            )
            print(f"✓ 成功添加执行器: {exec_id}")
        except Exception as e:
            print(f"✗ 添加执行器 {exec_id} 失败: {e}")
    
    # 不同的函数调用列表
    func_call_lists = {
        "basic_navigation": [
            'ls()',
            'pwd()',
            'cd(folder="alex")',
            'ls()',
            'pwd()'
        ],
        "file_operations": [
            'cd(folder="alex")',
            'cd(folder="workspace")',
            'touch(file_name="new_file.txt")',
            'echo(content="Hello World!", file_name="new_file.txt")',
            'ls()'
        ],
        "workspace_modifications": [
            'cd(folder="alex")',
            'cd(folder="workspace")',
            'mkdir(dir_name="test_dir")',
            'cd(folder="test_dir")',
            'touch(file_name="test.txt")',
            'echo(content="Test content", file_name="test.txt")',
            'pwd()'
        ],
        "project_setup": [
            'cd(folder="alex")',
            'cd(folder="WebDevProjects")',
            'cd(folder="project1")',
            'touch(file_name="index.html")',
            'echo(content="<html><body>Hello</body></html>", file_name="index.html")',
            'touch(file_name="style.css")',
            'pwd()'
        ]
    }
    
    # 随机为每个执行器分配不同的函数调用列表并执行修改操作
    print("\n=== 执行函数调用（修改文件系统状态）===")
    func_list_names = list(func_call_lists.keys())
    
    for exec_id in executer_ids:
        # 随机选择一个函数调用列表
        selected_list_name = random.choice(func_list_names)
        selected_func_calls = func_call_lists[selected_list_name]
        
        print(f"\n--- 执行器 {exec_id} 执行 {selected_list_name} ---")
        print(f"函数调用列表: {selected_func_calls}")
        
        try:
            results = pool.execute_func(exec_id, selected_func_calls)
            
            print("执行结果:")
            for i, (func_call, result) in enumerate(zip(selected_func_calls, results)):
                print(f"  {i+1}. {func_call} -> {result}")
                
        except Exception as e:
            print(f"✗ 执行失败: {e}")
    
    # 测试导出配置功能
    print(f"\n=== 测试导出配置功能 ===")
    
    # 测试导出单个执行器配置
    test_id = random.choice(executer_ids)
    print(f"\n--- 导出执行器 {test_id} 的配置 ---")
    try:
        config = pool.export_config(test_id)
        print(f"执行器 {test_id} 的配置:")
        print(json.dumps(config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"✗ 导出配置失败: {e}")
    
    # 测试导出所有执行器配置
    print(f"\n--- 导出所有执行器的配置 ---")
    try:
        all_configs = pool.export_all_configs()
        print("所有执行器的配置:")
        for exec_id, config in all_configs.items():
            print(f"\n执行器 {exec_id}:")
            if "error" in config:
                print(f"  错误: {config['error']}")
            else:
                print(json.dumps(config, ensure_ascii=False, indent=2)[:500] + "..." if len(json.dumps(config, ensure_ascii=False, indent=2)) > 500 else json.dumps(config, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"✗ 导出所有配置失败: {e}")
    
    # 测试导出不存在的执行器配置
    print(f"\n--- 测试导出不存在的执行器配置 ---")
    try:
        config = pool.export_config("non_existent_id")
        print("不应该到达这里")
    except ValueError as e:
        print(f"✓ 正确捕获错误: {e}")
    except Exception as e:
        print(f"✗ 意外错误: {e}")
    
    # 测试列出所有执行器
    print(f"\n=== 当前执行器列表 ===")
    print(f"执行器ID列表: {pool.list_executers()}")
    
    # 测试移除执行器
    print(f"\n=== 移除执行器测试 ===")
    remove_id = random.choice(executer_ids)
    if pool.remove_executer(remove_id):
        print(f"✓ 成功移除执行器: {remove_id}")
    else:
        print(f"✗ 移除执行器失败: {remove_id}")
    
    print(f"移除后的执行器列表: {pool.list_executers()}")
    
    # 验证移除的执行器无法导出配置
    print(f"\n--- 验证移除的执行器无法导出配置 ---")
    try:
        config = pool.export_config(remove_id)
        print("不应该到达这里")
    except ValueError as e:
        print(f"✓ 正确捕获错误: {e}")
    except Exception as e:
        print(f"✗ 意外错误: {e}")


if __name__ == "__main__":
    # 设置随机种子以获得可重现的结果（可选）
    random.seed(42)
    
    print("开始测试ExecuterPool...")
    test_executer_pool()
    print("\n测试完成!")