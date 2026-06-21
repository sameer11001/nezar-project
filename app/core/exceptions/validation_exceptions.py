from typing import Any, Optional
from fastapi import status
from app.core.utils.enums.error_code_enum import ErrorCode
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode
from app.core.exceptions.GlobalException import GlobalException


class BaseValidationException(GlobalException):
    """Base class for all validation exceptions"""
    
    default_status_code = status.HTTP_400_BAD_REQUEST
    default_error_code = ErrorCode.VALIDATION_ERROR

    def __init__(
        self,
        message: str,
        validation_error_code: ValidationErrorCode,
        field: Optional[str] = None,
        details: Optional[Any] = None,
    ):
        # Build details dict with validation-specific info
        validation_details = {
            "validation_error_code": validation_error_code.value if hasattr(validation_error_code, 'value') else str(validation_error_code),
        }
        
        if field:
            validation_details["field"] = field
            
        if details:
            validation_details.update(details)

        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.VALIDATION_ERROR,
            message=message,
            details=validation_details,
        )


class EmailValidationException(BaseValidationException):
    """Email validation failed"""
    pass


class PhoneValidationException(BaseValidationException):
    """Phone number validation failed"""
    pass


class PasswordValidationException(BaseValidationException):
    """Password validation failed"""
    pass


class NameValidationException(BaseValidationException):
    """Name validation failed"""
    pass
