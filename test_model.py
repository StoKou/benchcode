import os
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from constants.model_config import MODEL_CONFIG_MAPPING
from dotenv import load_dotenv

load_dotenv()

# 设置环境变量
os.environ["OPENAI_API_KEY"] = 'sk-H0GmXpRdN2nTJDqb0a8a770e37B94513A2B5E4938998AbB8'
os.environ["DASHSCOPE_API_KEY"] = 'sk-H0GmXpRdN2nTJDqb0a8a770e37B94513A2B5E4938998AbB8'

def test_single_model(model_name):
    """
    测试单个语言模型
    
    Args:
        model_name: 模型名称
        
    Returns:
        dict: 测试结果
    """
    try:
        # 获取模型配置
        model_config = MODEL_CONFIG_MAPPING[model_name]
        
        # 创建处理器实例
        handler = model_config.model_handler(
            model_name=model_config.model_name,
            temperature=0.7,
            base_url=model_config.base_url,
            api_key=model_config.api_key
        )
        
        # 准备测试消息
        messages = [
            {"role": "user", "content": "Hello"}
        ]
        
        # 记录开始时间
        start_time = time.time()
        
        # 进行推理
        result = handler.inference(messages)
        
        # 计算总耗时
        total_time = time.time() - start_time
        
        return {
            "model_name": model_name,
            "status": "SUCCESS",
            "response": result['response'][:100] + "..." if len(result['response']) > 100 else result['response'],
            "input_tokens": result.get('input_tokens', 'N/A'),
            "output_tokens": result.get('output_tokens', 'N/A'),
            "api_latency": result.get('latency', 0),
            "total_time": total_time,
            "error": None
        }
        
    except Exception as e:
        return {
            "model_name": model_name,
            "status": "FAILED",
            "response": None,
            "input_tokens": None,
            "output_tokens": None,
            "api_latency": None,
            "total_time": None,
            "error": str(e)
        }

def get_all_language_models():
    """
    获取所有语言模型（配置中已经只包含语言模型）
    """
    return list(MODEL_CONFIG_MAPPING.keys())

