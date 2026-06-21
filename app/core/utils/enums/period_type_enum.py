from enum import Enum

class PeriodTypeEnum(str, Enum):
    TODAY = "today"
    YESTERDAY = "yesterday"
    LAST_7_DAYS = "last_7_days"
    LAST_MONTH = "last_month"
    CUSTOM = "custom"
