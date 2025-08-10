from dataclasses import dataclass
from typing import List, Any
from enum import Enum

class HistoryType(Enum):
    SIMPLE = "simple" # 简单历史记录
    DETAIL = "detail" # 详细历史记录
    VALID = "valid" # 有效历史记录

@dataclass
class HistorySimple:
    id: str
    result: List[Any]
    input_token_count: List[int]
    output_token_count: List[int]
    latency: List[float]
    interaction_log: Any

# TODO:detail参考bfcl的完整流程
@dataclass
class HistoryDetail:
    id: str
    # graph_log:List[Any]
    # extract_log:List[Any]

# TODO:valid需要对添加了time的任务的最短时间和可行性进行验证
@dataclass
class HistoryValid:
    id: str
    valid: Any

# 使用 dataclass 包装的列表类
@dataclass
class HistorySimpleCollection:
    items: List[HistorySimple]

@dataclass
class HistoryDetailCollection:
    items: List[HistoryDetail]

@dataclass
class HistoryValidCollection:
    items: List[HistoryValid]