def main():
    """
    主函数：多进程测试所有语言模型
    """
    print("=" * 80)
    print("开始测试所有语言模型")
    print("=" * 80)
    
    # 获取所有语言模型
    language_models = get_all_language_models()
    print(f"总共需要测试 {len(language_models)} 个语言模型")
    print(f"可用CPU核心数: {mp.cpu_count()}")
    
    # 设置进程池大小（建议不超过CPU核心数的2倍）
    max_workers = min(mp.cpu_count() * 2, 16)  # 最多16个进程
    print(f"使用 {max_workers} 个进程进行测试")
    
    # 显示要测试的模型列表
    print(f"\n要测试的语言模型:")
    print("-" * 50)
    for i, model in enumerate(language_models, 1):
        print(f"{i:2d}. {model}")
    
    # 存储结果
    successful_models = []
    failed_models = []
    all_results = []
    
    print(f"\n开始测试...")
    print("-" * 80)
    
    # 使用进程池执行测试
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        future_to_model = {executor.submit(test_single_model, model): model for model in language_models}
        
        # 处理完成的任务
        for future in as_completed(future_to_model):
            model_name = future_to_model[future]
            try:
                result = future.result()
                all_results.append(result)
                
                if result['status'] == 'SUCCESS':
                    successful_models.append(model_name)
                    print(f"✅ {model_name:<40} - 成功 (耗时: {result['total_time']:.2f}s)")
                else:
                    failed_models.append(model_name)
                    error_msg = result['error'][:50] + "..." if result['error'] and len(result['error']) > 50 else result['error']
                    print(f"❌ {model_name:<40} - 失败: {error_msg}")
                    
            except Exception as e:
                failed_models.append(model_name)
                print(f"❌ {model_name:<40} - 异常: {str(e)[:50]}...")
    
    # 打印详细结果
    print("\n" + "=" * 80)
    print("测试完成！详细结果如下：")
    print("=" * 80)
    
    # 成功的模型
    print(f"\n🎉 可用的语言模型 ({len(successful_models)}/{len(language_models)}):")
    print("-" * 60)
    for i, model in enumerate(successful_models, 1):
        result = next(r for r in all_results if r['model_name'] == model)
        print(f"{i:2d}. {model:<40} (耗时: {result['total_time']:.2f}s)")
    
    # 失败的模型
    if failed_models:
        print(f"\n❌ 不可用的语言模型 ({len(failed_models)}/{len(language_models)}):")
        print("-" * 60)
        for i, model in enumerate(failed_models, 1):
            result = next(r for r in all_results if r['model_name'] == model)
            error_msg = result['error'][:60] + "..." if result['error'] and len(result['error']) > 60 else result['error']
            print(f"{i:2d}. {model:<40} - {error_msg}")
    
    # 统计信息
    print(f"\n📊 统计信息:")
    print("-" * 30)
    print(f"总测试模型数: {len(language_models)}")
    print(f"可用模型数: {len(successful_models)}")
    print(f"不可用模型数: {len(failed_models)}")
    print(f"可用率: {len(successful_models)/len(language_models)*100:.1f}%")
    
    # 按模型系列分类显示
    if successful_models:
        print(f"\n📋 按系列分类的可用模型:")
        print("-" * 40)
        
        model_families = {}
        for model in successful_models:
            if model.startswith('deepseek'):
                family = 'DeepSeek'
            elif model.startswith('Doubao'):
                family = 'Doubao'
            elif model.startswith('qwen') or model.startswith('qwq') or model.startswith('qvq'):
                family = 'Qwen'
            elif model.startswith('gemini'):
                family = 'Gemini'
            elif model.startswith('claude'):
                family = 'Claude'
            elif model.startswith('gpt') or model.startswith('chatgpt') or model.startswith('o1'):
                family = 'OpenAI'
            else:
                family = 'Other'
            
            if family not in model_families:
                model_families[family] = []
            model_families[family].append(model)
        
        for family, models in model_families.items():
            print(f"\n{family} ({len(models)} 个):")
            for model in models:
                print(f"  - {model}")
    
    # 保存可用模型列表到文件
    if successful_models:
        with open('available_language_models.txt', 'w', encoding='utf-8') as f:
            f.write("可用的语言模型列表:\n")
            f.write("=" * 50 + "\n\n")
            
            # 按系列分类保存
            model_families = {}
            for model in successful_models:
                if model.startswith('deepseek'):
                    family = 'DeepSeek'
                elif model.startswith('Doubao'):
                    family = 'Doubao'
                elif model.startswith('qwen') or model.startswith('qwq') or model.startswith('qvq'):
                    family = 'Qwen'
                elif model.startswith('gemini'):
                    family = 'Gemini'
                elif model.startswith('claude'):
                    family = 'Claude'
                elif model.startswith('gpt') or model.startswith('chatgpt') or model.startswith('o1'):
                    family = 'OpenAI'
                else:
                    family = 'Other'
                
                if family not in model_families:
                    model_families[family] = []
                model_families[family].append(model)
            
            for family, models in model_families.items():
                f.write(f"{family} 系列 ({len(models)} 个):\n")
                f.write("-" * 30 + "\n")
                for model in models:
                    f.write(f"{model}\n")
                f.write("\n")
        
        print(f"\n💾 可用语言模型列表已保存到 'available_language_models.txt'")
    
    # 保存详细测试结果到文件
    with open('language_model_test_results.txt', 'w', encoding='utf-8') as f:
        f.write("语言模型测试详细结果\n")
        f.write("=" * 80 + "\n\n")
        
        for result in all_results:
            f.write(f"模型: {result['model_name']}\n")
            f.write(f"状态: {result['status']}\n")
            if result['status'] == 'SUCCESS':
                f.write(f"响应: {result['response']}\n")
                f.write(f"输入tokens: {result['input_tokens']}\n")
                f.write(f"输出tokens: {result['output_tokens']}\n")
                f.write(f"API延迟: {result['api_latency']:.2f}s\n")
                f.write(f"总耗时: {result['total_time']:.2f}s\n")
            else:
                f.write(f"错误: {result['error']}\n")
            f.write("-" * 50 + "\n")
    
    print(f"📄 详细测试结果已保存到 'language_model_test_results.txt'")
    print("\n语言模型测试完成！")

if __name__ == "__main__":
    main()