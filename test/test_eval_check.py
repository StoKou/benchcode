import json
import sys
import os

# 添加父目录到路径，以便导入模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval.utils_check import eval_extract_task_content

def test_eval_extract_task_content():
    """测试eval_extract_task_content函数"""
    
    # 构造测试数据，基于你提供的JSON结构
    test_json = {
        "id": "Data Structure & Collection Management_2#file_2",
        "valid": {
            "raw_data": [
                {
                    "id": "Data Structure & Collection Management_2",
                    "question": "Given a fraction 3/4, simplify it and then combine each character of the simplified fraction with the string 'hello'.",
                    "involved_classes": [
                        "Data Structure & Collection Management"
                    ],
                    "ground_truth": [
                        "get_simplified_fraction(numerator=3, denominator=4)",
                        "combine_characters(a='3/4', b='hello')"
                    ],
                    "initial_config": {},
                    "final_config": {},
                    "result": "3h/e4llo"
                },
                {
                    "id": "file_2",
                    "question": "Compare 'version_A.log' and 'version_B.log' in the 'archive' directory by generating a 'delta.log' file containing their differences, then relocate this file to the parent directory.",
                    "involved_classes": [
                        "GorillaFileSystem"
                    ],
                    "ground_truth": [
                        "cd(folder='archive')",
                        "diff(file_name1='version_A.log', file_name2='version_B.log')",
                        "echo(content='- 2024-04-01 09:12:34 INFO Service started on port 8080\\n+ 2024-04-01 09:12:34 INFO Service started on port 9090', file_name='delta.log')",
                        "mv(source='delta.log', destination='..')"
                    ],
                    "initial_config": {
                        "GorillaFileSystem": {
                            "root": {
                                "workspace": {
                                    "type": "directory",
                                    "contents": {
                                        "archive": {
                                            "type": "directory",
                                            "contents": {
                                                "version_A.log": {
                                                    "type": "file",
                                                    "content": "2024-04-01 09:12:34 INFO Service started on port 8080"
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "final_config": {}
                }
            ],
            "valid_data": {
                "current_model_response_extract": [
                    {
                        "file_2": [
                            "diff(file_name1=\"archive/version_A.log\", file_name2=\"archive/version_B.log\")",
                            "cat(file_name=\"delta.log\")",
                            "mv(source=\"archive/delta.log\", destination=\"delta.log\")",
                            "mv(source=\"delta.log\", destination=\"../delta.log\")"
                        ]
                    },
                    {
                        "Data Structure & Collection Management_2": [
                            "get_simplified_fraction(denominator=4, numerator=3)",
                            "combine_characters(a=\"3/4\", b=\"hello\")",
                            "convert_to_float_or_string(input_string=\"3/4\")"
                        ]
                    }
                ]
            }
        }
    }
    
    print("=== 测试 eval_extract_task_content 函数 ===")
    print("\n输入数据概览:")
    print(f"- raw_data 长度: {len(test_json['valid']['raw_data'])}")
    print(f"- current_model_response_extract 长度: {len(test_json['valid']['valid_data']['current_model_response_extract'])}")
    
    # 调用函数
    result = eval_extract_task_content(test_json)
    
    print(f"\n输出结果长度: {len(result)}")
    print("\n=== 解析后的内容详情 ===")
    
    for i, item in enumerate(result):
        print(f"\n--- 项目 {i+1} ---")
        print(f"ID: {item['id']}")
        print(f"Involved Class: {item['involved_class']}")
        print(f"Ground Truth ({len(item['ground_truth'])} 项):")
        for j, gt in enumerate(item['ground_truth']):
            print(f"  {j+1}. {gt}")
        
        print(f"Model Response ({len(item['model_response'])} 项):")
        for j, mr in enumerate(item['model_response']):
            print(f"  {j+1}. {mr}")
        
        print(f"Initial Config: {item['initial_config']}")
        
        print("-" * 50)
    
    # 验证结果的基本正确性
    assert len(result) == 2, f"期望返回2个项目，实际返回{len(result)}个"
    assert result[0]['id'] == "Data Structure & Collection Management_2"
    assert result[1]['id'] == "file_2"
    
    print("\n✅ 测试通过！函数正常工作。")
    
    return result

if __name__ == "__main__":
    test_eval_extract_task_content()
