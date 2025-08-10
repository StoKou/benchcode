import json
import os
from datetime import datetime
from typing import Union
from constants.historyClass import (
    HistoryType, 
    HistorySimple, 
    HistoryDetail, 
    HistoryValid,
    HistorySimpleCollection,
    HistoryDetailCollection,
    HistoryValidCollection
)

class HistoryManager:
    def __init__(self, save_path: str = "./results", model_name: str = "unknown"):
        """
        初始化HistoryManager，创建三种类型的历史记录集合和保存路径
        
        Args:
            save_path: 保存文件的基础路径，默认为当前目录下的results文件夹
            model_name: 模型名称，用于创建子目录
        """
        self.simple_collection = HistorySimpleCollection(items=[])
        self.detail_collection = HistoryDetailCollection(items=[])
        self.valid_collection = HistoryValidCollection(items=[])
        self.base_save_path = save_path
        self.model_name = model_name
        
        # 确保基础保存路径存在
        os.makedirs(save_path, exist_ok=True)
        print(f"基础保存路径已初始化: {save_path}")
        
        # 创建模型目录
        self.save_path = os.path.join(save_path, model_name)
        print(f"实际保存路径设置为: {self.save_path}")
    
    def add_history(self, history_type: HistoryType, data: Union[HistorySimple, HistoryDetail, HistoryValid]):
        """
        根据历史记录类型添加数据到相应的集合中
        
        Args:
            history_type: 历史记录类型（HistoryType.SIMPLE, DETAIL, 或 VALID）
            data: 对应类型的历史记录数据
        """
        if history_type == HistoryType.SIMPLE:
            if isinstance(data, HistorySimple):
                self.simple_collection.items.append(data)
                # print(f"已添加简单历史记录: ID={data.id}")
            else:
                raise TypeError("当历史记录类型为SIMPLE时，数据必须是HistorySimple类型")
        
        elif history_type == HistoryType.DETAIL:
            if isinstance(data, HistoryDetail):
                self.detail_collection.items.append(data)
                # print(f"已添加详细历史记录: ID={data.id}")
            else:
                raise TypeError("当历史记录类型为DETAIL时，数据必须是HistoryDetail类型")
        
        elif history_type == HistoryType.VALID:
            if isinstance(data, HistoryValid):
                self.valid_collection.items.append(data)
                # print(f"已添加有效历史记录: ID={data.id}")
            else:
                raise TypeError("当历史记录类型为VALID时，数据必须是HistoryValid类型")
        
        else:
            raise ValueError(f"不支持的历史记录类型: {history_type}")
    
    def save_history(self):
        """
        根据保存路径分别保存三种类型的历史记录
        保存为result_simple.json, result_detail.json, result_valid.json
        
        Returns:
            dict: 包含保存结果的字典，键为文件类型，值为保存路径或错误信息
        """
        # 确保保存目录存在
        os.makedirs(self.save_path, exist_ok=True)
        
        save_results = {}
        
        print(f"正在保存到目录: {self.save_path}")
        print(f"模型名称: {self.model_name}")
        
        # 保存简单历史记录
        try:
            simple_file_path = os.path.join(self.save_path, "result_simple.json")
            simple_data = {
                "type": "simple",
                "count": len(self.simple_collection.items),
                "items": []
            }
            
            for item in self.simple_collection.items:
                simple_data["items"].append({
                    "id": item.id,
                    "result": item.result,
                    "input_token_count": item.input_token_count,
                    "output_token_count": item.output_token_count,
                    "latency": item.latency,
                    "interaction_log": item.interaction_log
                })
            
            with open(simple_file_path, 'w', encoding='utf-8') as f:
                json.dump(simple_data, f, ensure_ascii=False, indent=2)
            
            save_results["simple"] = simple_file_path
            print(f"简单历史记录已保存到: {simple_file_path}")
            
        except Exception as e:
            save_results["simple"] = f"保存失败: {str(e)}"
            print(f"保存简单历史记录时出错: {e}")
        
        # 保存详细历史记录
        try:
            detail_file_path = os.path.join(self.save_path, "result_detail.json")
            detail_data = {
                "type": "detail",
                "count": len(self.detail_collection.items),
                "items": []
            }
            
            for item in self.detail_collection.items:
                detail_data["items"].append({
                    "id": item.id
                })
            
            with open(detail_file_path, 'w', encoding='utf-8') as f:
                json.dump(detail_data, f, ensure_ascii=False, indent=2)
            
            save_results["detail"] = detail_file_path
            print(f"详细历史记录已保存到: {detail_file_path}")
            
        except Exception as e:
            save_results["detail"] = f"保存失败: {str(e)}"
            print(f"保存详细历史记录时出错: {e}")
        
        # 保存有效历史记录
        try:
            valid_file_path = os.path.join(self.save_path, "result_valid.json")
            valid_data = {
                "type": "valid",
                "count": len(self.valid_collection.items),
                "items": []
            }
            
            for item in self.valid_collection.items:
                valid_data["items"].append({
                    "id": item.id,
                    "valid": item.valid
                })
            
            with open(valid_file_path, 'w', encoding='utf-8') as f:
                json.dump(valid_data, f, ensure_ascii=False, indent=2)
            
            save_results["valid"] = valid_file_path
            print(f"有效历史记录已保存到: {valid_file_path}")
            
        except Exception as e:
            save_results["valid"] = f"保存失败: {str(e)}"
            print(f"保存有效历史记录时出错: {e}")
        
        return save_results
    
    def get_collection_summary(self):
        """
        获取所有集合的摘要信息
        
        Returns:
            dict: 包含各类型历史记录数量的字典
        """
        return {
            "simple_count": len(self.simple_collection.items),
            "detail_count": len(self.detail_collection.items),
            "valid_count": len(self.valid_collection.items)
        }
    
    def print_summary(self):
        """打印当前所有历史记录集合的摘要信息"""
        summary = self.get_collection_summary()
        print(f"\n=== HistoryManager 摘要 ===")
        print(f"模型名称: {self.model_name}")
        print(f"基础保存路径: {self.base_save_path}")
        print(f"实际保存路径: {self.save_path}")
        print(f"简单历史记录数量: {summary['simple_count']}")
        print(f"详细历史记录数量: {summary['detail_count']}")
        print(f"有效历史记录数量: {summary['valid_count']}")
        print(f"总计: {sum(summary.values())} 条历史记录")

