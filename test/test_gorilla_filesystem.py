import json
from executer.local.GorillaFileSystemHandler import GorillaFileSystemHandler

def test_gorilla_filesystem():
    """测试Gorilla文件系统的基本操作"""
    
    # 初始配置 - 使用你提供的文件系统结构
    initial_config = {
        "root": {
            "workspace": {
                "type": "directory",
                "contents": {
                    "document": {
                        "type": "directory",
                        "contents": {
                            "final_report.pdf": {
                                "type": "file",
                                "content": "Year2024 This is the final report content including budget analysis and other sections."
                            },
                            "previous_report.pdf": {
                                "type": "file",
                                "content": "Year203 This is the previous report content with different budget analysis."
                            }
                        }
                    },
                    "archive": {
                        "type": "directory",
                        "contents": {}
                    }
                }
            }
        }
    }
    
    # 创建函数调用列表
    func_call_list = ["mkdir(dir_name='temp')"]
    
    try:
        # 初始化处理器
        print("正在初始化Gorilla文件系统处理器...")
        handler = GorillaFileSystemHandler(func_call_list, initial_config)
        
        # 执行函数调用
        print("正在执行mkdir操作...")
        results = handler.execute()
        
        # 输出执行结果
        print("执行结果:")
        for i, result in enumerate(results):
            print(f"  {i+1}. {result}")
        
        # 导出配置
        print("\n正在导出配置...")
        exported_config = handler.export_config()
        
        # 格式化输出导出的配置
        print("导出的配置:")
        print(json.dumps(exported_config, ensure_ascii=False, indent=2))
        
        return exported_config
        
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        return None

if __name__ == "__main__":
    test_gorilla_filesystem() 