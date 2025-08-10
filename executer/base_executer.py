class BaseExecuter:
    """基础执行器类"""
    
    def __init__(self, func_call_list: list[str], initial_config: dict):
        """
        初始化执行器
        
        Args:
            func_call_list: 函数调用字符串列表
            initial_config: 初始配置字典
        """
        self.func_call_list = func_call_list
        self.initial_config = initial_config
        self._init_config()
    
    def _init_config(self):
        """
        初始化配置
        
        子类可以重写此方法来处理初始配置
        """
        pass
    
    def _execute_funcs(self, func_call_list: list[str]):
        """
        执行函数调用列表
        
        Args:
            func_call_list: 函数调用字符串列表
        
        Raises:
            NotImplementedError: 子类必须实现此方法
        """
        raise NotImplementedError

    def export_config(self) -> dict:
        """
        导出当前配置
        
        Returns:
            dict: 当前配置字典
        
        Raises:
            NotImplementedError: 子类必须实现此方法
        """
        raise NotImplementedError
