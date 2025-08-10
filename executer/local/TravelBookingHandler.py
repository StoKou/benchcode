import json
from executer.base_executer import BaseExecuter
from executer.local.func_executer.travel_booking import TravelAPI


class TravelBookingHandler(BaseExecuter):
    """Travel Booking API处理器"""
    
    def __init__(self, func_call_list: list[str], initial_config: dict):
        """
        初始化Travel Booking API处理器
        
        Args:
            func_call_list: 函数调用字符串列表
            initial_config: 初始配置字典
        """
        super().__init__(func_call_list, initial_config)
        self.class_instance = None
    
    def _init_config(self):
        """
        初始化配置 - 创建TravelAPI实例并加载场景
        """
        # 创建TravelAPI实例
        self.class_instance = TravelAPI()
        
        # 加载初始配置，从TravelAPI嵌套结构中提取
        travel_config = self.initial_config.get("TravelAPI", self.initial_config)
        self.class_instance._load_scenario(travel_config)
    
    def _execute_funcs(self, func_call_list: list[str]) -> list[str]:
        """
        执行多轮函数调用
        
        Args:
            func_call_list: 函数调用字符串列表
        
        Returns:
            list[str]: 执行结果列表
        """
        import inspect
        
        # 创建方法名映射
        class_method_name_mapping = {}
        instance_name = "class_instance"
        
        # 获取所有方法名并映射到实例
        for method_name, method in inspect.getmembers(self.class_instance, predicate=inspect.ismethod):
            # 跳过私有方法
            if method_name.startswith("_"):
                continue
            class_method_name_mapping[method_name] = instance_name
        
        def _process_method_calls(func_call: str, class_method_name_mapping: dict) -> str:
            """处理方法调用，添加实例名"""
            # 提取函数名
            if "(" in func_call:
                func_name = func_call.split("(")[0]
            else:
                func_name = func_call.strip()
            
            # 如果函数名在映射中，则添加实例名
            if func_name in class_method_name_mapping:
                instance_name = class_method_name_mapping[func_name]
                # 使用replace的count=1参数，确保只替换第一个匹配项（即函数名）
                # 这可以避免当函数名作为子字符串出现在其他地方（如参数值）时发生错误
                func_call = func_call.replace(func_name, f"self.{instance_name}.{func_name}", 1)
            
            return func_call
        
        execution_results = []
        
        # 执行每个函数调用
        for func_call in func_call_list:
            # 添加实例名到方法调用中
            processed_func_call = _process_method_calls(func_call, class_method_name_mapping)
            
            try:
                # 检查函数调用是否安全
                func_call_copy = func_call
                if "(" in func_call_copy:
                    func_call_copy = func_call_copy.split("(")[0]
                if "." in func_call_copy:
                    func_call_copy = func_call_copy.split(".")[1]
                
                # 禁止危险函数调用
                if func_call_copy in ["kill", "exit", "quit", "remove", "unlink", "popen", "Popen", "run"]:
                    raise Exception(f"Function call {func_call_copy} is not allowed.")
                
                # 执行函数调用
                func_call_result = eval(processed_func_call)
                
                # 处理返回结果
                if isinstance(func_call_result, dict):
                    try:
                        func_call_result = json.dumps(func_call_result, ensure_ascii=False)
                    except:
                        func_call_result = str(func_call_result)
                elif func_call_result is None:
                    func_call_result = "None"
                else:
                    func_call_result = str(func_call_result)
                
                execution_results.append(func_call_result)
                
            except Exception as e:
                execution_results.append(f"Error during execution: {str(e)}")
        
        return execution_results
    
    def export_config(self) -> dict:
        """
        导出当前Travel Booking API配置
        
        Returns:
            dict: 当前Travel Booking API的配置字典
        """
        if self.class_instance is None:
            raise RuntimeError("Travel Booking API实例尚未初始化")
        
        # 导出配置
        config = self.class_instance.export_config()
        return config


def test_travel_booking():
    """测试Travel Booking API的基本操作"""
    
    # 使用数据样例中的初始配置
    initial_config = {
        "credit_card_list": {
            "main_card": {
                "card_number": "378282246310005",
                "expiry_date": "10/28",
                "cvv": "4102",
                "cardholder_name": "Lucas Sinclair",
                "balance": 4500.0
            },
            "backup_card": {
                "card_number": "4111222233335555",
                "expiry_date": "01/29",
                "cvv": "555",
                "cardholder_name": "Lucas Sinclair",
                "balance": 5000.0
            }
        },
        "booking_record": {},
        "access_token": "pqr789",
        "token_type": "Bearer",
        "token_expires_in": 1800,
        "token_scope": "read_write",
        "user_first_name": "Lucas",
        "user_last_name": "Sinclair",
        "budget_limit": 2000.0
    }
    
    # 创建函数调用列表
    func_call_list = [
        "book_flight(access_token='pqr789', card_id='main_card', travel_date='2024-12-25', travel_from='SFO', travel_to='CIA', travel_class='economy')",
        "get_credit_card_balance(access_token='pqr789', card_id='main_card')"
    ]
    
    try:
        # 初始化处理器
        print("正在初始化Travel Booking API处理器...")
        handler = TravelBookingHandler(func_call_list, initial_config)
        
        # 执行函数调用
        print("正在执行Travel Booking操作...")
        results = handler.execute()
        
        # 输出执行结果
        print("执行结果:")
        for i, result in enumerate(results):
            print(f"  {i+1}. {func_call_list[i]} => {result}")
        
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
    test_travel_booking()