def test_new_history_manager():
    """测试新的HistoryManager功能"""
    print("=== 测试新的 HistoryManager ===")
    
    # 初始化HistoryManager，指定保存路径和模型名称
    save_path = "/mnt/c/Users/A/codes/myprj/agentbench/code02/results"
    model_name = "gpt-4o-mini"
    manager = HistoryManager(save_path, model_name)
    
    # 打印初始状态
    manager.print_summary()
    
    print("\n=== 测试添加不同类型的历史记录 ===")
    
    # 测试添加简单历史记录
    print("\n--- 添加简单历史记录 ---")
    simple_history1 = HistorySimple(
        id="simple_001",
        result=["success", "completed"],
        input_token_count=[100, 150],
        output_token_count=[80, 120],
        latency=[0.5, 0.7],
        interaction_log="简单交互日志1"
    )
    
    simple_history2 = HistorySimple(
        id="simple_002",
        result=["success"],
        input_token_count=[200],
        output_token_count=[180],
        latency=[1.2],
        interaction_log="简单交互日志2"
    )
    
    simple_history3 = HistorySimple(
        id="simple_003",
        result=["failed", "retry", "success"],
        input_token_count=[150, 120, 130],
        output_token_count=[90, 85, 110],
        latency=[0.8, 0.6, 0.9],
        interaction_log="简单交互日志3"
    )
    
    manager.add_history(HistoryType.SIMPLE, simple_history1)
    manager.add_history(HistoryType.SIMPLE, simple_history2)
    manager.add_history(HistoryType.SIMPLE, simple_history3)
    
    # 测试添加详细历史记录
    print("\n--- 添加详细历史记录 ---")
    detail_history1 = HistoryDetail(id="detail_001")
    detail_history2 = HistoryDetail(id="detail_002")
    
    manager.add_history(HistoryType.DETAIL, detail_history1)
    manager.add_history(HistoryType.DETAIL, detail_history2)
    
    # 测试添加有效历史记录
    print("\n--- 添加有效历史记录 ---")
    valid_history1 = HistoryValid(id="valid_001")
    
    manager.add_history(HistoryType.VALID, valid_history1)
    
    # 打印添加后的摘要
    print("\n=== 添加数据后的摘要 ===")
    manager.print_summary()
    
    # 测试保存功能
    print("\n=== 测试保存功能 ===")
    save_results = manager.save_history()
    
    print("\n保存结果:")
    for file_type, result in save_results.items():
        print(f"{file_type}: {result}")
    
    # 验证保存的文件
    print("\n=== 验证保存的文件 ===")
    import os
    for file_type, file_path in save_results.items():
        if file_path.startswith("/"):  # 如果是成功保存的路径
            try:
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        print(f"{file_type} 文件大小: {len(content)} 字符")
                        print(f"{file_type} 文件内容预览:")
                        print(content[:200] + "..." if len(content) > 200 else content)
                        print()
                else:
                    print(f"{file_type} 文件不存在: {file_path}")
            except Exception as e:
                print(f"读取 {file_type} 文件时出错: {e}")
    
    # 测试错误情况
    print("\n=== 测试错误处理 ===")
    try:
        # 尝试用错误的数据类型
        manager.add_history(HistoryType.SIMPLE, detail_history1)
    except TypeError as e:
        print(f"正确捕获到类型错误: {e}")
    
    print("\n=== 新 HistoryManager 测试完成 ===")
    print("测试总结:")
    print("- 成功初始化了保存路径")
    print("- 成功添加了不同类型的历史记录")
    print("- 成功保存了三个不同的JSON文件")
    print("- 验证了类型检查和错误处理")

if __name__ == "__main__":
    # 运行新的测试
    test_new_history_manager()
    
    # 如果需要，也可以运行原来的测试
    # test_history_manager()
