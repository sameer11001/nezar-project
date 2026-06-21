from datetime import timezone
from pydantic import AwareDatetime

from app.core.utils.date_time_helper import DateTimeHelper
from app.core.exceptions.validation_exceptions import BaseValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


def validate_utc(dt: AwareDatetime, field: str = "timestamp") -> AwareDatetime:
    dt = DateTimeHelper.ensure_utc(dt)
    if dt.tzinfo != timezone.utc:
        raise BaseValidationException(
            message="Timestamp must be UTC-aware",
            validation_error_code=ValidationErrorCode.TIMESTAMP_NOT_UTC,
            field=field
        )
    return dt