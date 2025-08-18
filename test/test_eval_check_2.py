import sys
import os
sys.path.append('/home/sk/code02')
from eval.utils_check import eval_extract_file_content, classify_result
from typing import List, Dict, Any



def main():
    # 目标文件路径
    file_path = "/home/sk/code02/results/0812result_double/20250812_182119"
    
    print("正在读取文件...")
    
    # 调用eval_extract_file_content
    items = eval_extract_file_content(file_path)
    print(f"成功读取 {len(items)} 个items")
    
    # 调用classify_result进行分类
    classified_results = classify_result(items)
    
    print(f"\n分类结果：")
    print(f"共分为 {len(classified_results)} 个类别：")
    print("-" * 50)
    
    # 打印每个分类的信息
    total_items = 0
    for i, classification in enumerate(classified_results, 1):
        class_name = classification['class']
        items_list = classification['list']
        item_count = len(items_list)
        total_items += item_count
        
        print(f"{i}. 类别: {class_name}")
        print(f"   数量: {item_count}")
        print()
    
    print(f"总计: {total_items} 个项目")

if __name__ == "__main__":
    main()
