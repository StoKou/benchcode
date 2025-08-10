from scheduler.local.GorillaFileSystemScheduler import GorillaFileSystemScheduler
from scheduler.local.MessageAPIScheduler import MessageAPIScheduler
from scheduler.local.TwitterAPIScheduler import TwitterAPIScheduler
from scheduler.local.TicketAPIScheduler import TicketAPIScheduler
from scheduler.local.TradingBotScheduler import TradingBotScheduler
from scheduler.local.TravelAPIScheduler import TravelAPIScheduler
from scheduler.local.VehicleControlAPIScheduler import VehicleControlAPIScheduler
from scheduler.local.MathAPIScheduler import MathAPIScheduler
from scheduler.local.DSACMScheduler import DSACMScheduler
from scheduler.local.TAFCScheduler import TAFCScheduler
from scheduler.local.SMScheduler import SMScheduler
from scheduler.local.GACScheduler import GACScheduler
from scheduler.local.NAMOScheduler import NAMOScheduler
from enum import Enum

# 调度器配置映射
SCHEDULER_CONFIG_MAPPING = {
    "GorillaFileSystem": GorillaFileSystemScheduler,
    "MathAPI": MathAPIScheduler,
    "MessageAPI": MessageAPIScheduler,
    "TwitterAPI": TwitterAPIScheduler,
    "TicketAPI": TicketAPIScheduler,
    "TradingBot": TradingBotScheduler,
    "TravelAPI": TravelAPIScheduler,
    "VehicleControlAPI": VehicleControlAPIScheduler,
    "Data Structure & Collection Management": DSACMScheduler,
    "Type & Format Conversion": TAFCScheduler,
    "String Manipulation": SMScheduler,
    "Generation & Creation": GACScheduler,
    "Numeric & Mathematical Operations": NAMOScheduler,
}

class CLASSTOID(Enum):
    GorillaFileSystem = 0
    MathAPI = 1
    MessageAPI = 2
    TwitterAPI = 3
    TicketAPI = 4
    TradingBot = 5
    TravelAPI = 6
    VehicleControlAPI = 7
    DSACM = 8  # "Data Structure & Collection Management"
    TAFC = 9   # "Type & Format Conversion"
    SM = 10    # "String Manipulation"
    GAC = 11   # "Generation & Creation"
    NAMO = 12  # "Numeric & Mathematical Operations"

# 类别名称到枚举的映射
CLASS_TO_ENUM_MAPPING = {
    "GorillaFileSystem": CLASSTOID.GorillaFileSystem,
    "MathAPI": CLASSTOID.MathAPI,
    "MessageAPI": CLASSTOID.MessageAPI,
    "TwitterAPI": CLASSTOID.TwitterAPI,
    "TicketAPI": CLASSTOID.TicketAPI,
    "TradingBot": CLASSTOID.TradingBot,
    "TravelAPI": CLASSTOID.TravelAPI,
    "VehicleControlAPI": CLASSTOID.VehicleControlAPI,
    "Data Structure & Collection Management": CLASSTOID.DSACM,
    "Type & Format Conversion": CLASSTOID.TAFC,
    "String Manipulation": CLASSTOID.SM,
    "Generation & Creation": CLASSTOID.GAC,
    "Numeric & Mathematical Operations": CLASSTOID.NAMO,
}
