from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from typing import Optional

from app.core.utils.enums.period_type_enum import PeriodTypeEnum


class DateTimeHelper:
    @staticmethod
    def now_utc() -> datetime:
        return datetime.now(timezone.utc)
    
    @staticmethod
    def parse_datetime(dt_str: str) -> datetime:
        
        dt = datetime.fromisoformat(dt_str)
        if dt.tzinfo is None:
            raise ValueError("Datetime string must include timezone info")
        return dt.astimezone(timezone.utc)
    
    @staticmethod
    def to_iso8601(dt: datetime) -> str:
        
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat()
    
    @staticmethod
    def to_user_timezone(dt: datetime, tz_name: str) -> datetime:

        return dt.astimezone(ZoneInfo(tz_name))
    
    @staticmethod
    def ensure_utc(dt: datetime) -> datetime:
        
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        
        return dt.astimezone(timezone.utc)
    
    @staticmethod
    def enforce_input_is_utc(dt: datetime) -> datetime:
        if dt.tzinfo is None:
            raise ValueError("Naive datetime not allowed—must include timezone")
        if dt.utcoffset() != timezone.utc.utcoffset(dt):
            raise ValueError("Timezone must be UTC")
        return dt
    
    @staticmethod
    def enforce_output_is_utc(dt: datetime) -> datetime:
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    
    @staticmethod
    def calculate_date_range(
        period_type: PeriodTypeEnum, 
        start_date: Optional[datetime] = None, 
        end_date: Optional[datetime] = None
    ) -> tuple[datetime, datetime]:

        now = DateTimeHelper.now_utc()
        
        if period_type == PeriodTypeEnum.CUSTOM:
            if not start_date or not end_date:
                raise ValueError("start_date and end_date required for custom period")
            return start_date, end_date
        
        elif period_type == PeriodTypeEnum.TODAY:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            return start, now
        
        elif period_type == PeriodTypeEnum.YESTERDAY:
            yesterday = now - timedelta(days=1)
            start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
            end = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
            return start, end
        
        elif period_type == PeriodTypeEnum.LAST_7_DAYS:
            start = now - timedelta(days=7)
            return start, now
        
        elif period_type == PeriodTypeEnum.LAST_MONTH:
            start = now - timedelta(days=30)
            return start, now
        
        else:
            # Default to last 7 days
            start = now - timedelta(days=7)
            return start, now