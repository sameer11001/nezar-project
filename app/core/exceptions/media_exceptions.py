from typing import Dict, Any, Optional
from app.core.exceptions.validation_exceptions import BaseValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


class MediaValidationException(BaseValidationException):
    def __init__(
        self, 
        validation_error_code: ValidationErrorCode, 
        message: str, 
        file_type: Optional[str] = None,
        file_size: Optional[int] = None,
        max_size: Optional[int] = None,
        field: str = "media"
    ):
        details: Dict[str, Any] = {}
        if file_type:
            details["file_type"] = file_type
        if file_size:
            details["file_size"] = str(file_size)
        if max_size:
            details["max_size"] = str(max_size)
            
        super().__init__(
            message=message,
            validation_error_code=validation_error_code,
            field=field,
            details=details
        )